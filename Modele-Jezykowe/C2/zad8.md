# 8. Dlaczego spacja na końcu prefiksu psuje Papugę?

**Obserwacja:** osiem par prefiksów, `flax-community/papuGaPT2`, greedy (`do_sample=False`), po 20 nowych tokenów. Skróty rzeczywistych kontynuacji:

| Prefiks | Bez spacji na końcu | Ze spacją na końcu |
| --- | --- | --- |
| `Ala ma` | „na imię Ala…” | „żoneczkę…” |
| `Dzisiaj rano` | „, w niedzielę…” | „owy tekst…” |
| `Mój ulubiony kolor to` | „czarny…” | „écru…” |
| `Wczoraj kupiłem` | „sobie w sklepie…” | „owy zestaw…” |
| `Na stole leży` | „już kilka książek…” | „owca, a na niej…” |
| `Warszawa jest` | „jednym z największych…” | „owiana tajemnicą…” |
| `Lubię czytać` | „, ale nie mam czasu…” | „owy blog…” |
| `Kiedy pada deszcz` | „, a my nie mamy…” | ciąg znaków U+00AD |

**Powód:** Papuga korzysta z byte-level BPE. Spacja często jest w **tym samym tokenie co następne słowo** (`Ġsłowo`). Po końcowej spacji model dostaje osobny token spacji i wybiera token bez wiodącej spacji (często fragment słowa), zamiast typowego tokenu „spacja + słowo”. Rozkład następnych tokenów jest więc zupełnie inny.

**Wniosek:** prefiks bez końcowej spacji; różnica nie jest uniwersalnym zakazem spacji, tylko skutkiem tokenizacji i wyuczonego rozkładu.

[Tokenizer Papugi](https://huggingface.co/flax-community/papuGaPT2#preprocessing-and-training-details).
