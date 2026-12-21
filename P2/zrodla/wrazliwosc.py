#!/usr/bin/env python3
"""G07 P2 – analiza ograniczeń aktywnych i wrażliwości modelu MILP.

Uruchomienie (z katalogu głównego repo lub z P2/zrodla/):
    python P2/zrodla/wrazliwosc.py

Wymagania: takie same jak dla G07_P2_model.py (pulp>=4.3, highspy, openpyxl).
Wyniki zapisywane są do:
    - P2/zrodla/wrazliwosc_wyniki.csv  (dane dla wykresów w Etapie 3)
    - P2/zrodla/wrazliwosc_raport.md   (tabele do Rozdz. 6)
"""
from __future__ import annotations

import copy
import csv
import sys
import time
from pathlib import Path

import pulp

TU = Path(__file__).resolve().parent
P2_DIR = TU.parent
if str(P2_DIR) not in sys.path:
    sys.path.insert(0, str(P2_DIR))

import G07_P2_model as mod  # noqa: E402

DANE_XLSX = P2_DIR / "G07_P2_dane.xlsx"
OUT_CSV = TU / "wrazliwosc_wyniki.csv"
OUT_MD = TU / "wrazliwosc_raport.md"


def rozwiaz(d: dict, time_limit: int = 120) -> dict:
    """Buduje i rozwiązuje model dla przekazanego słownika danych `d`."""
    M, V = mod.zbuduj(d)
    t0 = time.perf_counter()
    M.solve(pulp.HiGHS(msg=False, gapRel=0, timeLimit=time_limit))
    czas = time.perf_counter() - t0

    info = M.solverModel.getInfo()
    status = M.solverModel.modelStatusToString(M.solverModel.getModelStatus())
    if info.primal_solution_status != 2:
        return {
            "status": status,
            "gap_pct": None,
            "czas_s": round(czas, 2),
            "ok": False,
        }

    zam, kursy, s = mod.odczytaj(d, V)
    koszt, bledy = mod.sprawdz(d, zam, kursy, s)
    razem = sum(koszt.values())
    rowery = sum(d["B"].values())
    wart_zuzycia = sum(d["w"][k] * d["b"][k] for k in d["K"]) * rowery
    sr_zapas = sum(d["w"][k] * s[k, t] for k in d["K"] for t in d["T"]) / len(d["T"])
    max_mag = max(sum(d["v"][k] * s[k, t] for k in d["K"]) for t in d["T"])
    dostawcy_uzyci = sorted({q["dostawca"] for q in zam})

    return {
        "status": status,
        "gap_pct": round(100 * info.mip_gap, 4),
        "czas_s": round(czas, 2),
        "ok": len(bledy) == 0,
        "bledy": bledy,
        "koszt": round(razem, 2),
        "zakup": round(koszt["zakup"], 2),
        "rabaty": round(koszt["rabaty"], 2),
        "transport": round(koszt["transport"], 2),
        "zapas": round(koszt["zapas"], 2),
        "K1": round(razem / rowery, 2),
        "K3": round(wart_zuzycia / sr_zapas, 2),
        "kursy": len(kursy),
        "zamowienia": len(zam),
        "z_rabatem": sum(q["rabat"] for q in zam),
        "max_mag_jm": round(max_mag, 1),
        "max_mag_pct": round(100 * max_mag / d["W"], 1),
        "dostawcy": ",".join(dostawcy_uzyci),
        "zam_lista": zam,
        "kursy_lista": kursy,
        "s_mapa": s,
    }


