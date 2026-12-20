# 5. Weryfikacja modelu na małej instancji i kontrola ograniczeń

Aby potwierdzić, że implementacja w `G07_P2_model.py` odpowiada specyfikacji matematycznej z rozdziału 2, przygotowano małą instancję `G07_P2_dane_mala.xlsx`, rozwiązaną najpierw ręcznie (analitycznie), a następnie porównaną z wynikiem modelu. Dodatkowo zweryfikowano spełnienie wszystkich grup ograniczeń dla instancji małej i pełnej.

## 5.1. Mała instancja (`G07_P2_dane_mala.xlsx`)

Instancja obejmuje **2 dostawców** (`D1`, `D2`), **2 komponenty** (`rama`, `koło`) oraz **4 tygodnie** ($B_t = 162$ rowery/tydz., łącznie 648 rowerów). Parametry globalne ($h = 0{,}45\text{ \%/tydz.}$, $W = 2\,500\text{ j.m.}$), koszty kursów ($f_{D1} = 1\,700\text{ zł}$, $f_{D2} = 1\,950\text{ zł}$), ceny, czasy dostaw, pojemności, MOQ i rabaty są identyczne jak w instancji bazowej. Zbiór ofert $O$ ma 3 pary, co daje tylko **6 możliwych zamówień** w zbiorze $A$:
- `(D1, rama)`: $c=345\text{ zł}$, $L=3$, $C=150$ → możliwe tylko $t=1$ (dostawa w tyg. 4),
- `(D2, rama)`: $c=360\text{ zł}$, $L=2$, $C=250$ → $t \in \{1, 2\}$ (dostawy w tyg. 3 i 4),
- `(D1, koło)`: $c=95\text{ zł}$, $L=1$, $C=500$ → $t \in \{1, 2, 3\}$ (dostawy w tyg. 2, 3 i 4).

Zapasy startowe, bezpieczeństwa i końcowe wynoszą:
- `rama`: $s^0 = 486$, $s^{min} = 162$, $s^4 = 162$ szt.,
- `koło`: $s^0 = 972$, $s^{min} = 162$, $s^4 = 324$ szt.

## 5.2. Ręczne wyznaczenie rozwiązania optymalnego

**Krok 1. Minimalne dostawy wynikające z bilansu (1)–(3):**
- **Rama:** zużycie w 4 tyg. wynosi $4 \cdot 162 = 648$ szt. Przy $s^0 = 486$ i $s^4 \ge 162$ trzeba dostarczyć co najmniej $648 + 162 - 486 = \mathbf{324\text{ szt.}}$ W tyg. 1–2 zapas spada ($486 \to 324 \to 162$), więc w tyg. 3 musi przyjechać co najmniej **162 szt.** (możliwe tylko z D2, zam. w tyg. 1), inaczej zapas spadnie poniżej $s^{min} = 162$.
- **Koło:** zużycie wynosi $4 \cdot 324 = 1\,296$ szt. Przy $s^0 = 972$ i $s^4 \ge 324$ trzeba dostarczyć co najmniej $1\,296 + 324 - 972 = \mathbf{648\text{ szt.}}$ Ponieważ jedynym dostawcą jest D1 z limitem $C = 500$, potrzebne są co najmniej **2 dostawy** (2 kursy D1), przy czym suma dostaw w tyg. 2–3 musi wynieść co najmniej 162 szt.

**Krok 2. Wybór optymalnych partii i konsolidacja kursów:**
- **Rama:** u D2 po rabacie 4 % sztuka kosztuje $360 \cdot 0{,}96 = 345{,}60\text{ zł}$ (plus $1{,}62\text{ zł}$ zapasu w tyg. 3), czyli jest droższa niż u D1 ($345{,}00\text{ zł}$). Jednocześnie dostawa z D1 w tyg. 4 może jechać **wspólnym kursem z kołami** (oszczędność drugiego kursu D2 = $1\,950\text{ zł}$). Najlepiej więc zamówić u D2 dokładnie próg rabatu (**200 szt.** z dostawą w tyg. 3, rabat $2\,880\text{ zł}$), a brakujące **124 szt.** ($50 \le 124 \le 150$) u D1 z dostawą w tyg. 4. Alternatywa bez rabatu u D2 (`174 + 150`) jest droższa o $2\,447{,}88\text{ zł}$, a zakup wyłącznie u D2 (`250 + 74`) wymaga drugiego kursu D2 i jest droższy o $3\,171{,}00\text{ zł}$.
- **Koło:** dostawa w tyg. 2 niepotrzebnie zwiększa zapas, więc optymalne są dostawy w tyg. 3 i 4 (z wspólnym kursem D1 w tyg. 4). Aby zmaksymalizować rabat 3 % (próg 400 szt.) i jednocześnie ograniczyć zapas w tyg. 3, w tyg. 3 należy przywieźć dokładnie wymagane minimum (**162 szt.**, bez rabatu), a w tyg. 4 resztę (**486 szt.** $\le 500$, z rabatem 3 % = $1\,385{,}10\text{ zł}$). Odwrotny wariant (`500` w tyg. 3 + `148` w tyg. 4) daje o $39{,}90\text{ zł}$ większy rabat, ale podnosi koszt zapasu w tyg. 3 o $144{,}50\text{ zł}$, więc jest droższy o $104{,}60\text{ zł}$.

