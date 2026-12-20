"""G07 P2 - plan zamówień komponentów (MILP, PuLP + HiGHS).

Specyfikacja: G07_P2_rozdz2_specyfikacja.md (te same oznaczenia i numery ograniczeń).
Instalacja:   pip install "pulp>=4.3" highspy openpyxl numpy
Uruchomienie: python G07_P2_model.py [dane.xlsx] [wyniki.xlsx] [log.txt]
Wszystkie liczby pochodzą z arkusza. Scenariusz = inny plik danych, ten sam model.
"""
import sys
import time
from importlib.metadata import version
from pathlib import Path

import pulp
from openpyxl import Workbook, load_workbook

TU = Path(__file__).resolve().parent


def wczytaj(plik):
    """Czyta arkusze do słowników o nazwach jak w specyfikacji."""
    wb = load_workbook(plik, data_only=True)

    def wiersze(nazwa):
        w = wb[nazwa].iter_rows(values_only=True)
        naglowek = next(w)
        return [dict(zip(naglowek, r)) for r in w if r[0] is not None]

    p = {r["parametr"]: r["wartosc"] for r in wiersze("parametry")}
    dost, komp, oferta = wiersze("dostawcy"), wiersze("komponenty"), wiersze("oferta")
    d = {
        "D": [r["dostawca"] for r in dost],
        "K": [r["komponent"] for r in komp],
        "T": list(range(1, int(p["liczba_tygodni"]) + 1)),
        "h": p["stopa_zapasu"],
        "W": p["pojemnosc_magazynu"],
        "f": {r["dostawca"]: r["koszt_kursu"] for r in dost},
        "O": [(r["dostawca"], r["komponent"]) for r in oferta],
    }
    for symbol, kolumna in {"b": "szt_na_rower", "w": "wartosc", "v": "objetosc", "m": "moq",
                            "P": "prog_rabatu", "rho": "rabat", "s0": "zapas_poczatkowy",
                            "ss": "zapas_bezpieczenstwa", "sT": "zapas_koncowy"}.items():
        d[symbol] = {r["komponent"]: r[kolumna] for r in komp}
    for symbol, kolumna in {"c": "cena", "L": "czas_dostawy", "C": "pojemnosc"}.items():
        d[symbol] = {(r["dostawca"], r["komponent"]): r[kolumna] for r in oferta}
    plan = {r["tydzien"]: r["rowery"] for r in wiersze("plan_montazu")}
    d["B"] = {t: plan.get(t) for t in d["T"]}
    d["a"] = {(i, r["tydzien"]): r[i] for r in wiersze("dostepnosc") for i in d["D"]}
    d["g"] = {(k, r["tydzien"]): r[k] for r in wiersze("w_drodze") for k in d["K"]}
    bledy = sprawdz_dane(d)
    if bledy:
        sys.exit("BŁĄD w danych:\n  " + "\n  ".join(bledy))
    return d


def sprawdz_dane(d):
    """Wykrywa typowe pomyłki w arkuszu, zanim trafią do modelu."""
    bledy = []

    def liczba(v, opis, dol=0, gora=float("inf"), calkowita=False):
        if not isinstance(v, (int, float)) or not dol <= v <= gora or (calkowita and v != int(v)):
            bledy.append(f"{opis}: {v!r}")

    for nazwa in ("D", "K", "O"):
        if len(set(d[nazwa])) < len(d[nazwa]):
            bledy.append(f"powtórzony wiersz w zbiorze {nazwa}")
    for i, k in d["O"]:
        if i not in d["D"] or k not in d["K"]:
            bledy.append(f"oferta spoza listy dostawców lub komponentów: {i}, {k}")
        liczba(d["c"][i, k], f"cena {i} {k}", dol=0.01)
        liczba(d["L"][i, k], f"czas dostawy {i} {k}", calkowita=True)
        liczba(d["C"][i, k], f"pojemność {i} {k}")
    for i in d["D"]:
        liczba(d["f"][i], f"koszt kursu {i}")
    for k in d["K"]:
        liczba(d["rho"][k], f"rabat {k} (ułamek, nie %)", gora=0.99)
        for symbol in ("b", "w", "v", "m", "P", "s0", "ss", "sT"):
            liczba(d[symbol][k], f"komponenty: {symbol} {k}")
    liczba(d["h"], "stopa zapasu (ułamek, nie %)", gora=0.99)
    liczba(d["W"], "pojemność magazynu")
    for t in d["T"]:
        liczba(d["B"][t], f"plan montażu, tydzień {t}")
        for i in d["D"]:
            liczba(d["a"].get((i, t)), f"dostępność {i}, tydzień {t}", gora=1, calkowita=True)
        for k in d["K"]:
            liczba(d["g"].get((k, t)), f"w drodze {k}, tydzień {t}")
    return bledy


