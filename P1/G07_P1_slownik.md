# G07 P1 – słownik (projekt 1: Zaopatrzenie w komponenty)

Nazwy obowiązują wszędzie. Zmieniasz – mówisz reszcie.

**Pliki:** `G07_P1_sprawozdanie.pdf` (≤6 str.), `G07_P1_proces.bpmn` + `.bpm`, `G07_P1_architektura.archimate`

## Proces
- Nazwa: **Zaopatrzenie w komponenty** · właściciel: Kierownik zakupów · mapa BikeForge (W3 s.9): 4.2
- Start: „Tygodniowy cykl zakupów” (czas) · koniec: „Faktura zapłacona”
- Tory: Planowanie produkcji, Dział zakupów, Magazyn, Księgowość
- Partnerzy (czarne skrzynki): Dostawca komponentów, Przewoźnik (FCA – transport po naszej stronie)

## Przebieg (poziom główny, 23 elementy)
1. Pobierz zapotrzebowanie z MRP *(Planowanie)*
2. **Wyznacz plan zamówień** – model *(Zakupy)*
3. Zatwierdź plan zamówień → XOR „Plan zatwierdzony?” (nie → wróć do 2)
4. Wyślij zamówienie zakupu *(wiele instancji – dla każdego dostawcy)*
5. Odbierz potwierdzenie zamówienia + timer brzegowy „3 dni bez potwierdzenia” → Ponagl dostawcę → wróć do 5
6. AND: Zamów transport ‖ Zaktualizuj termin dostawy w Odoo
7. Dostawa otrzymana (wiadomość) *(Magazyn)*
8. Podproces **Przyjmij dostawę**: Sprawdź ilość → Sprawdź jakość → XOR „Dostawa zgodna?” (nie → Zgłoś reklamację → Dostawa zastępcza otrzymana → wróć) → Zarejestruj przyjęcie w Odoo
9. Zweryfikuj fakturę *(Księgowość)* → XOR „Faktura zgodna?” (nie → Wyjaśnij rozbieżność z dostawcą)
10. Zapłać fakturę → **Faktura zapłacona**

**Wiadomości:** zamówienie, potwierdzenie, ponaglenie (Dostawca) · zlecenie transportu, dostawa, dostawa zastępcza (Przewoźnik) · reklamacja, faktura, płatność (Dostawca)

## Dane
- Przy „Wyznacz plan zamówień”: **WEJŚCIE** „Dane do planu zamówień”, **WYJŚCIE** „Plan zamówień i zapasów”
- Inne: Zamówienie zakupu, Dokument przyjęcia, Faktura · magazyn danych: **Odoo (Zakupy, Magazyn, Faktury)**
- Parametry modelu (D=4 dostawców, K=5 komponentów, T=12 tyg.): plan montażu ~175 rowerów/tydz. (W5), BOM (2 koła na rower), ceny, progi rabatu, czasy dostawy (rama 3 tyg., koło 1 tydz. – W1), pojemność i dostępność dostawców, MOQ, koszt kursu, koszt zapasu, zapas początkowy i bezpieczeństwa, pojemność magazynu

## KPI
| | KPI | Wzór | Teraz → cel |
|---|---|---|---|
| K1 | Koszt zaopatrzenia na rower | (zakup − rabaty + transport + zapas) / liczba rowerów | 900 → 840 zł |
| K2 | Terminowość dostaw | dostawy na czas (±1 dzień) / wszystkie | 85 → 95% |
| K3 | Rotacja zapasów | zużycie / średni zapas (12 tyg.) | 3 → 4 razy |

K1 i K3 zależą od modelu. Właściciel: Kierownik zakupów (K3: Kierownik magazynu). Źródło: Odoo. Wartości = założenia (koszt roweru 1500 zł, W5).

## ArchiMate
- **Motywacja:** Zarząd, Kierownik zakupów, Dostawcy → czynniki: ceny komponentów, rabaty progowe → ocena: zamówienia ad hoc tracą rabaty i zawyżają zapas → cele: obniżyć koszt zaopatrzenia, zapewnić ciągłość montażu → wyniki: K1 ≤ 840 zł, K2 ≥ 95%, K3 ≥ 4 → zasada: zamówienia z tygodniowego planu → wymaganie: plan z modelu co tydzień ← **realizuje go proces** (proces też na tym widoku)
- **Warstwowy:** proces (właściwość `Plik BPMN = G07_P1_proces.bpmn`), role = tory BPMN; usługi Odoo Zakupy/Magazyn/Faktury + Optymalizacja zamówień; komponenty Odoo ERP, Model (PuLP); obiekty danych jak w BPMN; węzły Serwer Odoo, Środowisko solvera
- Wpływ ze znakiem „+”. Na koniec Tools → Validate Model.

## Kto co robi (wszystko dziś)
- **A:** BPMN w Bizagi (Windows) + walidacja, rozdz. 2–3, kontakt z prowadzącym
- **B:** dane i źródła, KPI, rozdz. 4 i 6 (założenia, pytania, nota o AI)
- **C:** ArchiMate, rozdz. 1 i 5, strona tytułowa, złożenie PDF, tabela wkładu, lista plików i kontrolna
- **Wszyscy na koniec:** spójność nazw i liczb, ≤6 stron. Udziały: A 35 / B 30 / C 35%.

## Założenia (rozdz. 6)
Diagram = jedno zamówienie u jednego dostawcy · FCA · rabat od całej ilości · ponaglenie maks. 2× · wartości KPI szacunkowe.
