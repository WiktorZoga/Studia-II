# Pracownia 2

| Plik | Zadanie |
|---|---|
| [zad1.py](zad1.py) | Dodawanie few-shot |
| [zad2.py](zad2.py) | Zagadki, trie tokenów |
| [zad3.py](zad3.py) | Definicje i BM25 |
| [zad4.py](zad4.py) | Beam search |
| [zad5.py](zad5.py) | Zdania na jedną literę |

Wspólny model: [common.py](common.py). Lista: [p2.pdf](p2.pdf).
[Notatki](STUDY.md) · [Dane](data/README.md) · [Wyniki](results/REPORT.md)

Uruchomienie z katalogu P2:

```bash
../.venv/bin/python zad1.py --output results/pokaz1.json
../.venv/bin/python zad2.py --limit 10 --output results/pokaz2.json
../.venv/bin/python zad3.py --limit 10 --output results/pokaz3.json
../.venv/bin/python zad4.py --output results/pokaz4.json
../.venv/bin/python zad5.py --output results/pokaz5.json
```

Domyślny model to `eryk-mazus/polka-1.1b`. Dane można pobrać przez
`../.venv/bin/python fetch_data.py --with-bases`.
Przy ponownym uruchomieniu wybierz nową ścieżkę `--output`.

Wyniki z 8 listopada 2026: porównanie liczb 72/86, zagadki 4/200,
definicje 39/200, beam 6/7 słów. Zadanie 4 używa przykładu z PDF; zadanie 5 domyślnie losuje prefiks
z `data/prefiksy.txt` (można podać inny plik przez `--prefixes`).

Testy zadania 4: `../.venv/bin/python -m unittest discover -s tests -p 'test_zad4_focused.py' -v`.

Zadanie 5 losuje prefiks i generuje słowa na tę samą literę ze słownika,
próbkując dozwolone ścieżki tokenów metodą top-k lub top-p. Spośród kilku
kontynuacji wybiera zdanie na podstawie prawdopodobieństw oryginalnego modelu,
karząc bardzo mało prawdopodobne tokeny, spadki i podobne formy słów.