def analiza_aktywnych(d: dict, res: dict) -> list[str]:
    """Zwraca raport tekstowy (Markdown) z ograniczeń aktywnych w rozwiązaniu bazowym."""
    lines = ["## Ograniczenia aktywne w rozwiązaniu bazowym", ""]
    zam = res["zam_lista"]
    s = res["s_mapa"]

    # 1. Pojemność dostawców (q == C_dk)
    na_limicie = []
    for q in zam:
        i, k, t = q["dostawca"], q["komponent"], q["tydz_zamowienia"]
        cap = d["C"][i, k]
        if q["ilosc"] >= cap - 1e-6:
            na_limicie.append((i, k, t, q["ilosc"], cap))

    lines.append(f"### 1. Pojemność dostawców (zamówienia na 100 % limitu: {len(na_limicie)} z {len(zam)})")
    by_pair: dict[tuple[str, str], list[int]] = {}
    for i, k, t, qty, cap in na_limicie:
        by_pair.setdefault((i, k), []).append(t)
    for (i, k), tygs in sorted(by_pair.items()):
        cap = d["C"][i, k]
        lines.append(
            f"- **{i} / {k}** ($C_{{dk}} = {cap}$ szt./tydz.): limit aktywny w **{len(tygs)}** tyg. "
            f"(tydz. zam.: {', '.join(map(str, tygs))})"
        )
    lines.append(
        f"- **D1 / rama** ($C_{{D1,\text{{rama}}}} = {d['C']['D1', 'rama']} < P_{{\text{{rama}}}} = {d['P']['rama']}$): "
        "ograniczenie strukturalnie blokuje uzyskanie rabatu 4 % u D1, przez co D1 nie jest w ogóle używany."
    )
    lines.append("")

    # 2. Zapas bezpieczeństwa (s_kt == s_min)
    na_ss = []
    for k in d["K"]:
        tygs = [t for t in d["T"] if abs(s[k, t] - d["ss"][k]) < 0.01]
        if tygs:
            na_ss.append((k, d["ss"][k], tygs))
    lines.append("### 2. Zapas bezpieczeństwa ($s_{kt} = s^{min}_k$)")
    for k, ss, tygs in na_ss:
        lines.append(f"- **{k}** ($s^{{min}} = {ss}$ szt.): aktywne w tyg. {', '.join(map(str, tygs))}")
    lines.append("")

    # 3. Zapas końcowy (s_kN == s_N)
    koncowe = [k for k in d["K"] if abs(s[k, d["T"][-1]] - d["sT"][k]) < 0.01]
    lines.append(f"### 3. Zapas końcowy ($s_{{k,12}} = s^N_k$): aktywne dla **{len(koncowe)}/{len(d['K'])}** komponentów ({', '.join(koncowe)})")
    lines.append("")

    # 4. Progi rabatu (q == P_k)
    na_progu = [q for q in zam if q["rabat"] == 1 and q["ilosc"] == d["P"][q["komponent"]]]
    lines.append(f"### 4. Progi rabatu ($q = P_k$ dokładnie na progu): **{len(na_progu)}** zamówień")
    for q in na_progu:
        lines.append(
            f"- {q['dostawca']} / {q['komponent']}, tydz. zam. {q['tydz_zamowienia']} "
            f"(ilość = {q['ilosc']} szt. = próg {d['P'][q['komponent']]})"
        )
    lines.append("")

    # 5. Magazyn (nieaktywne)
    peak_t = max(d["T"], key=lambda t: sum(d["v"][k] * s[k, t] for k in d["K"]))
    lines.append(
        f"### 5. Pojemność magazynu (NIEAKTYWNE): maksimum **{res['max_mag_jm']} j.m.** "
        f"w tyg. {peak_t} (**{res['max_mag_pct']} %** z {d['W']} j.m.)."
    )
    lines.append("")
    return lines


def zbuduj_scenariusze(baza: dict) -> list[tuple[str, str, dict]]:
    """Definicje scenariuszy wrażliwości (zmiana jednego parametru naraz)."""
    scen: list[tuple[str, str, dict]] = []

    def dodaj(kod: str, opis: str, mutator):
        d_new = copy.deepcopy(baza)
        mutator(d_new)
        scen.append((kod, opis, d_new))

    dodaj("S0_baza", "Wariant bazowy", lambda d: None)

    dodaj(
        "S1_cap_m10",
        "Pojemności dostawców C_dk −10 %",
        lambda d: d["C"].update({k: int(round(v * 0.90)) for k, v in d["C"].items()}),
    )
    dodaj(
        "S2_cap_p10",
        "Pojemności dostawców C_dk +10 %",
        lambda d: d["C"].update({k: int(round(v * 1.10)) for k, v in d["C"].items()}),
    )
    dodaj(
        "S3_D1_rama_200",
        "Pojemność D1 dla ramy: 150 → 200 szt./tydz.",
        lambda d: d["C"].__setitem__(("D1", "rama"), 200),
    )
    dodaj(
        "S4_D4_naped_300",
        "Pojemność D4 dla napędu: 250 → 300 szt./tydz.",
        lambda d: d["C"].__setitem__(("D4", "naped"), 300),
    )
    dodaj(
        "S5_kurs_m20",
        "Koszt kursu FCA f_d −20 %",
        lambda d: d["f"].update({k: round(v * 0.80, 2) for k, v in d["f"].items()}),
    )
    dodaj(
        "S6_kurs_p20",
        "Koszt kursu FCA f_d +20 %",
        lambda d: d["f"].update({k: round(v * 1.20, 2) for k, v in d["f"].items()}),
    )
    dodaj(
        "S7_zapas_x2",
        "Stopa utrzymania zapasu h ×2 (0,45 % → 0,90 %/tydz.)",
        lambda d: d.__setitem__("h", round(d["h"] * 2, 6)),
    )
    dodaj(
        "S8_popyt_m10",
        "Plan montażu B_t −10 % (146 row./tydz.)",
        lambda d: d["B"].update({t: int(round(v * 0.90)) for t, v in d["B"].items()}),
    )
    dodaj(
        "S9_popyt_p10",
        "Plan montażu B_t +10 % (178 row./tydz.)",
        lambda d: d["B"].update({t: int(round(v * 1.10)) for t, v in d["B"].items()}),
    )

    return scen


