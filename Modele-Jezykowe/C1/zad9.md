# Zadanie 9. Kolejność wyrazów bez wszystkich permutacji

Zamiast pełnego przeglądu z [pracowni 1](../P1/README.md) stosuję **beam search**.
Przechowuję najwyżej `B` najlepszych częściowych zdań, np. `B = 8`.
„Wiązka” to niewielka grupa aktualnie najlepszych propozycji.

1. Zaczynam od pustego zdania i multizbioru dostępnych słów.
2. Każdy zachowany prefiks rozszerzam o każde różne pozostałe słowo.
3. Oceniam rozszerzone prefiksy sumą log-prawdopodobieństw ich tokenów.
4. Zostawiam `B` najlepszych rozszerzeń, razem z ich niewykorzystanymi słowami.
5. Powtarzam do wykorzystania wszystkich słów. Dodaję kropkę i ponownie
   oceniam pełne zdania.

**Przykład poglądowy:** przy `B = 2` zachowuję początki „Kot” i „Mleko”,
sprawdzam rozszerzenia, np. „Kot pije”, i znów zostawiam dwie najlepsze propozycje.

Licznik wystąpień zapewnia, że każde słowo zostanie użyte dokładnie tyle razy,
ile występowało na wejściu. Wielką literę stosuję tylko na początku, zgodnie
z poleceniem pracowni.

Dla `n` słów oceniam rzędu `B n²` rozszerzeń zamiast `n!` permutacji
(bez kosztu samej oceny). Dla dłuższych tekstów mogę zmniejszyć `B`.

Metoda nie gwarantuje najlepszego wyniku: może wcześniej odrzucić właściwą
permutację. Większa wiązka ogranicza to ryzyko.
