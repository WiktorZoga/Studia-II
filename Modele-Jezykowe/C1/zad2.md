# Zadanie 2. Benchmark PLCC

PLCC sprawdza znajomość polskiego języka i kultury. Stan: **2.11.2026**.
Wynik ogólny to średnia sześciu kategorii po 100 pytań, łącznie 600.

## a-b. Wyniki

| Porównanie | Model | Wynik |
| --- | --- | ---: |
| Najlepszy ogółem | Gemini-4-Argon | 97,33% |
| Najlepszy z otwartymi wagami | Muse-Spark-Open | 91,67% |
| Najlepszy poniżej 5B | Bielik-4.5B-v3.0-Instruct, 4,8B parametrów według tabeli | 42,33% |

Różnica między pierwszymi dwoma wynosi **5,67 punktu procentowego**
(34 odpowiedzi na 600; różnicę liczę przed zaokrągleniem).
„Otwarte wagi” oznaczają możliwość pobrania parametrów modelu i uruchomienia
go samodzielnie. `B` oznacza miliard parametrów.
[Źródło: aktualne dane tabeli PLCC](https://huggingface.co/spaces/sdadas/plcc/resolve/main/data.json).

## c. Najtrudniejsza kategoria

Dla pięciu modeli o najwyższym wyniku jest to **art & entertainment**:
średnio 94,6%, mniej niż w każdej z pozostałych kategorii. Pytania dotyczą
m.in. polskiej literatury, filmu, muzyki, sztuki i sportu. Wymagają często
szczegółowej wiedzy o lokalnej kulturze, której sama znajomość gramatyki
nie zapewnia.
[Kategorie i przykłady](https://huggingface.co/spaces/sdadas/plcc).

## d. Dwa zadania bez LLM-a

- **Sortowanie alfabetyczne:** użyć sortowania z polskimi regułami porównywania
  liter, uwzględniającymi np. `l < ł` i `z < ź < ż`.
- **Podanie pięciu czteroliterowych słów:** odfiltrować słownik języka polskiego
  według liczby liter i wybrać pięć różnych haseł.

## e. Wykorzystanie prawdopodobieństw

W zadaniu z uzupełnianiem `h/ch` tworzę wszystkie warianty słowa, np.
`hodować` i `chodować`. Model ocenia je w tym samym kontekście zdaniowym.
Wybieram bardziej prawdopodobny zapis całego wyrazu wraz z zakończeniem.
Jeśli wyraz ma kilka tokenów, czyli jednostek modelu, sumuję ich
log-prawdopodobieństwa. Pytam więc, który zapis lepiej pasuje w tym miejscu.
To heurystyka bez gwarancji poprawności; słownik byłby pewniejszy.