def main():
    baza = mod.wczytaj(DANE_XLSX)
    scenariusze = zbuduj_scenariusze(baza)

    wiersze_csv = []
    res_baza = None

    print(f"Uruchamiam {len(scenariusze)} scenariuszy na danych z {DANE_XLSX.name}...")
    for kod, opis, d_scen in scenariusze:
        res = rozwiaz(d_scen)
        if kod == "S0_baza":
            res_baza = res

        if res["ok"]:
            dk = round(res["koszt"] - res_baza["koszt"], 2)
            dk_pct = round(100 * dk / res_baza["koszt"], 2)
            dk1 = round(res["K1"] - res_baza["K1"], 2)
            print(
                f"  {kod:16} | {res['status']:8} | K1={res['K1']:6.2f} ({dk1:+6.2f}) | "
                f"K3={res['K3']:4.2f} | kursy={res['kursy']:2d} | {res['czas_s']:5.2f}s"
            )
            wiersze_csv.append({
                "kod": kod,
                "opis": opis,
                "status": res["status"],
                "koszt_zl": res["koszt"],
                "delta_koszt_zl": dk,
                "delta_koszt_pct": dk_pct,
                "K1_zl_row": res["K1"],
                "delta_K1": dk1,
                "K3": res["K3"],
                "kursy": res["kursy"],
                "zamowienia": res["zamowienia"],
                "z_rabatem": res["z_rabatem"],
                "zakup_zl": res["zakup"],
                "rabaty_zl": res["rabaty"],
                "transport_zl": res["transport"],
                "zapas_zl": res["zapas"],
                "max_mag_pct": res["max_mag_pct"],
                "dostawcy": res["dostawcy"],
                "czas_s": res["czas_s"],
            })
        else:
            print(f"  {kod:16} | {res['status']:8} | BRAK ROZWIĄZANIA ({res['czas_s']:.2f}s)")
            wiersze_csv.append({
                "kod": kod,
                "opis": opis,
                "status": res["status"],
                "koszt_zl": "",
                "delta_koszt_zl": "",
                "delta_koszt_pct": "",
                "K1_zl_row": "",
                "delta_K1": "",
                "K3": "",
                "kursy": "",
                "zamowienia": "",
                "z_rabatem": "",
                "zakup_zl": "",
                "rabaty_zl": "",
                "transport_zl": "",
                "zapas_zl": "",
                "max_mag_pct": "",
                "dostawcy": "",
                "czas_s": res["czas_s"],
            })

    # Zapis CSV
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(wiersze_csv[0].keys()))
        writer.writeheader()
        writer.writerows(wiersze_csv)

    # Zapis raportu Markdown
    md_lines = [
        "# Raport: ograniczenia aktywne i analiza wrażliwości (G07 P2)",
        "",
        *analiza_aktywnych(baza, res_baza),
        "## Tabela analizy wrażliwości",
        "",
        "| Kod | Zmiana parametru | Status | Koszt [zł] | Δ koszt [zł] | Δ [%] | K1 [zł/row.] | Δ K1 | K3 | Kursy | Dostawcy |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for w in wiersze_csv:
        if w["koszt_zl"] == "":
            md_lines.append(f"| {w['kod']} | {w['opis']} | {w['status']} | – | – | – | – | – | – | – | – |")
        else:
            md_lines.append(
                f"| {w['kod']} | {w['opis']} | {w['status']} | "
                f"{w['koszt_zl']:,.2f} | {w['delta_koszt_zl']:+,.2f} | {w['delta_koszt_pct']:+.2f} % | "
                f"{w['K1_zl_row']:.2f} | {w['delta_K1']:+.2f} | {w['K3']:.2f} | "
                f"{w['kursy']} | {w['dostawcy']} |"
            )

    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"\nZapisano:\n  - {OUT_CSV}\n  - {OUT_MD}")


if __name__ == "__main__":
    main()
