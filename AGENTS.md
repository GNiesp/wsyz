# Kontekst dla asystentów AI

Repo zespołu G07 (3 osoby) – projekt z przedmiotu WSYZ 2026Z (Politechnika Warszawska), prowadzący dr Janusz Granat.
Wylosowany projekt: **nr 1 „Zaopatrzenie w komponenty” (procure-to-pay)** w fikcyjnej firmie BikeForge
(180 pracowników, Warszawa, rowery CITY/TREK/BF-CITY-28, ERP Odoo).

## Najpierw przeczytaj
1. [ZASADY.md](ZASADY.md) – wymagania i punktacja P1–P3
2. [P1/G07_P1_slownik.md](P1/G07_P1_slownik.md) – **ustalone nazwy i decyzje; nie zmieniaj ich bez zgody zespołu**
3. [PODZIAL_P1.md](PODZIAL_P1.md) – kto za co odpowiada

## Zasady pracy
- Pisz **krótko i konkretnie**. Zespół nie czyta długich tekstów AI. Limit sprawozdania P1: 6 stron.
- Po polsku. Nazwy zadań BPMN: czasownik + rzeczownik.
- Każda liczba ma źródło (wykład W1–W5, cennik, mapa) albo jest jawnie opisana jako założenie.
- Te same nazwy i liczby w BPMN, ArchiMate, sprawozdaniu i (później) modelu P2.
- Narzędzia: Bizagi Modeler (BPMN + symulacja, tylko Windows), Archi (ArchiMate 3.2), PuLP + CBC (P2), Odoo (P3).
- Pliki: `G07_P<etap>_<opis>`.

## Ustalone decyzje (P1)
- Mapa procesów: APQC 4.2 (W3 slajd 9). Właściciel: Kierownik zakupów.
- Warunki dostawy FCA – transport organizuje BikeForge, dlatego Przewoźnik jest partnerem.
- Instancja procesu = jedno zamówienie u jednego dostawcy; wysyłka zamówień wieloinstancyjna.
- Dane z wykładów: produkcja ≤ 750 rowerów/mies. (~175/tydz.), koszt roweru 1500 zł (W5); BOM: 2 koła; czas dostawy rama 3 tyg., koło 1 tydz. (W1).
- KPI: K1 koszt zaopatrzenia 900 → 840 zł/rower; K2 terminowość 85 → 95 %; K3 rotacja 3 → 4 /kwartał (szacunki).
- Model P2 (plan): zbiory D=4, K=5, T=12; zmienne x_dkt, y_dkt (rabat), z_dt (kurs), s_kt ≈ 588 zmiennych.

## Status
- [ ] P1 – w trakcie (termin 27.11.2026 minął – poinformować prowadzącego)
- [ ] P2 – termin 18.12.2026
- [ ] P3 – termin 22.01.2027
