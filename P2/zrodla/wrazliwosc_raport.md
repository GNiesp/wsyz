# Raport: ograniczenia aktywne i analiza wrażliwości (G07 P2)

## Ograniczenia aktywne w rozwiązaniu bazowym

### 1. Pojemność dostawców (zamówienia na 100 % limitu: 21 z 36)
- **D2 / rama** ($C_{dk} = 250$ szt./tydz.): limit aktywny w **6** tyg. (tydz. zam.: 3, 6, 7, 8, 9, 10)
- **D3 / kolo** ($C_{dk} = 500$ szt./tydz.): limit aktywny w **6** tyg. (tydz. zam.: 5, 6, 7, 8, 9, 10)
- **D3 / siodlo** ($C_{dk} = 400$ szt./tydz.): limit aktywny w **1** tyg. (tydz. zam.: 10)
- **D4 / hamulce** ($C_{dk} = 350$ szt./tydz.): limit aktywny w **2** tyg. (tydz. zam.: 9, 10)
- **D4 / naped** ($C_{dk} = 250$ szt./tydz.): limit aktywny w **6** tyg. (tydz. zam.: 2, 4, 5, 7, 8, 9)
- **D1 / rama** ($C_{D1,	ext{rama}} = 150 < P_{	ext{rama}} = 200$): ograniczenie strukturalnie blokuje uzyskanie rabatu 4 % u D1, przez co D1 nie jest w ogóle używany.

### 2. Zapas bezpieczeństwa ($s_{kt} = s^{min}_k$)
- **rama** ($s^{min} = 162$ szt.): aktywne w tyg. 3, 6
- **kolo** ($s^{min} = 162$ szt.): aktywne w tyg. 5
- **naped** ($s^{min} = 162$ szt.): aktywne w tyg. 3

### 3. Zapas końcowy ($s_{k,12} = s^N_k$): aktywne dla **5/5** komponentów (rama, kolo, naped, hamulce, siodlo)

### 4. Progi rabatu ($q = P_k$ dokładnie na progu): **8** zamówień
- D3 / naped, tydz. zam. 10 (ilość = 200 szt. = próg 200)
- D4 / hamulce, tydz. zam. 2 (ilość = 300 szt. = próg 300)
- D4 / hamulce, tydz. zam. 3 (ilość = 300 szt. = próg 300)
- D4 / hamulce, tydz. zam. 6 (ilość = 300 szt. = próg 300)
- D3 / siodlo, tydz. zam. 2 (ilość = 300 szt. = próg 300)
- D3 / siodlo, tydz. zam. 4 (ilość = 300 szt. = próg 300)
- D3 / siodlo, tydz. zam. 6 (ilość = 300 szt. = próg 300)
- D3 / siodlo, tydz. zam. 8 (ilość = 300 szt. = próg 300)

### 5. Pojemność magazynu (NIEAKTYWNE): maksimum **1814.4 j.m.** w tyg. 12 (**72.6 %** z 2500 j.m.).

## Tabela analizy wrażliwości

| Kod | Zmiana parametru | Status | Koszt [zł] | Δ koszt [zł] | Δ [%] | K1 [zł/row.] | Δ K1 | K3 | Kursy | Dostawcy |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| S0_baza | Wariant bazowy | Optimal | 1,605,054.48 | +0.00 | +0.00 % | 825.65 | +0.00 | 5.81 | 23 | D2,D3,D4 |
| S1_cap_m10 | Pojemności dostawców C_dk −10 % | Optimal | 1,612,320.77 | +7,266.29 | +0.45 % | 829.38 | +3.73 | 6.37 | 25 | D1,D2,D3,D4 |
| S2_cap_p10 | Pojemności dostawców C_dk +10 % | Optimal | 1,600,613.46 | -4,441.02 | -0.28 % | 823.36 | -2.29 | 6.21 | 22 | D1,D2,D3,D4 |
| S3_D1_rama_200 | Pojemność D1 dla ramy: 150 → 200 szt./tydz. | Optimal | 1,582,613.40 | -22,441.08 | -1.40 % | 814.10 | -11.55 | 6.21 | 25 | D1,D2,D3,D4 |
| S4_D4_naped_300 | Pojemność D4 dla napędu: 250 → 300 szt./tydz. | Optimal | 1,602,267.43 | -2,787.05 | -0.17 % | 824.21 | -1.44 | 5.70 | 22 | D2,D3,D4 |
| S5_kurs_m20 | Koszt kursu FCA f_d −20 % | Optimal | 1,594,022.02 | -11,032.46 | -0.69 % | 819.97 | -5.68 | 6.01 | 25 | D1,D2,D3,D4 |
| S6_kurs_p20 | Koszt kursu FCA f_d +20 % | Optimal | 1,615,502.50 | +10,448.02 | +0.65 % | 831.02 | +5.37 | 6.44 | 22 | D1,D2,D3,D4 |
| S7_zapas_x2 | Stopa utrzymania zapasu h ×2 (0,45 % → 0,90 %/tydz.) | Optimal | 1,619,241.96 | +14,187.48 | +0.88 % | 832.94 | +7.29 | 6.41 | 23 | D1,D2,D3,D4 |
| S8_popyt_m10 | Plan montażu B_t −10 % (146 row./tydz.) | Optimal | 1,448,908.10 | -156,146.38 | -9.73 % | 827.00 | +1.35 | 5.50 | 21 | D1,D2,D3,D4 |
| S9_popyt_p10 | Plan montażu B_t +10 % (178 row./tydz.) | Optimal | 1,763,158.44 | +158,103.96 | +9.85 % | 825.45 | -0.20 | 6.59 | 24 | D1,D2,D3,D4 |
