# 6. Ograniczenia aktywne, analiza wrażliwości i wnioski

## 6.1. Ograniczenia aktywne w rozwiązaniu bazowym
Analiza rozwiązania optymalnego (`G07_P2_wyniki.xlsx`, `wrazliwosc.py`) pokazuje, które ograniczenia faktycznie kształtują plan zamówień i blokują dalszą obniżkę kosztów:

1. **Pojemności dostawców (ograniczenie (6)) – główne wąskie gardło.** Aż **21 z 36** zamówień wykorzystuje 100 % tygodniowego limitu dostawcy:
   - `D2 / rama` (250 szt./tydz.) – limit aktywny w 6 tygodniach (tydz. zam. 3, 6–10),
   - `D3 / koło` (500 szt./tydz.) – limit aktywny w 6 tygodniach (tydz. zam. 5–10),
   - `D4 / napęd` (250 szt./tydz.) – limit aktywny w 6 tygodniach (tydz. zam. 2, 4, 5, 7–9), co wymusza dokupienie 200 napędów u droższego D3 na dostawę w tyg. 12,
   - `D4 / hamulce` (350 szt./tydz.) – 2 tygodnie (9–10) oraz `D3 / siodło` (400 szt./tydz.) – 1 tydzień (10).
   - **Blokada strukturalna `D1 / rama`:** pojemność 150 szt./tydz. jest niższa od progu rabatu (200 szt.), co uniemożliwia uzyskanie 4 % rabatu u D1 (cena netto z rabatem wyniosłaby 331,20 zł vs 345,60 zł u D2). W efekcie D1 w wariancie bazowym nie jest w ogóle używany.
2. **Zapas bezpieczeństwa (2) i zapas końcowy (3).** Zapas schodzi dokładnie do minimum bezpieczeństwa dla ramy (tyg. 3 i 6), napędu (tyg. 3) oraz koła (tyg. 5), co widać na Rys. 6.1 (lewy panel). Zapas końcowy $s_{k,12} = s^N_k$ jest aktywny dla wszystkich 5 komponentów (model odbudowuje magazyn dokładnie do wymaganego poziomu na koniec tyg. 12).
3. **Progi rabatu (7).** 8 z 36 zamówień trafia dokładnie w próg rabatu (200 szt. dla napędu z D3, 300 szt. dla hamulców z D4 i siodeł z D3), co potwierdza, że optymalizator dobiera partie pod rabat, minimalizując nadmiarowy zapas.
4. **Pojemność magazynu (4) – NIEAKTYWNA.** Maksymalna zajętość wynosi **1 814,4 j.m.** w tyg. 12, czyli **72,6 %** limitu 2 500 j.m. (Rys. 6.1, prawy panel). Magazyn ma ponad 685 j.m. wolnego zapasu.

*[Miejsce na Rys. 6.1. Przebieg zapasów w tygodniach zużycia z liniami zapasu bezpieczeństwa oraz wykorzystanie pojemności magazynu]*

## 6.2. Analiza wrażliwości
Przeprowadzono 9 eksperymentów (skrypt `wrazliwosc.py`), zmieniając każdorazowo pojedynczy parametr względem wariantu bazowego (`S0_baza`: koszt 1 605 054,48 zł, K1 = 825,65 zł/rower, K3 = 5,81). Wszystkie warianty rozwiązały się do globalnego optimum (`gap = 0,00 %`).

**Tabela 6.1. Wyniki analizy wrażliwości modelu MILP**

| Kod | Zmiana parametru | Koszt [zł] | Δ koszt [zł] | Δ [%] | K1 [zł/row.] | Δ K1 | K3 | Kursy |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S0 | Wariant bazowy | 1 605 054,48 | 0,00 | 0,00 % | 825,65 | 0,00 | 5,81 | 23 |
| S1 | Pojemności dostawców $C_{dk}$ −10 % | 1 612 320,77 | +7 266,29 | +0,45 % | 829,38 | +3,73 | 6,37 | 25 |
| S2 | Pojemności dostawców $C_{dk}$ +10 % | 1 600 613,46 | −4 441,02 | −0,28 % | 823,36 | −2,29 | 6,21 | 22 |
| S3 | Pojemność D1 dla ramy: 150 → 200 szt. | 1 582 613,40 | −22 441,08 | −1,40 % | 814,10 | −11,55 | 6,21 | 25 |
| S4 | Pojemność D4 dla napędu: 250 → 300 szt. | 1 602 267,43 | −2 787,05 | −0,17 % | 824,21 | −1,44 | 5,70 | 22 |
| S5 | Koszt kursu FCA $f_d$ −20 % | 1 594 022,02 | −11 032,46 | −0,69 % | 819,97 | −5,68 | 6,01 | 25 |
| S6 | Koszt kursu FCA $f_d$ +20 % | 1 615 502,50 | +10 448,02 | +0,65 % | 831,02 | +5,37 | 6,44 | 22 |
| S7 | Stopa zapasu $h$ ×2 (0,45 → 0,90 %/tydz.) | 1 619 241,96 | +14 187,48 | +0,88 % | 832,94 | +7,29 | 6,41 | 23 |
| S8 | Plan montażu $B_t$ −10 % (146 row./tydz.) | 1 448 908,10 | −156 146,38 | −9,73 % | 827,00 | +1,35 | 5,50 | 21 |
| S9 | Plan montażu $B_t$ +10 % (178 row./tydz.) | 1 763 158,44 | +158 103,96 | +9,85 % | 825,45 | −0,20 | 6,59 | 24 |

