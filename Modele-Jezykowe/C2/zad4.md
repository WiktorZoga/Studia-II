# 4. Steganografia: ukrycie bitów w wygenerowanym liście

**Idea:** odwrócić kodowanie arytmetyczne. Zamiast zamieniać tekst na bity, **bity sterują losowaniem tekstu**, zachowując rozkład modelu.

1. Uzgadniamy model, prompt, alfabet/tokenizację i identyczny podział przedziałów. Treść tajnej wiadomości najpierw maskujemy do bitów wyglądających losowo (zob. zad. 5).
2. Niech wiadomość ma `b` bitów. Wybieramy liczbę `U=0.(bity wiadomości)(losowe dopełnienie)₂` w `[0,1)`.
3. Rozdzielamy `[0,1)` na podprzedziały proporcjonalne do `P(następny symbol | prefiks)`; wybieramy symbol, w którego podprzedziale leży `U`. Powtarzamy dla kolejnych symboli.
4. Kończymy kodowanie, gdy cały bieżący przedział leży wewnątrz jednej komórki długości `2^{-b}`; jej indeks jednoznacznie wyznacza `b` bitów.
5. Odbiorca z wydrukowanego tekstu odtwarza dokładnie te same podziały i odzyskuje zakodowany prefiks bitowy.

**Przykład:** `P(kot)=1/2`, `P(pies)=1/4`, `P(ptak)=1/4` daje przedziały `[0,1/2)`, `[1/2,3/4)`, `[3/4,1)`. Wybór „pies” oznacza binarny prefiks `10`.

**Warunki poprawności:** identyczne rozkłady po obu stronach; **jednoznacznie odtwarzalne symbole z drukowanego tekstu** (sama retokenizacja BPE nie musi odtworzyć generowanych tokenów); ustalona długość komunikatu. Niewidoczność jest idealizacją: zależy od losowości bitów i naturalności rozkładu generowanych listów.
