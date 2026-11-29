# 2. Opis procesu

## Zakres i umiejscowienie
| Atrybut | Wartość | Źródło |
|---|---|---|
| Nazwa procesu | Zaopatrzenie w komponenty (procure-to-pay) | opis projektu 1 |
| Miejsce na mapie procesów | Obszar **4.2** (mapa procesów BikeForge / APQC) | W3 sl. 9 |
| Właściciel procesu | Kierownik zakupów | założenie zespołu (Z) |
| Zdarzenie początkowe | Tygodniowy cykl zakupów (zdarzenie czasowe) | Z |
| Zdarzenie końcowe | Faktura zapłacona | opis projektu 1 |
| Uczestnicy wewnętrzni (tory) | Planowanie produkcji, Dział zakupów, Magazyn, Księgowość | Z |
| Partnerzy zewnętrzni | Dostawca komponentów, Przewoźnik | opis projektu 1 |
| System informatyczny | Odoo (moduły: Zakupy, Magazyn, Faktury) + model MILP | opis projektu 1 |

## Kontekst i granice procesu
Proces obejmuje pełny cykl zaopatrzenia BikeForge w pięć grup komponentów kupowanych (ramy, koła, napędy, hamulce, siodła) od czterech dostawców (D1–D4) dla planu montażu **162 rowerów/tydz.** (700 rowerów/mies., moc 750; W3 sl. 12, W5 sl. 21) w 12-tygodniowym horyzoncie planowania. Kierownica występująca w przykładzie BOM z wykładu (W1 sl. 18) pozostaje poza zakresem projektu.

Jedna instancja procesu odpowiada obsłudze zamówienia u jednego dostawcy; wysyłka zamówień do wielu dostawców w danym tygodniu jest zamodelowana jako zadanie wieloinstancyjne. Dostawy realizowane są na warunkach **FCA** – towar ładuje dostawca, natomiast transport do magazynu w Warszawie organizuje i opłaca BikeForge, stąd **Przewoźnik** występuje jako odrębny partner procesu.

## Stan obecny a cel zmiany
Obecnie stany magazynowe są utrzymywane w arkuszu kalkulacyjnym z ręcznym przepisywaniem danych (W2 sl. 5), a zamówienia składane są doraźnie (ad hoc) u najszybszych dostawców. Brak spójnego planowania skutkuje utrzymywaniem stałego zapasu „na wszelki wypadek” (W1 sl. 16), utratą rabatów progowych oraz wysokim kosztem transportu. W stanie docelowym proces integruje cotygodniowy model optymalizacyjny MILP z systemem ERP **Odoo**, porządkując potwierdzanie terminów dostaw, przyjęcia magazynowe oraz rozliczanie faktur.
