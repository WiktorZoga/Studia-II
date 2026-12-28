# Pracownia 2

| Plik | Zadanie |
|---|---|
| [zad1.py](zad1.py) | Dodawanie few-shot |
| [zad2.py](zad2.py) | Zagadki, trie tokenów |
| [zad3.py](zad3.py) | TF-IDF definicji i ranking odpowiedzi |
| [zad4.py](zad4.py) | Beam search |
| [zad5.py](zad5.py) | Zdania na jedną literę |

Wspólny model: [common.py](common.py). Lista: [p2.pdf](p2.pdf).
[Notatki](STUDY.md) · [Dane](data/README.md) · [Wyniki](results/REPORT.md)

Uruchomienie z katalogu P2. Wybierz nowe nazwy plików wynikowych.

```bash
../.venv/bin/python fetch_data.py --with-bases
../.venv/bin/python zad1.py --output results/pokaz1.json
../.venv/bin/python zad2.py --limit 200 --output results/pokaz2.json
../.venv/bin/python zad3.py --task2-results results/pokaz2.json --output results/pokaz3.json
../.venv/bin/python zad4.py --output results/pokaz4.json
../.venv/bin/python zad5.py --limit 3 --samples 3 --output results/pokaz5.json
../.venv/bin/python -m unittest discover -s tests -v
```

Wyniki bieżących wersji są w `results/zad*-final.json`. Starsze wyniki i opis
wcześniejszych metod są w [raporcie historycznym](results/REPORT.md).
Zadanie 2 buduje trie pełnego słownika i zwraca do 20 odpowiedzi. Zadanie 3
ocenia TF-IDF dla wszystkich haseł i zmienia kolejność 20 najwyższych
po połączeniu rankingu z generacją. Premię liczymy z MRR@20.

W zadaniu 4 grupy z alternatywą wielowyrazową zapisz w cudzysłowie,
np. `"wysoki dom|pałac"`. Wiązka ocenia średnią log-p na token.
Program rozpoznaje też grupę wielowyrazową zapisaną bez cudzysłowu w przykładzie z PDF.

Zadanie 5 losuje prefiksy z kursowej listy i generuje słowa na tę samą literę ze słownika,
próbkując dozwolone ścieżki tokenów metodą top-k lub top-p. Spośród kilku
kontynuacji wybiera zdanie na podstawie prawdopodobieństw oryginalnego modelu,
karząc bardzo mało prawdopodobne tokeny, spadki i podobne formy słów.