*[Miejsce na Rys. 6.2. Wrażliwość kosztu jednostkowego K1 na zmianę pojedynczego parametru]*

Najważniejsze obserwacje (Rys. 6.2):
- **Największa dźwignia kosztowa (S3):** zwiększenie limitu ram u D1 ze 150 do 200 szt./tydz. obniża koszt o **22 441 zł** (**−11,55 zł/rower**, K1 = 814,10 zł), bo odblokowuje rabat 4 % u najtańszego dostawcy ram i włącza D1 do planu.
- **Odporność na wahania stawek transportu i zapasu (S5–S7):** nawet podwojenie stopy utrzymania zapasu ($h = 0{,}90	ext{ \%/tydz.}$) podnosi K1 jedynie do **832,94 zł/rower**, a wzrost stawek FCA o +20 % do **831,02 zł/rower** — w każdym z badanych scenariuszy cel P1 (≤ 840 zł/rower) pozostaje bezpiecznie spełniony.
- **Skalowalność względem popytu (S8–S9):** zmiana wolumenu montażu o ±10 % (146–178 rowerów/tydz.) powoduje niemal proporcjonalną zmianę kosztu całkowitego (~±9,8 %), natomiast koszt jednostkowy K1 zmienia się minimalnie (+1,35 / −0,20 zł/rower).

## 6.3. Wpływ modelu na KPI z etapu P1

| KPI | Stan obecny (P1) | Cel (P1) | Reguła prosta (P2) | Model MILP (P2) | Realizacja celu |
|---|---:|---:|---:|---:|---|
| **K1** Koszt zaopatrzenia [zł/rower] | 900,00 | ≤ 840,00 | 903,80 | **825,65** | Tak (zapas 14,35 zł/row.) |
| **K2** Terminowość dostaw [%] | 85 % | ≥ 95 % | – | – | Zależy od procesu (weryfikacja w P3) |
| **K3** Rotacja zapasów [razy / 12 tyg.] | 3,00 | ≥ 4,00 | 3,76 | **5,81** | Tak (+45 % ponad cel) |

Model z dużym zapasem realizuje oba cele zależne od optymalizacji (K1 i K3). Zapas 14,35 zł/rower na K1 daje bezpieczny bufor na ewentualne zakłócenia w P3, a rotacja 5,81 oznacza niemal dwukrotne zmniejszenie średniego zamrożenia kapitału w zapasach względem stanu obecnego.

## 6.4. Wnioski i rekomendacje dla Kierownika zakupów
1. **Wdrożyć cotygodniowe planowanie z modelem MILP** w zadaniu *Wyznacz plan zamówień* (zamiast doraźnych zamówień u najszybszych dostawców) — daje to oszczędność **151 926 zł w 12 tygodni** (ok. **658 tys. zł/rok**, −8,65 %) i podnosi rotację zapasów do **5,81**.
2. **Negocjować z D1 zwiększenie tygodniowego limitu dostaw ram ze 150 do min. 200 szt.** — to pojedyncza zmiana o największym zwrocie (**−22 441 zł / 12 tyg.**, tj. dodatkowe **−11,55 zł/rower**).
3. **Konsolidować kursy FCA u D3 (koła + siodła) i D4 (napędy + hamulce)** oraz nie inwestować w rozbudowę magazynu — obecna pojemność 2 500 j.m. jest wykorzystywana w co najwyżej 72,6 %.

## 6.5. Ograniczenia modelu
- **Deterministyczny popyt i czasy dostaw:** model zakłada stały plan montażu (162 rowery/tydz.) i brak opóźnień dostaw; zmienność terminów i zakłócenia dostawców wymagają analizy scenariuszowej oraz symulacji procesowej (P3).
- **Brak limitu ładowności pojedynczego kursu FCA:** założono stały koszt kursu $f_d$ niezależnie od liczby przewożonych sztuk (w praktyce duże skonsolidowane partie mogą wymagać drugiego auta).
- **Uproszczony model magazynu i wyceny:** pojemność $W$ kontrolowana jest na koniec tygodnia (nie w momencie rozładunku przed zużyciem), a zapas wyceniany jest po stałej cenie $w_k$ najszybszego dostawcy zamiast średnioważonej ceny zakupu.
