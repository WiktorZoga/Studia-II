# Zadanie 1. Osadzenie jednego słowa

Plik do otwarcia: `zad1.py`. Wynik: [results/zad1.txt](results/zad1.txt).

Test ABX losuje dwa słowa z jednej grupy i jedno z innej. Punkt jest wtedy,
gdy te dwa z grupy są bliżej siebie. Bliżej: większy iloczyn skalarny po
skróceniu wektorów do długości 1. Losowań jest 500 000. W pliku jest
wszystkie 288 słów z grup, więc brakujące słowo nie zabiera pół punktu.

W kodzie są trzy funkcje.

1. `static_vectors`. Papuga ma tablicę: token i jego wektor, bez czytania
   zdania. Słowo bywa kilkoma tokenami, więc bierzemy średnią. Przed słowem
   jest spacja, bo Papuga inaczej tnie słowo na początku fragmentu.
   Potem `remove_shared_directions(..., 1)`.
2. `contextual_vectors`. HerBERT czyta samo słowo. Z `hidden_states[4]`
   bierzemy średnią tokenów tego słowa, bez `[CLS]` i `[SEP]`.
   Pozycja 0 to tablica tokenów, pozycja 12 to ostatnia warstwa.
   Potem odejmujemy dwa wspólne kierunki.
3. `embeddings` dla `combined`. Każdą połówkę skracamy do długości 1
   i sklejamy. Iloczyn skalarny sklejenia jest średnią obu podobieństw.

Wspólny kierunek: wektory słów są wydłużone w jedną stronę, więc „pies”
i „krzesło” leżą blisko siebie, choć znaczą co innego. Odejmujemy tę oś.
Do tego wystarczą same wektory, bez nazw grup. Trzecia oś już rozdziela
prawdziwe grupy i wynik spada.

Premia jest za złożenie: `(0,854522 − 0,6) × 6 ≈ 1,53`.
