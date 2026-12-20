# 2. Specyfikacja modelu

Model wyznacza plan zamówień na 12 tygodni. Uruchamia go zadanie BPMN **Wyznacz plan zamówień**: wejściem jest obiekt **Dane do planu zamówień** (`G07_P2_dane.xlsx`), a wyjściem **Plan zamówień i zapasów** (`G07_P2_wyniki.xlsx`). Jest to zadanie MILP. Zapis nie zawiera liczb, wszystkie wartości są w pliku danych.

## 2.1. Zbiory

| Oznaczenie | Znaczenie |
|---|---|
| $D$ | dostawcy, indeks $d$ |
| $K$ | komponenty, indeks $k$ |
| $T = \{1,\dots,N\}$ | tygodnie, indeks $t$ |
| $O \subseteq D \times K$ | oferta: pary (dostawca, komponent), które można kupić |
| $A = \{(d,k,t) : (d,k) \in O,\ t \in T,\ t + L_{dk} \le N\}$ | możliwe zamówienia: tylko takie, które dotrą do końca horyzontu |

## 2.2. Parametry

| Oznaczenie | Znaczenie | Jednostka |
|---|---|---|
| $B_t$ | plan montażu w tygodniu $t$ | rowery/tydz. |
| $b_k$ | liczba sztuk komponentu na rower (BOM) | szt./rower |
| $c_{dk}$ | cena komponentu $k$ u dostawcy $d$ | zł/szt. |
| $\rho_k$ | rabat po osiągnięciu progu, od całej ilości | – |
| $P_k$ | próg rabatu | szt./zamówienie |
| $m_k$ | minimalna wielkość zamówienia (MOQ) | szt./zamówienie |
| $L_{dk}$ | czas dostawy, całkowity ≥ 0 | tyg. |
| $C_{dk}$ | pojemność dostawcy | szt./tydz. |
| $a_{dt}$ | dostępność: 1, gdy dostawca $d$ przyjmuje zamówienia w tygodniu $t$ | 0/1 |
| $f_d$ | koszt jednego kursu od dostawcy $d$ (FCA) | zł/kurs |
| $h$ | koszt utrzymania zapasu jako część jego wartości | 1/tydz. |
| $w_k$ | wartość sztuki do wyceny zapasu | zł/szt. |
| $v_k$ | miejsce zajmowane w magazynie | j.m./szt. |
| $W$ | pojemność magazynu | j.m. |
| $s^0_k,\ s^{min}_k,\ s^{N}_k$ | zapas początkowy, bezpieczeństwa, wymagany na koniec horyzontu | szt. |
| $g_{kt}$ | dostawy w drodze z wcześniejszych zamówień | szt. |

## 2.3. Zmienne decyzyjne

| Oznaczenie | Znaczenie | Typ, jednostka |
|---|---|---|
| $x_{dkt}$ | ilość zamówiona w tygodniu $t$ po cenie zwykłej | całkowita ≥ 0, szt. |
| $x^r_{dkt}$ | ilość zamówiona w tygodniu $t$ po cenie z rabatem | całkowita ≥ 0, szt. |
| $y_{dkt}$ | 1, gdy składamy zamówienie bez rabatu | binarna |
| $r_{dkt}$ | 1, gdy zamówienie osiąga próg rabatu | binarna |
| $z_{dt}$ | 1, gdy w tygodniu $t$ przyjeżdża kurs od dostawcy $d$ | binarna |
| $s_{kt}$ | zapas na koniec tygodnia $t$ | ciągła ≥ 0, szt. |

Decyzje z opisu projektu: a) $x, x^r$; b) $r$; c) $s$. Zapas może być zmienną ciągłą, bo bilans (1) z całkowitych danych i zamówień i tak daje liczby całkowite.

## 2.4. Funkcja celu

Minimalizujemy koszt zaopatrzenia w całym horyzoncie [zł]:

$$
\min\ \underbrace{\sum_{(d,k,t)\in A} c_{dk}\,(x_{dkt}+x^r_{dkt})}_{\text{zakup}}
-\underbrace{\sum_{(d,k,t)\in A} \rho_k\,c_{dk}\,x^r_{dkt}}_{\text{rabaty}}
+\underbrace{\sum_{d\in D}\sum_{t\in T} f_d\,z_{dt}}_{\text{transport}}
+\underbrace{\sum_{k\in K}\sum_{t\in T} h\,w_k\,s_{kt}}_{\text{utrzymanie zapasu}}
$$

