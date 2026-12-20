# 4. Raport z rozwiązania i porównanie z rozwiązaniem odniesienia

Model zaimplementowano w Pythonie z biblioteką PuLP (`4.3.1`) i darmowym solverem MILP **HiGHS** (`1.16.1`) w pliku `G07_P2_model.py`. Pełny przebieg obliczeń zapisano w `G07_P2_log.txt`, a szczegółowy plan zamówień, kursów i zapasów w `G07_P2_wyniki.xlsx`.

## 4.1. Rozmiar modelu i parametry rozwiązania

| Pozycja | Wartość |
|---|---|
| Solver | HiGHS 1.16.1 (PuLP 4.3.1) |
| Liczba zmiennych | 512 (60 ciągłych, 202 całkowite, 250 binarnych) |
| Liczba ograniczeń | 743 (po presolve: 542 wiersze, 473 kolumny) |
| Status rozwiązania | **Optimal** |
| Luka optymalności (MIP gap) | **0,00 %** |
| Czas obliczeń | 7,99 s (317 węzłów B&B, 29 283 iteracji LP) |
| Kontrola ograniczeń (`sprawdz()`) | **OK** (niezależna weryfikacja bez PuLP) |

Model znajduje rozwiązanie globalnie optymalne w niespełna 8 sekund, z zerową luką optymalności.

## 4.2. Koszt całkowity i struktura rozwiązania optymalnego

Dla horyzontu 12 tygodni (łączny plan montażu: $12 \times 162 = 1\,944$ rowery) optymalny koszt zaopatrzenia wynosi **1 605 054,48 zł**, co odpowiada **K1 = 825,65 zł/rower** oraz rotacji zapasów **K3 = 5,81 / 12 tyg.**

| Składnik kosztu | Razem [zł / 12 tyg.] | Na rower [zł/rower] | Udział w koszcie |
|---|---:|---:|---:|
| Zakup brutto | 1 595 136,00 | 820,54 | 99,38 % |
| Rabaty progowe | −59 548,08 | −30,63 | −3,71 % |
| Transport (23 kursy FCA) | 53 925,00 | 27,74 | 3,36 % |
| Utrzymanie zapasu | 15 541,56 | 7,99 | 0,97 % |
| **Razem (funkcja celu / K1)** | **1 605 054,48** | **825,65** | **100,00 %** |

Najważniejsze cechy optymalnego planu (`G07_P2_wyniki.xlsx`):
- **Pełne wykorzystanie rabatów:** model składa 36 zamówień i każde z nich przekracza próg rabatu (`rabat = 1`), co obniża koszt o 59 548,08 zł (30,63 zł/rower).
- **Dobór dostawców i konsolidacja transportu:** wszystkie 36 zamówień zgrupowano w **23 kursy** — D2 (8 kursów, same ramy), D3 (8 kursów: koła, siodła i 1 awaryjne zamówienie 200 napędów z dostawą w tyg. 12) oraz D4 (7 kursów: napędy i hamulce). **Dostawca D1 nie jest w ogóle używany**, ponieważ przy limicie 150 ram/tydz. nie pozwala na rabat na ramy, a koła ma droższe niż D3.
- **Przebieg zapasów i zajętość magazynu:** w tygodniach 1–3 montaż zużywa zapas początkowy (pierwsze dostawy przyjeżdżają w tyg. 4), a następnie zapas jest stopniowo odbudowywany do wymaganego poziomu końcowego w tyg. 12. Maksymalna zajętość magazynu wynosi **1 814,4 j.m.** w tyg. 12 (**72,6 %** pojemności 2 500 j.m.), więc ograniczenie magazynowe nie blokuje planu.

## 4.3. Porównanie z rozwiązaniem odniesienia (baseline)

Aby ocenić korzyść z optymalizacji na tych samych danych (`G07_P2_dane.xlsx`, przy $g_{kt}=0$ i $s_{k,12}=s^0_k$), wyznaczono **rozwiązanie odniesienia (reguła prosta)**: zamawianie co tydzień u najszybszego dostawcy (D2: rama, hamulce, siodło; D1: koło; D3: napęd) w równych partiach rozłożonych na wszystkie dostępne tygodnie zamówień ($t = 1,\dots,12-L_{dk}$). Reguła ta spełnia wszystkie ograniczenia (1)–(9), ale nie konsoliduje kursów między tygodniami i nie osiąga progów rabatu (partie wynoszą 194–195 szt. dla ramy/napędu przy progu 200, 353–354 szt. dla kół przy progu 400 oraz 176–177 szt. dla hamulców/siodła przy progu 300).

Dla spójności z P1 w tabeli zestawiono także szacunek stanu obecnego w ujęciu stacjonarnym (stały zapas 4 tyg., 3 kursy tygodniowo, bez rabatów — 910,97 zł/rower; w P1 przyjęto 900 zł/rower po uwzględnieniu szacowanych sporadycznych rabatów −10 zł/rower).

| Wskaźnik | Reguła prosta (dopuszczalna) | Stan obecny (stacjonarny, bez rabatów) | Model MILP (optymalny) | Różnica (MILP vs reguła prosta) |
|---|---:|---:|---:|---:|
| Zakup brutto [zł] | 1 671 840,00 | 1 671 840,00 | 1 595 136,00 | −76 704,00 |
| Rabaty [zł] | 0,00 | 0,00 | −59 548,08 | −59 548,08 |
| Transport [zł] | 61 150,00 | 69 000,00 | 53 925,00 | −7 225,00 |
| Utrzymanie zapasu [zł] | 23 990,24 | 30 093,12 | 15 541,56 | −8 448,68 |
| **Koszt całkowity [zł]** | **1 756 980,24** | **1 770 933,12** | **1 605 054,48** | **−151 925,76 (−8,65 %)** |
| **K1 [zł/rower]** | **903,80** | **910,97** | **825,65** | **−78,15 (−8,65 %)** |
| **K3 [razy / 12 tyg.]** | **3,76** | **3,00** | **5,81** | **+2,05 (+54,5 %)** |
| Liczba kursów | 32 | 36 | 23 | −9 (−28,1 %) |

**Wnioski z porównania:**
1. Model MILP obniża koszt zaopatrzenia o **151 925,76 zł w 12 tygodni** (**78,15 zł/rower**, czyli **8,65 %**) względem dopuszczalnej reguły prostej (oraz o 165 878,64 zł, tj. 9,37 %, względem stanu stacjonarnego bez rabatów).
2. Głównymi źródłami oszczędności są **wybór tańszych dostawców** (−76,7 tys. zł) i **systematyczne osiąganie progów rabatu** (−59,5 tys. zł); dodatkowo konsolidacja dostaw redukuje liczbę kursów z 32 do 23 (−7,2 tys. zł), a niższy średni poziom zapasów obniża koszt magazynowania (−8,4 tys. zł).
3. Rozwiązanie optymalne z zapasem realizuje oba cele KPI ustalone w P1: **K1 = 825,65 ≤ 840 zł/rower** oraz **K3 = 5,81 ≥ 4 / 12 tyg.**
