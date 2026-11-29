# 3. Model BPMN

Model procesu zapisano w plikach `G07_P1_proces.bpmn` oraz `G07_P1_proces.bpm`. Diagram główny zawiera **23 elementy** (wymóg: 12–25), cztery tory w basenie **BikeForge**, dwa baseny partnerów (czarne skrzynki), wymagane bramki XOR i AND domknięte tym samym typem oraz zdarzenia pośrednie (czasowe i komunikatowe). Wszystkie zadania nazwano w konwencji „czasownik + rzeczownik”. Model przeszedł walidację Bizagi Modeler (poziom 1) bez błędów.

*[Miejsce na Rys. 3.1. Diagram współpracy procesu „Zaopatrzenie w komponenty” – poziom główny]*

## Przebieg procesu (poziom główny)
1. **Zapotrzebowanie i planowanie (Planowanie produkcji, Dział zakupów).** Zdarzenie czasowe **Tygodniowy cykl zakupów** uruchamia zadanie **Pobierz zapotrzebowanie z MRP**, które przygotowuje obiekt **Dane do planu zamówień**. Na jego podstawie zadanie **Wyznacz plan zamówień** uruchamia model optymalizacyjny MILP, generując obiekt **Plan zamówień i zapasów**. Kolejno wykonywane jest zadanie **Zatwierdź plan zamówień**; przy decyzji odmownej w bramce XOR **Plan zatwierdzony?** („Nie”) proces wraca do ponownego wyznaczenia planu.
2. **Zamówienie i potwierdzenie (Dział zakupów).** Po zatwierdzeniu („Tak”) zadanie wieloinstancyjne **Wyślij zamówienie zakupu** wysyła komunikat *Zamówienie* do dostawców oraz zapisuje **Zamówienie zakupu** w **Odoo**. Następnie zadanie **Odbierz potwierdzenie zamówienia** oczekuje na komunikat *Potwierdzenie*. Zdarzenie brzegowe czasowe **3 dni bez potwierdzenia** przerywa oczekiwanie, uruchamia **Ponagl dostawcę** (komunikat *Ponaglenie*, maks. 2 razy; dalsza eskalacja do Kierownika zakupów odbywa się poza diagramem) i wraca do oczekiwania na potwierdzenie.
3. **Organizacja transportu i aktualizacja harmonogramu (Dział zakupów).** Po potwierdzeniu bramka **AND** uruchamia równolegle zadania **Zamów transport** (komunikat *Zlecenie transportu* do Przewoźnika zgodnie z FCA) oraz **Zaktualizuj termin dostawy w Odoo** (zapis w Odoo). Ścieżki synchronizuje zamykająca bramka **AND**.
4. **Dostawa i przyjęcie (Magazyn).** Zdarzenie pośrednie komunikatu **Dostawa otrzymana** (komunikat *Dostawa* od Przewoźnika) uruchamia podproces **Przyjmij dostawę**, który kończy się wystawieniem obiektu **Dokument przyjęcia** i aktualizacją stanów w **Odoo**.
5. **Weryfikacja i płatność (Księgowość).** Zadanie **Zweryfikuj fakturę** odbiera komunikat *Faktura* od Dostawcy i zestawia go z **Dokumentem przyjęcia** oraz danymi w **Odoo**. Jeśli bramka XOR **Faktura zgodna?** wykaże rozbieżność („Nie”), wykonywane jest zadanie **Wyjaśnij rozbieżność z dostawcą** z powrotem do ponownej weryfikacji. Zgodna faktura („Tak”) trafia do zadania **Zapłać fakturę** (komunikat *Płatność* do Dostawcy, zapis rozliczenia w Odoo), kończąc proces zdarzeniem **Faktura zapłacona**.

## Podproces „Przyjmij dostawę”
*[Miejsce na Rys. 3.2. Podproces „Przyjmij dostawę”]*

Podproces obejmuje sekwencyjnie zadania **Sprawdź ilość** oraz **Sprawdź jakość**, po których bramka XOR **Dostawa zgodna?** rozstrzyga wynik kontroli. W przypadku niezgodności („Nie”) realizowane jest zadanie **Zgłoś reklamację** (komunikat *Reklamacja* do Dostawcy), a następnie oczekiwanie na zdarzenie pośrednie **Dostawa zastępcza otrzymana** (komunikat *Dostawa zastępcza* od Przewoźnika) i powrót do ponownej kontroli. Zgodna dostawa („Tak”) kończy się zadaniem **Zarejestruj przyjęcie w Odoo**.

## Obiekty danych, magazyn danych i wiadomości

**Tabela 3.1. Obiekty danych i magazyn danych w modelu BPMN**

| Element | Typ | Powiązane zadania | Rola w procesie |
|---|---|---|---|
| Dane do planu zamówień | Obiekt danych (WEJŚCIE) | Pobierz zapotrzebowanie z MRP → **Wyznacz plan zamówień** | Zapotrzebowanie MRP, stany zapasów, cenniki, progi rabatowe, czasy dostaw i pojemności (wejście modelu MILP) |
| Plan zamówień i zapasów | Obiekt danych (WYJŚCIE) | **Wyznacz plan zamówień** → Zatwierdź plan zamówień | Wynik modelu MILP: wielkości zamówień u dostawców i planowany poziom zapasów na 12 tygodni |
| Zamówienie zakupu | Obiekt danych | Wyślij zamówienie zakupu | Zatwierdzone zamówienie kierowane do dostawcy |
| Dokument przyjęcia | Obiekt danych | Przyjmij dostawę → Zweryfikuj fakturę | Potwierdzenie ilościowo-jakościowe przyjętej dostawy |
| Faktura | Obiekt danych | Zweryfikuj fakturę | Dokument rozliczeniowy od dostawcy |
| Odoo (Zakupy, Magazyn, Faktury) | Magazyn danych | Wyślij zamówienie zakupu, Zaktualizuj termin dostawy w Odoo, Przyjmij dostawę, Zweryfikuj fakturę, Zapłać fakturę | Centralny rejestr zamówień, terminów, ruchów magazynowych i rozliczeń (źródło danych KPI) |

**Tabela 3.2. Przepływy wiadomości (Message Flows)**

| Kierunek | Wiadomości |
|---|---|
| BikeForge → Dostawca komponentów | Zamówienie, Ponaglenie, Reklamacja, Płatność |
| Dostawca komponentów → BikeForge | Potwierdzenie, Faktura |
| BikeForge → Przewoźnik | Zlecenie transportu |
| Przewoźnik → BikeForge | Dostawa, Dostawa zastępcza |
