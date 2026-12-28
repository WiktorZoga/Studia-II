# Zadanie 2. Czy recenzja jest dobra

Plik do otwarcia: `zad2.py`. Wynik: [results/zad2.txt](results/zad2.txt).

400 recenzji, po połowie GOOD i BAD. Podział 240 / 80 / 80, w każdej części
po 40 dobrych. Ustawienia bierzemy z walidacji. Test oglądamy na końcu.

Trzy kawałki, tak jak w poleceniu.

1. **HerBERT**, `herbert_vectors`. Z trzeciej warstwy od końca bierzemy
   średnią tokenów i maksimum po tokenach. Trzeci wektor to średnia ważona:
   ostatnia warstwa mówi, na które słowa patrzy token CLS, i tymi wagami
   składamy wektory z trzeciej warstwy. Sama średnia z maksimum miała
   walidację 68/80. Z wagami CLS jest 69/80, więc zostają.
2. **Papuga**, `lm_features`. Przed recenzją dokładamy „Pozytywna recenzja”
   albo „Negatywna recenzja” i liczymy średni logarytm prawdopodobieństwa
   tokenów samej recenzji. Dwie liczby.
3. **Regresja**, `fit_combined`. Każda liczba ma średnią 0 i rozrzut 1.
   `C=10`, bo na walidacji bije 0,1 i 1. Uczymy na 240, sprawdzamy 80,
   test liczy model douczony na 240+80.

Test: 74/80. Macierz: 38 złych odrzuconych, 2 złe uznane za dobre,
4 dobre uznane za złe, 36 dobrych uznanych.

Premia: `20 × (74/80 − 0,85) = 1,5`.

Słabsze na teście były między innymi: zgadywanie zakrytego słowa „dobra/zła”
(72/80), pytanie Papugi „czy pozytywna?” (73/80), minimum po tokenach (71/80),
głosowanie kilku regresji (72/80). Zostały trzy wektory z jednej warstwy.
