# 1. Perplexity jako detektor tekstów AI

**Definicja:** dla tekstu `x₁,…,xₙ` i modelu oceniającego `q`:

\[
\mathrm{PPL}_q(x)=\exp\!\left(-\frac1n\sum_{i=1}^n\log q(x_i\mid x_{<i})\right).
\]

- Niska PPL = tekst przewidywalny **dla modelu `q`**.
- Generator z greedy decoding / niską temperaturą preferuje prawdopodobne tokeny, więc jego tekst **często** ma niską PPL, zwłaszcza dla podobnego modelu oceniającego.
- **Dlaczego detektor zawodzi:** proste teksty ludzi też mają niską PPL; twórca AI może użyć mniej schematycznych sformułowań; wynik zależy od modelu oceniającego, języka i tematu. Rozkłady wyników nakładają się.
- **Kontrola przez użytkownika:** temperatura / `top-p` (jeśli dostępne), prompt wymuszający prosty lub nietypowy styl, parafraza. Kierunek zmian jest statystyczny, nie gwarantowany.

**Puenta:** próg PPL daje co najwyżej klasyfikator z błędami (false positives / false negatives), nie dowód autorstwa.
