# Pracownia 1

Polecenia: [p1.pdf](p1.pdf). Poniższe komendy uruchamiaj z katalogu
`Modele-Jezykowe/`, używając środowiska zarządzanego przez `uv`.
W rozwiązaniach używamy modelu `sdadas/polish-gpt2-large`.

## Zadanie 1 — chatbot

```bash
uv run python P1/zad1.py
```

Bot generuje pięć propozycji i wybiera odpowiedź o liczbie słów najbliższej 10.
W promptcie zachowuje pięć ostatnich wymian. Pusty wpis kończy rozmowę.
Skrypt korzysta z urządzenia `mps` (Apple Silicon).

## Zadanie 2 — kolejność słów

```bash
uv run python P1/zad2.py
```

Program przegląda unikalne permutacje słów i pokazuje pięć najlepiej ocenionych
przez model. Mniejsza średnia strata oznacza wyższą pozycję w rankingu.
Przykłady zdań można zmieniać na końcu skryptu.

## Zadanie 3 — wydźwięk opinii

```bash
uv run python P1/zad3.py
```

Program ocenia opinie z [reviews_for_task3.txt](reviews_for_task3.txt)
trzema konstrukcjami napisu, bez few-shot. Po opinii porównuje
prawdopodobieństwo dopisków „polecam.” i „nie polecam.”, „Polecam.” i
„Odradzam.” oraz „pozytywna opinia.” i „negatywna opinia.”. Wynikiem
programu jest głosowanie większościowe tych trzech porównań. Na końcu
wypisuje skuteczność każdej konstrukcji i głosowania.

## Zadanie 4 — pytania o fakty

```bash
uv run python P1/zad4/analyze_task4_prefixes.py
uv run python P1/zad4/zad4.py
# Albo powtarzalna próbka 100 pytań:
uv run python P1/zad4/zad4.py --sample 100 --seed 42
```

Pierwsza komenda pokazuje częste prefiksy znalezione przez trie i liczebność
wybranych grup. Nie ładuje modelu.

Druga komenda odpowiada na pytania:

- `Czy…` — porównanie prawdopodobieństw „tak” i „nie”;
- `W którym wieku…` — porównanie „Było to w I” … „w XXI”;
- `W którym roku…` — porównanie lat 1000–2026 jako dokończenia zdania;
- pytanie o stolicę — dokończenie zdania „Stolicą … jest”;
- `A czy B` — heurystyka wycina warianty z pytania, model wybiera
  najbardziej prawdopodobny;
- pozostałe grupy — trzy krótkie demonstracje few-shot z różnych miejsc pliku.

Demonstracje to pary pytanie–odpowiedź wstawiane do promptu. Pytań użytych
jako demonstracje nie liczymy w wyniku.

Model nie jest dostrajany. Odpowiedzi wzorcowe pochodzą z dostarczonego
[task4_answers.txt](zad4/task4_answers.txt).

Skrypt zadania 4 wymaga modelu pobranego wcześniej do lokalnego cache.
Jeśli go jeszcze nie masz, wcześniejsze uruchomienie zadania 2 lub 3 pobierze
ten sam model. Na końcu zadanie 4 wypisuje szacowaną skuteczność według
prostego dopasowania pełnych fragmentów odpowiedzi po normalizacji.

## Wyniki z uruchomienia 8 listopada 2026

| Pomiar | Poprawne / wszystkie | Skuteczność |
| --- | --- | --- |
| Zadanie 3: „W skrócie: polecam / nie polecam” | 352/400 | 88,00% |
| Zadanie 3: „Polecam / Odradzam” | 350/400 | 87,50% |
| Zadanie 3: „To jest pozytywna / negatywna opinia” | 337/400 | 84,25% |
| Zadanie 3: głosowanie większościowe | 362/400 | 90,50% |
| Zadanie 4: cały zbiór, bez pytań-demonstracji | 428/2482 | 17,2% |

W zadaniu 4, na tym samym uruchomieniu: wiek 27/54 (50%), rok 18/49
(37%), warianty wycięte z pytania 111/219 (51%), zdanie o stolicy
13/15 (87%), tak/nie 86/156 (55%). Log:
[zad4/ewaluacja-2026-11-08.out](zad4/ewaluacja-2026-11-08.out).