def zbuduj(d):
    """Buduje model; numery (1)-(9) jak w specyfikacji."""
    D, K, T, L = d["D"], d["K"], d["T"], d["L"]
    # zamówienie musi dotrzeć najpóźniej w ostatnim tygodniu
    A = [(i, k, t) for i, k in d["O"] for t in T if t + L[i, k] <= T[-1]]
    M = pulp.LpProblem("plan_zamowien", pulp.LpMinimize)

    def zmienne(nazwa, indeksy, typ):
        dol, gora = (0, 1) if typ == "Binary" else (0, None)
        return {j: M.add_variable(nazwa + "_" + "_".join(map(str, j)), dol, gora,
                                  "Integer" if typ != "Continuous" else typ) for j in indeksy}

    x = zmienne("x", A, "Integer")                             # szt. po cenie zwykłej
    xr = zmienne("xr", A, "Integer")                           # szt. po cenie z rabatem
    y = zmienne("y", A, "Binary")                              # zamówienie bez rabatu
    r = zmienne("r", A, "Binary")                              # zamówienie z rabatem
    z = zmienne("z", [(i, t) for i in D for t in T], "Binary")  # kurs przyjeżdża w tyg. t
    s = zmienne("s", [(k, t) for k in K for t in T], "Continuous")  # zapas na koniec tyg.

    # funkcja celu: zakup - rabaty + transport + utrzymanie zapasu
    zakup = pulp.lpSum(d["c"][i, k] * (x[i, k, t] + xr[i, k, t]) for i, k, t in A)
    rabaty = pulp.lpSum(d["c"][i, k] * d["rho"][k] * xr[i, k, t] for i, k, t in A)
    transport = pulp.lpSum(d["f"][i] * z[i, t] for i in D for t in T)
    zapas = pulp.lpSum(d["h"] * d["w"][k] * s[k, t] for k in K for t in T)
    M += zakup - rabaty + transport + zapas, "koszt"

    for k in K:
        for t in T:
            dostawy = pulp.lpSum(x[i, j, u] + xr[i, j, u] for i, j, u in A
                                 if j == k and u + L[i, j] == t)
            poprzedni = d["s0"][k] if t == T[0] else s[k, t - 1]
            M += s[k, t] == poprzedni + d["g"][k, t] + dostawy - d["b"][k] * d["B"][t], f"bilans_{k}_{t}"  # (1)
            M += s[k, t] >= d["ss"][k], f"bezpieczenstwo_{k}_{t}"                                       # (2)
        M += s[k, T[-1]] >= d["sT"][k], f"koncowy_{k}"                                                  # (3)
    for t in T:
        M += pulp.lpSum(d["v"][k] * s[k, t] for k in K) <= d["W"], f"magazyn_{t}"                        # (4)
    for i, k, t in A:
        n, C = f"{i}_{k}_{t}", d["C"][i, k] * d["a"][i, t]
        M += x[i, k, t] >= d["m"][k] * y[i, k, t], f"moq_{n}"                                          # (5)
        M += x[i, k, t] <= C * y[i, k, t], f"pojemnosc_{n}"                                            # (6)
        M += xr[i, k, t] >= max(d["P"][k], d["m"][k]) * r[i, k, t], f"prog_{n}"                         # (7)
        M += xr[i, k, t] <= C * r[i, k, t], f"pojemnosc_rabat_{n}"                                      # (6)
        M += y[i, k, t] + r[i, k, t] <= 1, f"jedna_cena_{n}"                                           # (8)
        M += y[i, k, t] + r[i, k, t] <= z[i, t + L[i, k]], f"kurs_{n}"                                  # (9)
    return M, dict(A=A, x=x, xr=xr, y=y, r=r, z=z, s=s)


