# 4. KPI

Okres pomiaru to 12 tygodni, czyli horyzont modelu. Stany magazynowe są dziś w arkuszu (W2 sl.5), a KPI zakupów nie są mierzone (założenie). Wartości obecne to więc szacunki zespołu z danych w załączniku `G07_P1_dane.md`. Docelowym źródłem danych będzie Odoo.

**Tabela 4.1. KPI procesu „Zaopatrzenie w komponenty”**

| | Nazwa [jedn.] | Definicja (wzór) | Obecnie | Cel | Źródło danych (docelowo) | Właściciel |
|---|---|---|---|---|---|---|
| K1 | Koszt zaopatrzenia na rower [zł/rower] | (zakup − rabaty + transport + utrzymanie zapasu) / liczba zmontowanych rowerów | 900 | ≤ 840 | Odoo Zakupy, faktury przewoźnika, Odoo Magazyn (wycena) | Kierownik zakupów |
| K2 | Terminowość dostaw [%] | dostawy przyjęte w terminie potwierdzonym ± 1 dzień / wszystkie dostawy · 100 | 85 | ≥ 95 | Odoo: termin w zamówieniu zakupu vs data dokumentu przyjęcia | Kierownik zakupów |
| K3 | Rotacja zapasów [razy / 12 tyg.] | wartość zużycia komponentów / średnia wartość zapasu na koniec tygodnia | 3 | ≥ 4 | Odoo Magazyn (ruchy, wycena) | Kierownik magazynu |

**Tabela 4.2. Skład obecnego K1 [zł/rower]** (plan 162 rowery/tydz.)

| Zakup | Rabaty | Transport | Zapas | Razem |
|---|---|---|---|---|
| 860 | −10 | 35 | 15 | 900 |

![Rys. 4.1](rysunki/G07_P1_rys4_1_K1.png)

**Rys. 4.1. Skład kosztu zaopatrzenia na rower (K1, stan obecny) [zł/rower]**. Zakup komponentów to ok. 95 % kosztu. Transport i zapas dodają 50 zł, a rabaty odejmują tylko 10 zł. Model P2 ma obniżyć głównie zakup (tańsi dostawcy) i transport (łączenie kursów).

**Skąd te liczby.** Zamówienia idą ad hoc u najszybszych dostawców D1–D3.
- **Zakup:** koszyk BOM kosztuje u nich 860 zł.
- **Transport:** 3 kursy tygodniowo dają 5 750 zł na 162 rowery, czyli ok. 35 zł/rower.
- **Zapas:** bez planu firma trzyma zapas „na wszelki wypadek” (W1 sl.16), ok. 4 tyg. Stąd K3 = 12 / 4 = 3 i koszt zapasu 4 · 860 zł · 0,45 % ≈ 15 zł.
- **Rabaty:** bieżące zamówienia (ok. 162 szt./tydz.) nie osiągają progów rabatu. Rabat łapią tylko sporadyczne duże zamówienia na zapas, ok. 1/3 z możliwych 32 zł, czyli −10 zł.

**Zależność od modelu.** K1 i K3 zależą od modelu P2. K1 to funkcja celu podzielona przez liczbę rowerów, a K3 wynika z zapasu s_kt. Plan z modelu pozwala zamawiać u tańszych, wolniejszych dostawców (koszyk od 805 zł), łączyć kursy i świadomie łapać rabaty. Cele K1 i K3 to szacunki zespołu, które zweryfikuje model w P2.

**K2** zależy od procesu. Wpływają na nie timer „3 dni bez potwierdzenia” z zadaniem „Ponagl dostawcę” oraz zadanie „Zaktualizuj termin dostawy w Odoo”. Wartość 85 % to założenie, poniżej firmowego OTIF sprzedaży (88 % → cel 95 %, W3 sl.12). K2 mierzy tylko termin, nie kompletność, więc nie jest to OTIF.
