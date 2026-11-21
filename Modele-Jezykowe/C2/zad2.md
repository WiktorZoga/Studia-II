# 2. N-gramy z ograniczeniami

**Problem:** odrzucanie całego tekstu po niespełnieniu warunku ma oczekiwaną liczbę prób `1/q`, gdzie `q=P(sukces)`. Przy wielu ograniczeniach `q` bywa znikome.

**Dokładne losowanie warunkowe (programowanie dynamiczne):**

- Stan `h`: ostatni 1 token/słowo (bigram) albo 2 (trigram). `A_i`: słowa dopuszczalne na pozycji `i`.
- `F(i,h)` = prawdopodobieństwo, że od pozycji `i` spełnimy *wszystkie pozostałe ograniczenia*.

\[
F(M,h)=1,\qquad
F(i,h)=\sum_{w\in A_i}P(w\mid h)F(i+1,\operatorname{next}(h,w)).
\]

Na pozycji `i` losujemy `w` z rozkładu:

\[
P(w\mid h,\text{warunki})=\frac{P(w\mid h)F(i+1,\operatorname{next}(h,w))}{F(i,h)}
\quad (w\in A_i).
\]

**Warianty:**

- **a)** `A_k={w*}`; pozostałe = słownik.
- **b)** parzyste `i`: `A_i={w_i*}`; nieparzyste: słownik. Losowanie uwzględnia przyszłe wymuszone słowa.
- **c)** `A_0={start}`, `A_{M-1}={koniec}`; próbujemy kilka małych długości `M`, dla których `F(0,h_start)>0`.
- **d)** `M=n`, `A_i={w: w` kończy się sufiksem `s_i}`; zbiory indeksujemy wcześniej.

**Klucz do obrony:** iloczyn `P(w|h)·F(dalszy sukces)` odrzuca ślepe uliczki *przed* wyborem. Obliczenia pamiętamy (memoizacja), najlepiej po rzeczywistych, rzadkich przejściach N-gramów. Gdy `F(0,h_start)=0`, rozwiązanie jest niemożliwe.
