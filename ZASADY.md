# Zasady – streszczenie (źródło: „WSYZ 2026Z – Zadania projektowe: zasady” i „…projekty do losowania”)

## Projekt 1 – Zaopatrzenie w komponenty
- Proces: od zapotrzebowania z MRP do zapłaty faktury. Partnerzy: dostawcy, przewoźnik.
- Model (MILP): ile czego zamówić u którego dostawcy w którym tygodniu; binarnie – czy przekroczony próg rabatu; zapas na koniec tygodnia. Cel: min. koszt zakupu + transportu + zapasu. Instancja ok. 4 dostawców × 5 komponentów × 12 tygodni.
- KPI z opisu: koszt zaopatrzenia na rower, terminowość dostaw, rotacja zapasów.
- Scenariusze (P3): dostawca ram niedostępny 3 tyg.; ceny stali/aluminium +15%; próg rabatu ×2.
- Odoo: Zakupy, Magazyn – zamówienie z cennika → przyjęcie → faktura.

## P1 (8 pkt) – sprawozdanie ≤ 6 stron
| Element | Pkt | Wymóg |
|---|---|---|
| Zakres | 0,5 | miejsce na mapie procesów, start, koniec, właściciel |
| Diagram współpracy | 2 | basen BikeForge ≥ 3 tory; ≥ 2 partnerów (czarna skrzynka); wiadomości; podproces |
| Obiekty danych | 1 | wejście/wyjście modelu przy zadaniu, które go uruchamia; magazyn danych Odoo |
| Poprawność i styl | 1 | zadania „czasownik + rzeczownik”; bramki zamknięte tym samym typem; Bizagi poziom 1 bez błędów |
| KPI | 1 | 3 KPI: definicja, wartość obecna, cel; ≥ 1 zależy od modelu |
| ArchiMate | 1,5 | widok motywacji + warstwowy; proces ma właściwość z nazwą pliku .bpmn |
| Jakość | 1 | patrz niżej |

BPMN: 12–25 elementów na poziomie głównym, ≥ 1 XOR, ≥ 1 AND, ≥ 1 zdarzenie pośrednie.
Układ sprawozdania: strona tytułowa → 1. Karta zespołu → 2. Opis procesu → 3. Model BPMN → 4. KPI → 5. ArchiMate → 6. Założenia i pytania → tabela wkładu, lista plików, lista kontrolna.

## P2 (14 pkt) – sprawozdanie ≤ 8 stron, pliki: model, dane, log solvera
- Specyfikacja (5): zbiory, parametry, zmienne z jednostkami; cel i grupy ograniczeń z komentarzem; niezależna od danych.
- Dane (2,5): źródło każdej wartości, osobny plik (.dat/.csv/.xlsx).
- Rozwiązanie (2,5): działa (PuLP/AMPL/Pyomo), status, weryfikacja na małej instancji.
- Interpretacja (2,5): co to znaczy dla kierownika; ograniczenia aktywne / wrażliwość.
- Wymogi modelu: ≥ 3 zbiory indeksów, ≥ 8 okresów lub binarne, ≥ 4 grupy ograniczeń, ≥ 100 zmiennych, darmowy solver (CBC/HiGHS) w kilka minut. Przy MILP podać lukę optymalności. Porównać z rozwiązaniem odniesienia (stan obecny / prosta reguła).

## P3 (16 pkt) – sprawozdanie ≤ 15 stron
Model w procesie 2,5 · Odoo 2,5 (mapowanie, przypadek end-to-end, eksport do modelu) · scenariusze 3 (2–3, tylko zmiana danych) · symulacja Bizagi 3,5 (poziomy 1–3, stan obecny vs po zmianie) · kokpit KPI 1,5 · wnioski dla zarządu 1,5 · jakość 1,5 (+ tabela poprawek po P1/P2).

## Jakość sprawozdania (każdy etap)
Kompletność układu · rysunki czytelne, numerowane, omówione · spójność liczb tekst ↔ pliki · źródło lub założenie przy każdej danej · limit stron, nazwy plików.

## Inne
- Nazwy plików: `G07_P<etap>_<opis>`.
- Role: A – proces (P1), B – optymalizacja (P2), C – scenariusze i symulacja (P3); zadania roli D dzielą B i C.
- Tabela wkładu z konkretnymi zadaniami i %, nie „wszyscy po równo”.
- AI dozwolone; w sprawozdaniu opisać do czego i jak sprawdzono. Każdy musi umieć objaśnić model.
- Poprawa: liczy się 0,8 × przyrost punktów. Brak kary za spóźnienie w zasadach.
- Prezentacja: 15 min, 10–14 slajdów, każdy ≥ 3 min. Nieobecność nieusprawiedliwiona = −50% pkt z P3.