Podzielona przez liczbę rowerów $\sum_t B_t$ daje KPI **K1** [zł/rower].

## 2.5. Ograniczenia

**Grupa I. Zapas i ciągłość montażu**

$$s_{kt} = s_{k,t-1} + g_{kt} + \sum_{d:\,(d,k,t-L_{dk})\in A}\left(x_{dk,t-L_{dk}} + x^r_{dk,t-L_{dk}}\right) - b_k B_t \qquad \forall k,t,\quad s_{k0}=s^0_k \tag{1}$$

$$s_{kt} \ge s^{min}_k \qquad \forall k,t \tag{2}$$

$$s_{kN} \ge s^{N}_k \qquad \forall k \tag{3}$$

(1) Zapas rośnie o dostawy, które przyjechały w danym tygodniu, i maleje o zużycie na montaż. (2) Zapas bezpieczeństwa zmniejsza ryzyko przestoju przy opóźnionej dostawie, a braki są niedozwolone. (3) Bez tego warunku model wyprzedałby magazyn na koniec i pozornie obniżył koszt.

**Grupa II. Magazyn**

$$\sum_{k\in K} v_k\,s_{kt} \le W \qquad \forall t \tag{4}$$

(4) Zapas wszystkich komponentów na koniec tygodnia musi zmieścić się we wspólnym magazynie.

**Grupa III. Warunki dostawców**

$$x_{dkt} \ge m_k\,y_{dkt} \qquad \forall (d,k,t)\in A \tag{5}$$

$$x_{dkt} \le C_{dk}\,a_{dt}\,y_{dkt}, \qquad x^r_{dkt} \le C_{dk}\,a_{dt}\,r_{dkt} \qquad \forall (d,k,t)\in A \tag{6}$$

(5) Zamawiamy co najmniej MOQ albo nic. (6) Zamówienie nie przekracza pojemności dostawcy, a w tygodniu niedostępności jest niemożliwe.

**Grupa IV. Rabat progowy**

$$x^r_{dkt} \ge \max(P_k, m_k)\,r_{dkt} \qquad \forall (d,k,t)\in A \tag{7}$$

$$y_{dkt} + r_{dkt} \le 1 \qquad \forall (d,k,t)\in A \tag{8}$$

(7) Cena z rabatem obowiązuje dopiero od progu. (8) Całe zamówienie ma jedną cenę: zwykłą albo z rabatem. Dzięki podziałowi ilości na $x$ i $x^r$ model pozostaje liniowy.

**Grupa V. Transport**

$$y_{dkt} + r_{dkt} \le z_{d,\,t+L_{dk}} \qquad \forall (d,k,t)\in A \tag{9}$$

(9) Każda dostawa wymaga kursu w tygodniu przyjazdu. Jeden kurs zabiera wszystko, co w tym tygodniu przyjeżdża od dostawcy, więc opłaca się łączyć komponenty.

## 2.6. Założenia modelu

1. Jedno zamówienie = jeden komponent u jednego dostawcy w jednym tygodniu. Próg rabatu dotyczy jego ilości.
2. Dostawa przyjeżdża na początku tygodnia $t + L_{dk}$ i jest dostępna dla montażu w tym samym tygodniu.
3. W instancji bazowej wymagany zapas końcowy jest równy początkowemu ($s^N_k = s^0_k$). Plan nie może więc obniżyć kosztu przez wyprzedanie magazynu, a K1 można porównać z szacowanym stanem obecnym. Mała instancja ma inny zapas końcowy i służy tylko do weryfikacji.
4. Zapas wyceniamy po stałej cenie najszybszego dostawcy, tak jak w KPI z P1.
5. Pojemność magazynu sprawdzamy na koniec tygodnia, a nie w chwili dostawy.
6. Koszt kursu nie zależy od ładunku, a ładowność auta nie jest ograniczona. Plan montażu i czasy dostaw są pewne.