**Krok 3. Ręczne wyliczenie funkcji celu:**
- **Zakup:** $200 \cdot 360 + 124 \cdot 345 + (162 + 486) \cdot 95 = 72\,000 + 42\,780 + 61\,560 = \mathbf{176\,340{,}00\text{ zł}}$
- **Rabaty:** $-(200 \cdot 360 \cdot 0{,}04 + 486 \cdot 95 \cdot 0{,}03) = -(2\,880{,}00 + 1\,385{,}10) = \mathbf{-4\,265{,}10\text{ zł}}$
- **Transport (3 kursy):** D2 w tyg. 3 ($1\,950$) + D1 w tyg. 3 ($1\,700$) + wspólny kurs D1 w tyg. 4 ($1\,700$) $= \mathbf{5\,350{,}00\text{ zł}}$
- **Zapas:** stany końcowe ramy $(324, 162, 200, 162)$ (suma $848$) i koła $(648, 324, 162, 324)$ (suma $1\,458$):
  $$0{,}0045 \cdot (360 \cdot 848 + 95 \cdot 1\,458) = 0{,}0045 \cdot 443\,790 = \mathbf{1\,997{,}055 \approx 1\,997{,}05\text{ zł}}$$
- **Razem:** $176\,340{,}00 - 4\,265{,}10 + 5\,350{,}00 + 1\,997{,}055 = \mathbf{179\,421{,}955 \approx 179\,421{,}95\text{ zł}}$.

## 5.3. Zestawienie planu optymalnego małej instancji

| Dostawca | Komponent | Tydz. zam. | Tydz. dost. | Ilość [szt.] | Rabat | Kurs |
|---|---|---:|---:|---:|---:|---|
| D2 | rama | 1 | 3 | 200 | tak (4 %) | D2, tyg. 3 |
| D1 | rama | 1 | 4 | 124 | nie | D1, tyg. 4 (wspólny) |
| D1 | koło | 2 | 3 | 162 | nie | D1, tyg. 3 |
| D1 | koło | 3 | 4 | 486 | tak (3 %) | D1, tyg. 4 (wspólny) |

| Tydzień $t$ | Zapas ramy $s_{\text{rama},t}$ | Zapas koła $s_{\text{koło},t}$ | Zajętość magazynu [j.m.] | Limit $W$ [j.m.] |
|---:|---:|---:|---:|---:|
| 1 | 324 | 648 | 712,8 | 2 500 |
| 2 | 162 | 324 | 356,4 | 2 500 |
| 3 | 200 | 162 | 297,2 | 2 500 |
| 4 | 162 | 324 | 356,4 | 2 500 |

**Porównanie z wynikiem solvera (`G07_P2_wyniki_mala.xlsx`, `G07_P2_log_mala.txt`):** uruchomienie `G07_P2_model.py` (HiGHS 1.16.1, 40 zmiennych: 8 ciągłych, 12 całkowitych, 20 binarnych; 58 ograniczeń) zwraca status **Optimal** w czasie `< 0,1 s` z luką **0 %** i identycznym planem zamówień, kursów, zapasów oraz kosztem **179 421,95 zł** (wszystkie składniki zgodne z rachunkiem ręcznym co do grosza; `kontrola ograniczeń: OK`).

## 5.4. Kontrola ograniczeń (mała i pełna instancja)

Skrypt `G07_P2_model.py` zawiera niezależną funkcję `sprawdz()`, która po rozwiązaniu modelu odtwarza stany zapasów i koszt wyłącznie z wynikowych zamówień i kursów (bez udziału PuLP) i weryfikuje wszystkie 5 grup ograniczeń ze specyfikacji:

| Grupa ograniczeń | Warunek sprawdzany w `sprawdz()` | Mała instancja | Pełna instancja (`G07_P2_wyniki.xlsx`) |
|---|---|---|---|
| I. Zapas i ciągłość (1)–(3) | Bilans $s_{kt}$, $s_{kt} \ge s^{min}_k$, $s_{kN} \ge s^N_k$ | OK ($s_4 = 162 / 324$) | OK ($s_{12} = s^0$, brak braków) |
| II. Magazyn (4) | $\sum_k v_k s_{kt} \le 2\,500\text{ j.m.}$ | OK (maks. 712,8 j.m.) | OK (maks. 1 814,4 j.m. = 72,6 %) |
| III. Warunki dostawców (5)–(6) | $m_k \le q \le C_{dk} a_{dt}$ | OK (124–486 szt.) | OK (wszystkie 36 zamówień) |
| IV. Rabat progowy (7)–(8) | $r=1 \Rightarrow q \ge P_k$, jedna cena | OK (200 ≥ 200, 486 ≥ 400) | OK (36/36 zamówień ≥ próg) |
| V. Transport (9) | Każda dostawa ma aktywny kurs $z_{d,t+L}$ | OK (3 kursy, 1 wspólny) | OK (23 kursy) |
| Spójność funkcji celu | Koszt z kontroli = wartość celu solvera | OK (179 421,95 zł) | OK (1 605 054,48 zł) |