def odczytaj(d, V):
    """Niezerowe zamówienia, kursy i zapasy; ilości zamówień zaokrąglone do sztuk."""
    zam = []
    for i, k, t in V["A"]:
        q0, q1 = round(V["x"][i, k, t].value()), round(V["xr"][i, k, t].value())
        if q0 + q1:
            zam.append(dict(dostawca=i, komponent=k, tydz_zamowienia=t, tydz_dostawy=t + d["L"][i, k],
                            ilosc=q0 + q1, rabat=int(q1 > 0)))
    kursy = [j for j, v in V["z"].items() if v.value() > 0.5]
    s = {j: round(v.value(), 3) for j, v in V["s"].items()}
    return zam, kursy, s


def sprawdz(d, zam, kursy, s):
    """Liczy koszt i ograniczenia od nowa, z samych zamówień (bez PuLP)."""
    T, bledy = d["T"], []

    def wymagaj(warunek, opis):
        if not warunek:
            bledy.append(opis)

    stan = dict(d["s0"])
    for t in T:
        for k in d["K"]:
            stan[k] += (d["g"][k, t] - d["b"][k] * d["B"][t]
                        + sum(q["ilosc"] for q in zam if q["komponent"] == k and q["tydz_dostawy"] == t))
            wymagaj(abs(stan[k] - s[k, t]) < 0.01, f"bilans {k} {t}")
            wymagaj(stan[k] >= d["ss"][k] - 0.01, f"zapas bezpieczeństwa {k} {t}")
        wymagaj(sum(d["v"][k] * stan[k] for k in d["K"]) <= d["W"] + 1e-6, f"magazyn {t}")
    k_zakup = k_rabat = 0
    for q in zam:
        i, k, t = q["dostawca"], q["komponent"], q["tydz_zamowienia"]
        wymagaj(d["m"][k] <= q["ilosc"] <= d["C"][i, k] * d["a"][i, t], f"MOQ/pojemność {q}")
        wymagaj(not q["rabat"] or q["ilosc"] >= d["P"][k], f"próg rabatu {q}")
        wymagaj((i, q["tydz_dostawy"]) in kursy, f"brak kursu {q}")
        k_zakup += d["c"][i, k] * q["ilosc"]
        k_rabat += d["c"][i, k] * d["rho"][k] * q["ilosc"] * q["rabat"]
    for k in d["K"]:
        wymagaj(stan[k] >= d["sT"][k] - 0.01, f"zapas końcowy {k}")
    koszt = {"zakup": k_zakup, "rabaty": -k_rabat, "transport": sum(d["f"][i] for i, _ in kursy),
             "zapas": sum(d["h"] * d["w"][k] * s[k, t] for k in d["K"] for t in T)}
    return koszt, bledy


