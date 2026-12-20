# 3. Dane i ich źródła

Wszystkie dane wejściowe instancji bazowej znajdują się w osobnym pliku `G07_P2_dane.xlsx`, wczytywanym bezpośrednio przez skrypt modelu (`G07_P2_model.py`). Rozdzielenie modelu i danych pozwala uruchamiać kolejne scenariusze (w tym analizy wrażliwości i warianty P3) wyłącznie przez zmianę arkusza, bez modyfikacji kodu.

Plik zawiera 7 arkuszy czytanych przez model (`parametry`, `dostawcy`, `komponenty`, `oferta`, `plan_montazu`, `dostepnosc`, `w_drodze`) oraz arkusz `opis` z legendą jednostek i źródeł. W tabelach poniżej zastosowano oznaczenia źródeł spójne z P1: **W1–W5** – wykład (sl. = numer slajdu), **M** – odległość z mapy (przybliżona), **Z** – założenie zespołu.

## 3.1. Parametry globalne i plan montażu

| Parametr | Symbol | Wartość | Jednostka | Źródło |
|---|---|---|---|---|
| Horyzont planowania | $N$ | 12 | tyg. | opis projektu 1 |
| Plan montażu ($t=1,\dots,12$) | $B_t$ | 162 | rowery/tydz. | 700 rowerów/mies. (W3 sl. 12) / 4,33 |
| Stopa utrzymania zapasu | $h$ | 0,45 % | 1/tydz. | Z (ok. 23 % wartości/rok) |
| Pojemność magazynu | $W$ | 2 500 | j.m. | Z (2,8 j.m. na komplet roweru) |
| Dostępność dostawców | $a_{dt}$ | 1 | 0/1 | Z (wszyscy dostępni w wariancie bazowym) |
| Dostawy w drodze na starcie | $g_{kt}$ | 0 | szt. | Z (brak otwartych zamówień na starcie) |

## 3.2. Dostawcy i transport (FCA)

Warunki dostawy FCA oznaczają, że transport organizuje i opłaca BikeForge. Koszt jednego kursu przyjęto jako $f_d = 2 \cdot \text{odległość} \cdot 2,5\text{ zł/km} + 200\text{ zł}$ opłaty stałej (Z).

| Dostawca | Miasto (Z) | Odległość od Warszawy (M) | Koszt kursu $f_d$ [zł/kurs] (Z) |
|---|---|---:|---:|
| D1 | Bydgoszcz | 300 km | 1 700 |
| D2 | Wrocław | 350 km | 1 950 |
| D3 | Ostrawa (CZ) | 380 km | 2 100 |
| D4 | Berlin (DE) | 575 km | 3 075 |

## 3.3. Komponenty, rabaty i zapasy

Wartość $w_k$ do wyceny zapasu przyjęto jako cenę najszybszego dostawcy (spójnie z wyceną KPI w P1). Zapas początkowy $s^0_k$ odpowiada 4 tygodniom zużycia (stan obecny: rotacja K3 = 3), a zapas bezpieczeństwa $s^{min}_k$ wynosi 1 tydzień zużycia dla ramy i napędu (dostawa do 3 tyg.) oraz 0,5 tygodnia dla pozostałych komponentów.

| Komponent | BOM $b_k$ [szt./row.] | Wartość $w_k$ [zł/szt.] | Objętość $v_k$ [j.m./szt.] | MOQ $m_k$ [szt.] | Próg $P_k$ [szt.] | Rabat $\rho_k$ | Zapas $s^0_k = s^N_k$ [szt.] | Zapas $s^{min}_k$ [szt.] | Źródło |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| rama | 1 | 360 | 1,0 | 50 | 200 | 4 % | 648 | 162 | BOM: W1 sl. 18; reszta: Z |
| koło | 2 | 95 | 0,6 | 100 | 400 | 3 % | 1 296 | 162 | BOM: W1 sl. 18; reszta: Z |
| napęd | 1 | 185 | 0,3 | 50 | 200 | 4 % | 648 | 162 | BOM: W1 sl. 18; reszta: Z |
| hamulce | 1 | 85 | 0,1 | 50 | 300 | 3 % | 648 | 81 | komponent: opis proj. 1; reszta: Z |
| siodło | 1 | 40 | 0,2 | 50 | 300 | 5 % | 648 | 81 | komponent: opis proj. 1; reszta: Z |

## 3.4. Oferta dostawców

Zbiór ofert $O$ obejmuje 10 par `(dostawca, komponent)` — każdy komponent może dostarczyć dwóch dostawców, przy czym szybszy dostawca jest droższy. Wszystkie wartości poniżej są założeniem zespołu (Z), z wyjątkiem czasu dostawy ramy u D1 (3 tyg. wg W1 sl. 18).

| Dostawca | Komponent | Cena $c_{dk}$ [zł/szt.] | Czas dostawy $L_{dk}$ [tyg.] | Pojemność $C_{dk}$ [szt./tydz.] |
|---|---|---:|---:|---:|
| D1 | rama | 345 | 3 | 150 |
| D2 | rama | 360 | 2 | 250 |
| D1 | koło | 95 | 1 | 500 |
| D3 | koło | 88 | 2 | 500 |
| D3 | napęd | 185 | 2 | 300 |
| D4 | napęd | 170 | 3 | 250 |
| D2 | hamulce | 85 | 1 | 350 |
| D4 | hamulce | 78 | 2 | 350 |
| D2 | siodło | 40 | 1 | 350 |
| D3 | siodło | 35 | 2 | 400 |

Pojemność D1 dla ramy (`150 szt./tydz.`) jest niższa zarówno od tygodniowego zużycia (`162 szt.`), jak i od progu rabatu (`200 szt.`), dlatego rabat na ramę można uzyskać wyłącznie u D2.

## 3.5. Spójność z P1 i uzupełnienia w P2

Wszystkie parametry ustalone w P1 (`G07_P1_dane.md`) przeniesiono do `G07_P2_dane.xlsx` bez zmian. Na potrzeby modelu MILP dodano trzy elementy (oznaczone jako Z):
1. **Zapas końcowy** $s^N_k = s^0_k$ (4 tyg. zużycia) — wymusza, aby łączne zakupy w horyzoncie pokryły zużycie i nie pozwala sztucznie zaniżać kosztu przez wyprzedanie magazynu.
2. **Dostępność dostawców** $a_{dt} = 1$ — przygotowana pod scenariusze przerw w dostawach (P3).
3. **Dostawy w drodze** $g_{kt} = 0$ — pozwala w przyszłości uwzględnić otwarte zamówienia sprzed początku horyzontu.
