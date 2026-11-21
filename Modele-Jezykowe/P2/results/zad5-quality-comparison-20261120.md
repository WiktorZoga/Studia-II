# Zadanie 5 — porównanie jakości

Polka 1.1B; pięć prefiksów demonstracyjnych, seed 17, po dwóch kandydatów dla top-k i top-p.
Wszystkie oceny w tabelach ponownie wyliczono dla pełnego zdania w tym samym kontekście modelu.
Śr. = średnia logarytmów prawdopodobieństwa; stara = poprzednia funkcja rankingu na tych samych tokenach;
nowa = bieżąca funkcja. Pierwotna stara implementacja oceniała tylko końcówkę, więc jej faktyczny wybór zaznaczono osobno.

✓ oznacza wybór odpowiedniej wersji i metody. Pełne wyniki eksperymentów:
[wersja poprzednia](zad5-quality-baseline-20261120.json) oraz [wersja nowa](zad5-quality-improved-20261120.json).

## Śmiały śpiewak

### top-k

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia | Śmiały śpiewak śpiewałby śpiewać śpiewająco ściągającymi. | -3.28 | -8.34 | -15.49 |
| Poprzednia ✓ | Śmiały śpiewak śpiewa śpiewakowi śpiewań śpiewankach. | -2.73 | -8.27 | -21.87 |
| Nowa | Śmiały śpiewak śpiewał. | -3.38 | -8.27 | -7.90 |
| Nowa ✓ | Śmiały śpiewak śpiewa. | -3.23 | -8.12 | -7.75 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

### top-p

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia | Śmiały śpiewak śpiewałby śpiewać śpiewająco ściągającymi. | -3.28 | -8.34 | -15.49 |
| Poprzednia ✓ | Śmiały śpiewak śpiewa śpiewakowi śpiewań śpiewankami. | -2.70 | -8.24 | -21.84 |
| Nowa | Śmiały śpiewak śpiewał. | -3.38 | -8.27 | -7.90 |
| Nowa ✓ | Śmiały śpiewak śpiewa. | -3.23 | -8.12 | -7.75 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

## Życzliwy żeglarz

### top-k

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Życzliwy żeglarz żegnał żeglarzy żegnających żeglarza. | -2.10 | -6.61 | -10.93 |
| Poprzednia | Życzliwy żeglarz żeglarzem żegluje żeglującym żeglującymi. | -2.29 | -7.12 | -11.35 |
| Nowa ✓ | Życzliwy żeglarz żegna. | -3.40 | -8.50 | -6.23 |
| Nowa | Życzliwy żeglarz żeglarzem żegluje. | -2.58 | -7.31 | -6.91 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

### top-p

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Życzliwy żeglarz żegnał żeglarzy żegnających żeglarza. | -2.10 | -6.61 | -10.93 |
| Poprzednia | Życzliwy żeglarz żeglarzem żegluje żeglującym żeglującymi. | -2.29 | -7.12 | -11.35 |
| Nowa ✓ | Życzliwy żeglarz żegna. | -3.40 | -8.50 | -6.23 |
| Nowa | Życzliwy żeglarz żeglarzem żegluje. | -2.58 | -7.31 | -6.91 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

## Mała mama

### top-k

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia | Mała mama macierzysta miesiączka mniej męcząca? | -3.42 | -9.00 | -7.35 |
| Poprzednia ✓ | Mała mama małą mamą może mieć! | -3.81 | -7.97 | -6.56 |
| Nowa | Mała mama ma miesiączka. | -3.27 | -6.72 | -5.10 |
| Nowa ✓ | Mała mama ma mały mózg. | -2.93 | -6.39 | -4.77 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

### top-p

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Mała mama macierzysta miesiączka menstruacyjny miesiączki. | -2.82 | -7.35 | -7.11 |
| Poprzednia | Mała mama mały miesiąc miodowy magazyny. | -3.27 | -9.33 | -7.78 |
| Nowa | Mała mama ma miesiączkę. | -3.00 | -6.45 | -4.83 |
| Nowa ✓ | Mała mama ma mały mózg. | -2.93 | -6.39 | -4.77 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

## Wesoły wędrowiec

### top-k

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Wesoły wędrowiec wierny wszystkim wioskom wędrowcom. | -2.83 | -7.39 | -7.03 |
| Poprzednia | Wesoły wędrowiec wyruszałby wkrótce wraz większą. | -3.63 | -10.08 | -7.83 |
| Nowa ✓ | Wesoły wędrowiec w wersji wielokrotnego wydania. | -2.55 | -6.66 | -5.18 |
| Nowa | Wesoły wędrowiec w wersji wodoodpornej. | -2.53 | -7.52 | -5.70 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 1.

### top-p

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Wesoły wędrowiec wierny wszystkim wioskom wędrowcom. | -2.83 | -7.39 | -7.03 |
| Poprzednia | Wesoły wędrowiec wyruszałby wkrótce wraz większą. | -3.63 | -10.08 | -7.83 |
| Nowa ✓ | Wesoły wędrowiec w wersji wielokrotnego wydania. | -2.55 | -6.66 | -5.18 |
| Nowa | Wesoły wędrowiec w wersji wodnej. | -2.71 | -7.71 | -5.88 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 1; old_score: 1.

## Pewien polski polityk

### top-k

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Pewien polski polityk potwierdziłby pewne plotki podnoszonej. | -3.76 | -10.14 | -7.69 |
| Poprzednia | Pewien polski polityk przemawiającą publicznie podczas poniedziałkowej? | -3.32 | -10.26 | -8.52 |
| Nowa ✓ | Pewien polski polityk potwierdził plotki. | -3.01 | -7.99 | -6.06 |
| Nowa | Pewien polski polityk przemawiając. | -3.55 | -9.04 | -7.57 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 1; old_score: 1.

### top-p

| Wersja | Kandydat | Śr. | Stara | Nowa |
|---|---|---:|---:|---:|
| Poprzednia ✓ | Pewien polski polityk potwierdziłby pewne plotki podnoszonej. | -3.76 | -10.14 | -7.69 |
| Poprzednia | Pewien polski polityk przemawiającą publicznie podczas poniedziałkowej? | -3.32 | -10.26 | -8.52 |
| Nowa | Pewien polski polityk potwierdził plotki. | -3.01 | -7.99 | -6.06 |
| Nowa ✓ | Pewien polski polityk przemawia przeciw pandemii. | -2.90 | -7.08 | -5.55 |

Alternatywny wybór wśród nowych kandydatów (numer w kolejności wierszy nowej wersji): mean_logp: 2; old_score: 2.

