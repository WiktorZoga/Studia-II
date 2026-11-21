# 7. Bezstratna kompresja polskiego tekstu z Papugą

**Idea:** Papuga przewiduje `P(x_i | x_{<i})`; kodowanie arytmetyczne zużywa średnio ok. `-log₂ P(x_i|x_{<i})` bitów na token. Odbiorca ma identyczny model, więc rozkładów nie przesyłamy.

**Uzgodnienia:** identyczny tokenizer i model, stabilny sposób wyznaczania rozkładów (np. całkowite częstości `f_j=1+⌊2²⁰p_j⌋` w kolejności ID tokenów), ten sam początkowy kontekst i reguła obcinania okna. W nagłówku zapisujemy liczbę tokenów `N` (np. kodem Eliasa gamma dla `N+1`). Nie normalizujemy wejścia w sposób stratny.

**Kodowanie:** start `[L,H)=[0,1)`. Dla tokenu `j` i sum częstości `F=Σ f_j` niech `a=Σ_{i<j}f_i`, `b=a+f_j`, `R=H-L`. Równocześnie liczymy

\[
L'=L+R\frac aF,\qquad H'=L+R\frac bF.
\]

Powtarzamy dla `N` tokenów. Na końcu emitujemy najkrótszy przedział binarny `I=[m/2^k,(m+1)/2^k)` zawarty w `[L,H)` (czyli `k` bitów `m`).

**Dekodowanie:** bierzemy środek `I`, odtwarzamy te same podprzedziały i wybieramy token, którego przedział zawiera ten punkt; aktualizujemy kontekst. Po `N` krokach odzyskujemy dokładnie tekst.

**Przykład:** `P(kot)=1/2`, `P(pies)=1/4`, `P(ptak)=1/4` na obu pozycjach. „kot pies” daje `[1/4,3/8)`, czyli kod `010` (plus nagłówek `N=2`).

**Warunek:** bitowa zgodność obliczeń po obu stronach; w praktyce kodowanie całkowitoliczbowe / range coder. Tekst nietypowy może się nie skompresować.
