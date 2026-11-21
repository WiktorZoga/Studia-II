# Zadanie 8. Generacja z wykorzystaniem dwóch modeli

## 1. Mieszanie rozkładów kolejnego tokenu

Przy identycznym słowniku i tokenizacji oba modele oceniają ten sam prefiks.
Losuję następny token z rozkładu:

`p(t) = α p₁(t) + (1-α) p₂(t)`, gdzie `0 ≤ α ≤ 1`.

Każdy wybrany token trafia do obu modeli. Przy `α = 0,5` uśredniam wyniki:
z szans 0,6 i 0,2 otrzymuję 0,4. Wspólna tokenizacja zapewnia, że oceny
dotyczą tego samego elementu.

## 2. Jeden model generuje, drugi wybiera

Pierwszy model tworzy kilka całych zdań. Drugi ocenia każde zdanie po
**własnej tokenizacji** i wybiera najlepsze. Można porównywać średni
log-wynik na znak, aby ograniczyć preferowanie krótszych zdań.

Modele mogą mieć różne tokenizery, bo przekazują sobie zwykły tekst.
Drugi model może wybrać tylko spośród propozycji pierwszego.

## 3. Naprzemienne generowanie i poprawianie

Pierwszy model tworzy szkic, a drugi dostaje go w promptcie i poprawia
np. gramatykę lub spójność. Można wykonać jeszcze jedną rundę sprawdzenia.

Tokenizacja może być różna. Potrzebne są modele wykonujące polecenia albo
przykłady few-shot. W odróżnieniu od wariantu 2 drugi model może
**napisać nową wersję**, a nie tylko wybrać gotową.