def zapisz(plik, d, raport, zam, kursy, s):
    wb = Workbook()
    ark = wb.active
    ark.title = "raport"
    for w in raport:
        ark.append(w)
    ark = wb.create_sheet("zamowienia")
    kol = ["dostawca", "komponent", "tydz_zamowienia", "tydz_dostawy", "ilosc", "rabat"]
    ark.append(kol)
    for q in sorted(zam, key=lambda q: (q["tydz_zamowienia"], q["dostawca"], q["komponent"])):
        ark.append([q[c] for c in kol])
    ark = wb.create_sheet("kursy")
    ark.append(["dostawca", "tydz_dostawy"])
    for j in sorted(kursy):
        ark.append(list(j))
    ark = wb.create_sheet("zapasy")
    ark.append(["tydzien", *d["K"], "zajetosc_magazynu_jm"])
    for t in d["T"]:
        ark.append([t, *(s[k, t] for k in d["K"]), round(sum(d["v"][k] * s[k, t] for k in d["K"]), 1)])
    for a in wb:
        a.freeze_panes = "A2"
        for kolumna in a.columns:
            a.column_dimensions[kolumna[0].column_letter].width = 2 + max(len(str(c.value or "")) for c in kolumna)
    wb.save(plik)


def main(dane, wyniki, log):
    for stary in (wyniki, log):  # stary plik nie może udawać nowego wyniku
        Path(stary).unlink(missing_ok=True)
    d = wczytaj(dane)
    M, V = zbuduj(d)
    start = time.perf_counter()
    M.solve(pulp.HiGHS(msg=False, gapRel=0, timeLimit=600, log_file=str(log)))
    czas = time.perf_counter() - start
    info = M.solverModel.getInfo()
    status = M.solverModel.modelStatusToString(M.solverModel.getModelStatus())
    if info.primal_solution_status != 2:  # 2 = znaleziono rozwiązanie dopuszczalne
        sys.exit(f"Brak rozwiązania, status: {status}")
    zam, kursy, s = odczytaj(d, V)
    koszt, bledy = sprawdz(d, zam, kursy, s)
    razem, cel = sum(koszt.values()), pulp.value(M.objective)
    if abs(razem - cel) > 1:
        bledy.append(f"koszt z kontroli {razem:.2f} != funkcja celu {cel:.2f}")
    rowery = sum(d["B"].values())
    wart_zuzycia = sum(d["w"][k] * d["b"][k] for k in d["K"]) * rowery
    sr_zapas = sum(d["w"][k] * s[k, t] for k in d["K"] for t in d["T"]) / len(d["T"])
    ciagle = len(V["s"])
    binarne = len(V["y"]) + len(V["r"]) + len(V["z"])
    raport = [
        ("pozycja", "wartosc", "jednostka"),
        ("solver", f"HiGHS {version('highspy')} (PuLP {version('pulp')})", ""),
        ("status", status, ""),
        ("luka optymalności", round(100 * info.mip_gap, 4), "%"),
        ("czas obliczeń", round(czas, 1), "s"),
        ("zmienne ciągłe", ciagle, ""),
        ("zmienne całkowite (ilości)", len(V["x"]) + len(V["xr"]), ""),
        ("zmienne binarne", binarne, ""),
        ("zmienne razem", ciagle + len(V["x"]) + len(V["xr"]) + binarne, ""),
        ("ograniczenia", M.solverModel.getNumRow(), ""),
        ("koszt całkowity", round(razem, 2), "zł"),
        *((f"  {n}", round(w, 2), "zł") for n, w in koszt.items()),
        ("K1 koszt na rower", round(razem / rowery, 2), "zł/rower"),
        *((f"  {n} na rower", round(w / rowery, 2), "zł/rower") for n, w in koszt.items()),
        ("K3 rotacja zapasów", round(wart_zuzycia / sr_zapas, 2), f"razy / {len(d['T'])} tyg."),
        ("liczba kursów", len(kursy), ""),
        ("kontrola ograniczeń", "OK" if not bledy else "; ".join(bledy), ""),
    ]
    zapisz(wyniki, d, raport, zam, kursy, s)
    for w in raport[1:]:
        print(f"{w[0]:28} {w[1]} {w[2]}")
    if bledy:
        sys.exit("BŁĄD: rozwiązanie nie przeszło kontroli")


if __name__ == "__main__":
    domyslne = [TU / "G07_P2_dane.xlsx", TU / "G07_P2_wyniki.xlsx", TU / "G07_P2_log.txt"]
    podane = sys.argv[1:]
    main(*(podane + domyslne[len(podane):]))
