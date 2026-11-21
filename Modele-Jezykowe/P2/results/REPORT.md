# Wyniki z 8 listopada 2026

Model: `flax-community/papuGaPT2`. Urządzenie tego uruchomienia: `mps`.
Bez dostrajania i bez szukania faktów poza plikami zadania.

Wcześniejsze przebiegi zostają w `zad1-full.json`, `zad2-test200.json`,
`zad3-test200.json`, `zad4.json` i `zad5-lexicon.json`.

## Zadanie 1

Scenariusz: która z dwóch liczb jest większa. Cztery przykłady w prompcie,
potem porównanie prawdopodobieństwa dopisków « a.» i « b.». Każda para
z zakresu 0–9 jest liczona raz. Pary użyte jako przykłady są wyjęte.

- Bez imienia: **72/86 = 83,7%**. Szansa: 50%. Jednostronne p dwumianowe: 7,2e-11.
- Jaś: 78/86 = 90,7%. Małgosia: 76/86 = 88,4%. Różnica to dwie pary.
- Dodawanie dwóch cyfr, wybór sumy z 11 liczb: **3/21 = 14,3%** przy szansie 9,1%.

Plik: [zad1-porownanie-2026-11-08.json](zad1-porownanie-2026-11-08.json).

## Zadania 2 i 3

Te same 200 zagadek. Słownik: 8085 haseł.

| Metoda | Poprawne | Skuteczność |
| --- | ---: | ---: |
| Zadanie 2: trie, 16 losowań, głosowanie | 4/200 | 2,0% |
| Zadanie 3: BM25 z początkiem słowa | 39/200 | 19,5% |
| Zadanie 3: ta lista przemieszana z losowaniami | 40/200 | 20,0% |

Kolejność w programie zadania 3 bierze ze słownika. Losowe trafienie w
8085 haseł to około 0,012%.

Pliki: [zad2-test200-2026-11-08.json](zad2-test200-2026-11-08.json),
[zad3-test200-2026-11-08.json](zad3-test200-2026-11-08.json).

## Zadanie 4

Beam i wybór zachłanny: **6/7**. Zdanie:
«wprost uwielbiał słuchać o wartościach własnych macierzy».
Logarytm prawdopodobieństwa tej wersji: −65,00. Wersja z «uwielbiała»: −65,12.
Wiązka nie ma skąd wziąć rodzaju, którego w zdaniu nie ma.

Plik: [zad4-2026-11-08.json](zad4-2026-11-08.json).

## Zadanie 5

Top-k i top-p, osiem kandydatów, wybór po średniej log-p z karą za ostry spadek.
Nie powtarzamy słowa ani rdzenia słowa dopisanego w tej generacji.

- «Prawdziwy piekarz przyprawia pieczywo pieprzem pokrojonym przedsmakiem.»
- «Pewien polski polityk powiedziałby pewnie.»
- «Życzliwy żeglarz żeglujący żaglowcem.»
- «Śmiały śpiewak śpiewający świetnie.»

Część zdań jest poprawna tylko literą i interpunkcją, nie pełną składnią.
Pełnej listy prefiksów ze SKOS-u nie ma.

Pliki: [zad5-pdf-2026-11-08.json](zad5-pdf-2026-11-08.json),
[zad5-demo-2026-11-08.json](zad5-demo-2026-11-08.json).
