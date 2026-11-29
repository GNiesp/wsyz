# G07 P2 – notatki B (z recenzji P1; nie do oddania)

Wstępny model kontrolny (PuLP + HiGHS) napisał asystent AI. Model P2 budujemy sami. Te punkty trzeba rozstrzygnąć w specyfikacji.

## Do zdefiniowania w danych / modelu
- **Dostawy w drodze na start.** Bez nich model jest niewykonalny: rama i napęd spadają poniżej zapasu bezpieczeństwa w tyg. 2. Propozycja: 1 tydz. zużycia każdego komponentu, przyjazd w tyg. 2.
- **Zapas końcowy.** Przy „≥ zapas początkowy (2 tyg.)” model daje 755 zł/rower, bo darmowa dostawa w drodze pokrywa tydzień zużycia. Przy „≥ 3 tyg. (zapas początkowy + w drodze)” daje ok. 824 zł/rower (821 / −31 / 28 / 6). Wymagać: zakupy w horyzoncie = zużycie.
- **Kurs z_dt** liczymy w tygodniu przyjazdu: jeden kurs przywozi wszystko, co w tygodniu przyjeżdża od dostawcy.
- **Pojemność dostawcy** to ilość dostarczana w tygodniu. Ustalić, czy niedostępność dotyczy zamówień, czy dostaw.
- **Koszt zapasu** liczymy od stanu na koniec tygodnia. Ustalić, po jakiej cenie wyceniamy zapas.
- Ustalić, co z zamówieniami, które nie dotrą przed końcem tyg. 12.
- **Liczba zmiennych.** 588 to za mało. Z binarnym zamówieniem pod MOQ i podziałem ilości na część z rabatem i bez wychodzi ok. 1 068. Tylko 10 par (dostawca, komponent) ma ofertę.

## KPI i scenariusze
- Wstępny model trzyma ok. 1,5 tyg. zapasu, czyli K3 ≈ 8. Cel K3 ≥ 4 jest trywialny, więc w P2 proponuję ≥ 6.
- Cel K1 ≤ 840: uzasadnić wynikiem modelu (ok. 824) plus rezerwą ok. 2 %.
- Scenariusz „rama niedostępna 3 tyg.” zmienia prawie nic (+0,5 zł/rower), bo model robi zapas przed przerwą. Rozważyć dłuższą przerwę albo wyłączenie D3 lub D4.

## Do uzgodnienia z zespołem (słownik / AGENTS.md)
1. „Koło 1 tydz.” w W1 sl.18 to czas montażu, a nie dostawy.
2. Plan montażu 162/tydz. (700/mies., W3 sl.12) zamiast ~175 (moc 750).
3. Jednostka K3: „/12 tyg.” (AGENTS.md ma „/kwartał”).
4. Numeracja źródeł: wszędzie numery slajdów ze stopki, nie stron PDF (slajd = strona PDF − 1 w W2, W3, W5). „W3 slajd 9” w słowniku jest poprawny (mapa BikeForge).
