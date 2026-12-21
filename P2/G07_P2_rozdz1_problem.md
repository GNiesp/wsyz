# 1. Problem decyzyjny i miejsce modelu w procesie

## 1.1. Kontekst i podmiot decyzyjny
Firma BikeForge produkuje seryjnie rowery (plan montażu **162 rowery/tydz.**, tj. 700 rowerów/mies., W3 sl. 12) i zaopatruje się w pięć grup komponentów kupowanych (ramy, koła, napędy, hamulce, siodła) u czterech dostawców (D1–D4) na warunkach **FCA** (transport organizuje i opłaca BikeForge). Dotychczasowe zamawianie doraźne (ad hoc) u najszybszych dostawców prowadzi do wysokich cen zakupu, utraty rabatów progowych, rozdrobnionych kursów transportowych oraz nadmiernego zapasu „na wszelki wypadek” (W1 sl. 16).

Decydentem jest **Kierownik zakupów** (właściciel procesu *Zaopatrzenie w komponenty*, obszar 4.2 na mapie procesów BikeForge, W3 sl. 9). Decyzje planistyczne podejmuje **co tydzień** w ramach cyklu zakupowego, obejmującego kroczący horyzont **12 tygodni**.

## 1.2. Zakres decyzji i cel optymalizacji
W każdym tygodniu horyzontu model wspiera podjęcie trzech powiązanych decyzji:
1. **Wielkość i alokacja zamówień:** ile sztuk każdego komponentu zamówić u którego dostawcy i w którym tygodniu, z uwzględnieniem czasów dostaw (1–3 tyg.), minimalnych wielkości zamówień (MOQ) oraz tygodniowych pojemności dostawców.
2. **Rabaty progowe i transport FCA:** czy powiększyć partię zamówienia ponad próg rabatu (decyzja binarna) oraz w których tygodniach zamawiać kursy przewoźnika, łącząc różne komponenty od tego samego dostawcy w jeden transport.
3. **Polityka zapasów:** jaki stan zapasu utrzymywać na koniec każdego tygodnia, aby zapewnić ciągłość montażu (zapas bezpieczeństwa, brak braków), zmieścić się w pojemności magazynu (2 500 j.m.) i nie wyprzedać zapasu na koniec horyzontu.

Celem jest **minimalizacja łącznego kosztu zaopatrzenia** w 12 tygodniach (zakup brutto − rabaty progowe + transport FCA + utrzymanie zapasu), co bezpośrednio przekłada się na realizację celów KPI z etapu P1: obniżenie kosztu zaopatrzenia na rower (**K1 ≤ 840 zł/rower**) oraz podniesienie rotacji zapasów (**K3 ≥ 4 razy / 12 tyg.**).

## 1.3. Miejsce modelu w procesie BPMN
Model optymalizacyjny MILP jest osadzony bezpośrednio w procesie *Zaopatrzenie w komponenty* (`G07_P1_proces.bpmn`, tor **Dział zakupów**):

| Element procesu (P1) | Rola w etapie P2 | Odpowiadający plik / artefakt |
|---|---|---|
| Zdarzenie początkowe | **Tygodniowy cykl zakupów** (czasowe) inicjuje pobranie danych MRP | – |
| Zadanie poprzedzające | **Pobierz zapotrzebowanie z MRP** (tor: Planowanie produkcji) | – |
| Obiekt danych (WEJŚCIE) | **Dane do planu zamówień** – plan montażu, BOM, stany, cenniki, progi, czasy, pojemności | `G07_P2_dane.xlsx` |
| Zadanie uruchamiające model | **Wyznacz plan zamówień** (tor: Dział zakupów) – wywołanie solvera MILP | `G07_P2_model.py` |
| Obiekt danych (WYJŚCIE) | **Plan zamówień i zapasów** – harmonogram zamówień, kursów i zapasów na 12 tyg. | `G07_P2_wyniki.xlsx` |
| Zadanie następujące | **Zatwierdź plan zamówień** → bramka XOR **Plan zatwierdzony?** (przy „Nie” korekta danych i ponowne uruchomienie modelu; przy „Tak” wysyłka zamówień w Odoo) | – |

Rozdzielenie specyfikacji i kodu modelu (`G07_P2_model.py`) od arkusza wejściowego (`G07_P2_dane.xlsx`) umożliwia Kierownikowi zakupów cotygodniową aktualizację danych z Odoo oraz testowanie scenariuszy zakłóceń (w P2 i P3) bez ingerencji w program.
