# G07 P1 – dane i parametry (załącznik)

Oznaczenia źródeł: **W1–W5** = wykład (sl. = numer slajdu), **Z** = założenie zespołu, **M** = odległość z mapy (przybliżona).

## Fakty z wykładów
| Dana | Wartość | Źródło |
|---|---|---|
| Produkcja | 700 rowerów/mies.; moc 750 (900 z nadgodzinami) | W3 sl.12, W5 sl.21 |
| Plan montażu | **162 rowery/tydz.** (700 / 4,33) | W3 → przeliczenie |
| BOM | rama ×1, koło ×2, napęd ×1 | W1 sl.18 (MRP BF-CITY-28) |
| Komponenty kupowane | ramy, koła, napędy, hamulce, siodła | opis projektu 1 |
| Czas dostawy ramy | 3 tyg. | W1 sl.18 („7 · zamówienie”) |
| Stan obecny | stany magazynowe w arkuszu | W2 sl.5 |
| Skutek braku planowania | stały zapas „na wszelki wypadek” | W1 sl.16 (ogólnie) |
| Terminowość w firmie | OTIF sprzedaży 88 % → cel 95 % | W3 sl.12 |

Kierownica (W1) jest poza zakresem, bo nie ma jej w opisie projektu. „Koło 1 tydz.” w W1 to czas **montażu** koła, a nie czas dostawy. Czasy dostawy koła są założeniem (Z).

## Zbiory
D = {D1…D4} dostawcy · K = {rama, koło, napęd, hamulce, siodło} · T = {1…12} tygodni

## Dostawcy (miasta Z, odległości M)
| | Miasto | Odległość od Warszawy | Koszt kursu FCA [zł] |
|---|---|---|---|
| D1 | Bydgoszcz | ~300 km | 1 700 |
| D2 | Wrocław | ~350 km | 1 950 |
| D3 | Ostrawa (CZ) | ~380 km | 2 100 |
| D4 | Berlin (DE) | ~575 km | 3 075 |

Koszt kursu (Z) = 2 · odległość · 2,5 zł/km + 200 zł opłaty stałej za kurs. Przy FCA towar ładuje dostawca.

## Oferta: cena [zł/szt.] / czas dostawy [tyg.] / pojemność [szt./tydz.] (Z, poza ramą D1 = 3 tyg. z W1)
| Komponent | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| Rama | 345 / 3 / 150 | 360 / 2 / 250 | – | – |
| Koło | 95 / 1 / 500 | – | 88 / 2 / 500 | – |
| Napęd | – | – | 185 / 2 / 300 | 170 / 3 / 250 |
| Hamulce (komplet) | – | 85 / 1 / 350 | – | 78 / 2 / 350 |
| Siodło | – | 40 / 1 / 350 | 35 / 2 / 400 | – |

Każdy komponent ma 2 dostawców i szybszy jest droższy.
- Koszyk BOM u najszybszych dostawców: 360 + 2·95 + 185 + 85 + 40 = **860 zł**.
- Najtańszy możliwy: ok. **805 zł**. Rama D1 ma pojemność 150 < 162, więc 12 ram trzeba kupić u D2.

## Rabat progowy (Z)
Rabat liczymy od całej ilości, gdy jedno zamówienie komponentu u dostawcy w tygodniu osiąga próg.

| | Rama | Koło | Napęd | Hamulce | Siodło |
|---|---|---|---|---|---|
| Próg [szt.] | ≥ 200 | ≥ 400 | ≥ 200 | ≥ 300 | ≥ 300 |
| Rabat | 4 % | 3 % | 4 % | 3 % | 5 % |

Rabat na ramę jest możliwy tylko u D2, bo pojemność D1 (150) jest mniejsza od progu (200). Wszystkie progi leżą powyżej potrzeby tygodniowej, więc rabat wymaga zamówienia na zapas. Przy koszyku 860 zł możliwy rabat wynosi najwyżej ok. 32 zł/rower.

## Pozostałe parametry (Z)
| Parametr | Wartość |
|---|---|
| Koszt utrzymania zapasu | 0,45 % wartości / tydz. (≈ 23 %/rok) |
| MOQ | 50 szt. (koła 100) na zamówienie |
| Zapas bezpieczeństwa | 1 tydz. zużycia dla ramy i napędu (dostawa do 3 tyg.), 0,5 tydz. dla pozostałych |
| Zapas początkowy | 4 tyg. zużycia (stan obecny: K3 = 12 / 4 = 3, rozdz. 4 sprawozdania) |
| Pojemność magazynu | 2 500 j.m.; rama 1,0 · koło 0,6 · napęd 0,3 · hamulce 0,1 · siodło 0,2 j.m./szt. (2,8 j.m. na rower) |
