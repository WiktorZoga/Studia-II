# 5. Zasada Kerckhoffsa

**Zasada:** przeciwnik może znać cały algorytm; sekret ma stanowić wyłącznie klucz. Tutaj umownie za klucz uznajemy **model**.

- Samo **odwrócone kodowanie arytmetyczne** (bez maskowania bitów) **nie zapewnia niewidoczności**: jeśli bity wiadomości nie wyglądają losowo, wybory słów mogą mieć statystycznie nienaturalny rozkład.
- **Poprawka:** uzgodnić tajny materiał kluczowy, dla każdego listu nowy `nonce` i wygenerować strumień bitów `PRF(K, nonce)`; zakodować `wiadomość XOR strumień`.
- Gdy **model ma być jedynym kluczem**, `K` można próbować wyprowadzić z jego tajnej, stabilnej reprezentacji (`KDF(model)`), ale bezpieczeństwo wymaga nieprzewidywalności tej reprezentacji i nie wynika automatycznie z rozmiaru wag.
- Reguła kodowania, funkcje hash/PRF i `nonce` mogą być jawne. **Publiczny model nie jest tajnym kluczem** — wtedy potrzebny jest osobny sekret.

**Wniosek:** formalnie zgodność z Kerckhoffsem jest możliwa, jeśli algorytm jest publiczny, a model faktycznie tajny; praktycznie dedykowany, łatwo wymienialny klucz kryptograficzny jest sensowniejszy.
