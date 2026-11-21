# 6. Watermark Kirchenbauera

**Cel:** statystyczny ślad pochodzenia modelowego, prawie niewidoczny dla czytelnika.

**Generacja (dla każdego tokenu `x_t`):**

1. Stabilny hash poprzedniego tokenu `x_{t-1}` (ew. z tajnym kluczem) ustawia seed PRNG.
2. PRNG deterministycznie dzieli słownik na `G_t` (zielone, udział `γ`) i czerwone tokeny.
3. Do logitów `v∈G_t` dodajemy `δ>0`: `ℓ'_t(v)=ℓ_t(v)+δ·1[v∈G_t]`. Dopiero potem softmax i losowanie.

**Detekcja:** rekonstruujemy `G_t` z tekstu, liczymy `g` trafień na `T` ocenianych pozycjach i statystykę

\[
z=\frac{g-\gamma T}{\sqrt{T\gamma(1-\gamma)}}.
\]

Bez watermarku spodziewamy się `g≈γT`; z watermarkiem `g>γT`. Jeśli przewaga częstości jest stała, `z` rośnie jak `√T` → długi tekst wzmacnia sygnał.

**Dlaczego bez wag?** Detektor zna tylko tokenizer, hash/PRNG (i ewentualny klucz), nie potrzebuje rozkładu `P_θ`. Powtarzające się pary tokenów warto liczyć tylko raz; krótki tekst, niski entropijnie fragment lub parafraza utrudniają wykrycie.

Źródło: [Kirchenbauer i in., *A Watermark for Large Language Models*](https://arxiv.org/html/2301.10226).
