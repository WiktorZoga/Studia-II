# Zadanie 1. Dwa nietrywialne zadania dla modelu

Wybieram dwa zadania bez wiedzy faktograficznej. Odpowiedzi asystenta
z tej sesji sprawdzono ręcznie.

## 1. Rozpoznanie reguły sztucznego języka

**Prompt:**

```text
W sztucznym języku:
mip = kot, nup = pies, fep = śpi, zav = biegnie.
„mip fep” oznacza „kot śpi”.
„nup zav” oznacza „pies biegnie”.
„ka mip fep” oznacza „kot nie śpi”.
„tu mip fep” oznacza „koty śpią”.
Co oznacza „ka tu nup zav”?
```

**Odpowiedź modelu:** „Psy nie biegną”.

`nup zav` to „pies biegnie”, `tu` wprowadza liczbę mnogą, a `ka` przeczenie.
Model poprawnie łączy reguły, choć nie widział wcześniej ich połączenia.

## 2. Śledzenie stanu po kilku zmianach

**Prompt:**

```text
Czerwona kulka jest w pudełku A, niebieska w B, a C jest puste.
Zamień zawartość A i B. Przenieś kulkę z A do C.
Zamień etykiety B i C, nie ruszając samych pudełek.
W którym pudełku, według aktualnych etykiet, jest czerwona kulka?
```

**Odpowiedź modelu:** „W pudełku C”.

Rozumowanie:

1. Po zamianie zawartości: A ma niebieską kulkę, B czerwoną, C jest puste.
2. Po przeniesieniu z A do C: A jest puste, B ma czerwoną, C niebieską.
3. Po zamianie etykiet dawne B nazywa się C, więc czerwona kulka jest w C.

Model musi odróżnić zmianę zawartości od zmiany nazwy i śledzić kolejne stany.
