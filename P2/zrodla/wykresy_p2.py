#!/usr/bin/env python3
"""G07 P2 – generator wykresów do sprawozdania P2 (PDF + PNG).

Uruchomienie (z katalogu głównego repo lub z P2/zrodla/):
    python P2/zrodla/wykresy_p2.py

Wejście:
    - P2/G07_P2_dane.xlsx
    - P2/G07_P2_wyniki.xlsx
    - P2/zrodla/wrazliwosc_wyniki.csv  (z etapu 2: wrazliwosc.py)
Wyjście (P2/rysunki/):
    - G07_P2_rys4_1_koszty.{pdf,png}
    - G07_P2_rys6_1_zapasy.{pdf,png}
    - G07_P2_rys6_2_wrazliwosc.{pdf,png}
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from openpyxl import load_workbook

TU = Path(__file__).resolve().parent
P2_DIR = TU.parent
OUT_DIR = P2_DIR / "rysunki"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DANE_XLSX = P2_DIR / "G07_P2_dane.xlsx"
WYNIKI_XLSX = P2_DIR / "G07_P2_wyniki.xlsx"
WRAZ_CSV = TU / "wrazliwosc_wyniki.csv"

# Paleta spójna z szablonem P1 (G07_P1_sprawozdanie.tex)
C_TEAL = "#0F3D3E"
C_GOLD = "#8A5A0F"
C_TXT = "#1C2B2D"
C_GRAY = "#6B7B7C"
C_LIGHT = "#D9E2E2"
C_RED = "#A63A3A"
C_GREEN = "#2E6F40"
C_BLUE = "#2B5B84"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Carlito", "DejaVu Sans", "Liberation Sans", "Arial"],
    "font.size": 9,
    "axes.edgecolor": C_GRAY,
    "axes.labelcolor": C_TXT,
    "xtick.color": C_TXT,
    "ytick.color": C_TXT,
    "text.color": C_TXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def read_sheet_dicts(wb, name: str) -> list[dict]:
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    header = rows[0]
    return [dict(zip(header, r)) for r in rows[1:] if r[0] is not None]


def pl_num(val: float, dec: int = 2, signed: bool = False) -> str:
    fmt = f"{val:+,.{dec}f}" if signed else f"{val:,.{dec}f}"
    return fmt.replace(",", " ").replace(".", ",")


def save_fig(fig, stem: str):
    for ext in ("pdf", "png"):
        fig.savefig(OUT_DIR / f"{stem}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(f"Zapisano: {OUT_DIR / stem}.pdf (+ .png)")


def wykres_koszty(wb_wyn):
    """Rys. 4.1: Porównanie składników K1 [zł/rower] – reguła prosta vs model MILP."""
    rap = {r["pozycja"].strip(): r["wartosc"] for r in read_sheet_dicts(wb_wyn, "raport")}

    # Reguła prosta z Rozdz. 4.3 (G07_P2_rozdz4_wyniki.md), 1944 rowery
    rowery = 1944
    base = {
        "Zakup brutto": 1671840.00 / rowery,
        "Rabaty": 0.00 / rowery,
        "Transport FCA": 61150.00 / rowery,
        "Zapas": 23990.24 / rowery,
        "Razem (K1)": 1756980.24 / rowery,
    }
    milp = {
        "Zakup brutto": float(rap["zakup na rower"]),
        "Rabaty": float(rap["rabaty na rower"]),
        "Transport FCA": float(rap["transport na rower"]),
        "Zapas": float(rap["zapas na rower"]),
        "Razem (K1)": float(rap["K1 koszt na rower"]),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.3), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel lewy: składniki (bez Razem)
    kat = ["Zakup brutto", "Rabaty", "Transport FCA", "Zapas"]
    x = np.arange(len(kat))
    w = 0.36
    v_base = [base[k] for k in kat]
    v_milp = [milp[k] for k in kat]

    b1 = ax1.bar(x - w / 2, v_base, w, label="Reguła prosta", color=C_GRAY, alpha=0.85)
    b2 = ax1.bar(x + w / 2, v_milp, w, label="Model MILP", color=C_TEAL)
    ax1.axhline(0, color=C_TXT, linewidth=0.7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(kat)
    ax1.set_ylabel("Koszt [zł/rower]")
    ax1.set_title("Składniki kosztu K1", fontsize=10, fontweight="bold", color=C_TEAL)
    ax1.set_ylim(-110, 960)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(frameon=False, loc="upper right")

    for bars in (b1, b2):
        for bar in bars:
            val = bar.get_height()
            va = "bottom" if val >= 0 else "top"
            off = 12 if val >= 0 else -14
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                val + off,
                pl_num(val, 1),
                ha="center",
                va=va,
                fontsize=7.5,
            )

    # Panel prawy: łączne K1 vs cel P1
    labels_r = ["Stan obecny\n(P1)", "Reguła prosta\n(P2)", "Model MILP\n(optymalny)"]
    vals_r = [900.0, base["Razem (K1)"], milp["Razem (K1)"]]
    colors_r = [C_LIGHT, C_GRAY, C_TEAL]
    xr = np.arange(len(labels_r))
    bars_r = ax2.bar(xr, vals_r, width=0.52, color=colors_r, edgecolor=C_TXT, linewidth=0.5)
    ax2.axhline(840.0, color=C_GOLD, linestyle="--", linewidth=1.4, label="Cel P1 (≤ 840 zł)")
    ax2.set_xticks(xr)
    ax2.set_xticklabels(labels_r)
    ax2.set_ylim(750, 945)
    ax2.set_ylabel("K1 [zł/rower]")
    ax2.set_title("Łączny koszt K1 na tle celu P1", fontsize=10, fontweight="bold", color=C_TEAL)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(frameon=False, loc="upper right")

    for bar, val in zip(bars_r, vals_r):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + 4,
            pl_num(val, 2),
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold" if val < 840 else "normal",
        )

    fig.tight_layout()
    save_fig(fig, "G07_P2_rys4_1_koszty")


def wykres_zapasy(wb_dane, wb_wyn):
    """Rys. 6.1: Zapas w tygodniach zużycia + zajętość magazynu w tyg. 1–12."""
    komp = read_sheet_dicts(wb_dane, "komponenty")
    param = {r["parametr"]: r["wartosc"] for r in read_sheet_dicts(wb_dane, "parametry")}
    plan = read_sheet_dicts(wb_dane, "plan_montazu")
    zap = read_sheet_dicts(wb_wyn, "zapasy")

    B_tydz = float(plan[0]["rowery"])
    W_max = float(param["pojemnosc_magazynu"])
    tyg = [int(r["tydzien"]) for r in zap]
    mag = [float(r["zajetosc_magazynu_jm"]) for r in zap]

    etykiety = {
        "rama": ("Rama ($s^{min}=1$ tydz.)", C_TEAL, "-o"),
        "kolo": ("Koło ($s^{min}=0{,}5$ tydz.)", C_BLUE, "-s"),
        "naped": ("Napęd ($s^{min}=1$ tydz.)", C_GOLD, "-^"),
        "hamulce": ("Hamulce ($s^{min}=0{,}5$ tydz.)", C_GREEN, "--d"),
        "siodlo": ("Siodło ($s^{min}=0{,}5$ tydz.)", C_GRAY, ":v"),
    }
    bom = {r["komponent"]: float(r["szt_na_rower"]) for r in komp}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.6), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel lewy: zapas w tygodniach zużycia (z tyg. 0 = stan początkowy 4,0)
    t_full = [0] + tyg
    for k, (lab, col, fmt) in etykiety.items():
        zuzycie_t = bom[k] * B_tydz
        y = [4.0] + [float(r[k]) / zuzycie_t for r in zap]
        ax1.plot(t_full, y, fmt, color=col, linewidth=1.5, markersize=3.8, label=lab)

    ax1.axhline(1.0, color=C_RED, linestyle="--", linewidth=1.0, alpha=0.85, label="Zapas bezp. 1,0 tydz. (rama, napęd)")
    ax1.axhline(0.5, color=C_RED, linestyle=":", linewidth=1.0, alpha=0.85, label="Zapas bezp. 0,5 tydz. (pozostałe)")
    ax1.set_xticks(t_full)
    ax1.set_xlabel("Tydzień $t$ (0 = stan początkowy)")
    ax1.set_ylabel("Zapas [tygodnie zużycia]")
    ax1.set_ylim(0, 4.45)
    ax1.set_title("Przebieg zapasów w horyzoncie 12 tygodni", fontsize=10, fontweight="bold", color=C_TEAL)
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(frameon=False, fontsize=7.2, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.24))

    # Panel prawy: zajętość magazynu [j.m.]
    ax2.bar(tyg, mag, color=C_TEAL, alpha=0.85, width=0.65)
    ax2.axhline(W_max, color=C_RED, linestyle="--", linewidth=1.3, label=f"Limit $W$ = {pl_num(W_max, 0)} j.m.")
    ax2.set_xticks(tyg)
    ax2.set_xlabel("Tydzień $t$")
    ax2.set_ylabel("Zajętość magazynu [j.m.]")
    ax2.set_ylim(0, 2950)
    ax2.set_title("Wykorzystanie pojemności magazynu", fontsize=10, fontweight="bold", color=C_TEAL)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(frameon=False, loc="upper left", fontsize=8)

    peak_idx = int(np.argmax(mag))
    peak_val = pl_num(mag[peak_idx], 1)
    peak_pct = pl_num(100 * mag[peak_idx] / W_max, 1)
    ax2.annotate(
        f"maks. {peak_val} j.m.\n({peak_pct} %)",
        xy=(tyg[peak_idx], mag[peak_idx]),
        xytext=(tyg[peak_idx] - 4.2, mag[peak_idx] + 300),
        fontsize=7.8,
        fontweight="bold",
        color=C_TXT,
        arrowprops=dict(arrowstyle="->", color=C_TXT, lw=0.9),
    )

    fig.tight_layout()
    save_fig(fig, "G07_P2_rys6_1_zapasy")


def wykres_wrazliwosc():
    """Rys. 6.2: Analiza wrażliwości – zmiana K1 [zł/rower] względem wariantu bazowego."""
    if not WRAZ_CSV.exists():
        print(f"Pominięto Rys. 6.2 – brak pliku {WRAZ_CSV}")
        return

    with WRAZ_CSV.open("r", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["kod"] != "S0_baza" and r["delta_K1"] != ""]

    nazwy = {
        "S1_cap_m10": "Pojemności dostawców −10 %",
        "S2_cap_p10": "Pojemności dostawców +10 %",
        "S3_D1_rama_200": "Pojemność D1 (rama): 150 → 200",
        "S4_D4_naped_300": "Pojemność D4 (napęd): 250 → 300",
        "S5_kurs_m20": "Koszt kursu FCA −20 %",
        "S6_kurs_p20": "Koszt kursu FCA +20 %",
        "S7_zapas_x2": "Stopa zapasu h ×2 (0,90 %/tydz.)",
        "S8_popyt_m10": "Plan montażu −10 % (146/tydz.)",
        "S9_popyt_p10": "Plan montażu +10 % (178/tydz.)",
    }

    rows.sort(key=lambda r: float(r["delta_K1"]))
    labels = [nazwy.get(r["kod"], r["opis"]) for r in rows]
    deltas = [float(r["delta_K1"]) for r in rows]
    colors = [C_TEAL if v < 0 else C_GOLD for v in deltas]

    fig, ax = plt.subplots(figsize=(8.6, 3.5))
    y = np.arange(len(labels))
    bars = ax.barh(y, deltas, color=colors, height=0.62)
    ax.axvline(0, color=C_TXT, linewidth=0.9)
    ax.axvline(840.0 - 825.65, color=C_RED, linestyle="--", linewidth=1.1, label="Próg celu P1 (+14,35 zł → 840 zł/row.)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Zmiana K1 względem wariantu bazowego 825,65 zł/rower [zł/rower]")
    ax.set_title("Wrażliwość kosztu jednostkowego K1 na zmianę pojedynczego parametru", fontsize=10, fontweight="bold", color=C_TEAL)
    ax.set_xlim(-14.5, 16.0)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(frameon=False, loc="lower right", fontsize=8)

    for bar, val in zip(bars, deltas):
        ha = "right" if val < 0 else "left"
        off = -0.35 if val < 0 else 0.35
        ax.text(
            val + off,
            bar.get_y() + bar.get_height() / 2,
            pl_num(val, 2, signed=True),
            va="center",
            ha=ha,
            fontsize=8,
            fontweight="bold" if abs(val) > 5 else "normal",
        )

    fig.tight_layout()
    save_fig(fig, "G07_P2_rys6_2_wrazliwosc")


def main():
    wb_dane = load_workbook(DANE_XLSX, data_only=True)
    wb_wyn = load_workbook(WYNIKI_XLSX, data_only=True)
    wykres_koszty(wb_wyn)
    wykres_zapasy(wb_dane, wb_wyn)
    wykres_wrazliwosc()


if __name__ == "__main__":
    main()
