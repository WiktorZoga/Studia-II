# 3. Co daje model wytrenowany od tyłu?

Odwrócono **kolejność tokenów**, nie kolejność liter. Model uczy się rozkładu `P(x_i | x_{i+1},…,x_n)`, czyli przewidywania wcześniejszego tokenu z prawego kontekstu.

**Zastosowania:**

1. **Generowanie wstecz:** zadana końcówka → dopisanie sensownego początku (np. zdanie o zadanej końcówce, wers kończący się rymem).
2. **Wypełnianie luk:** model lewo→prawo ocenia zgodność z początkiem, model prawo→lewo z końcem; łączymy oceny kandydatów.
3. **Reranking:** porównanie pełnych propozycji (np. parafraz/tłumaczeń) według prawdopodobieństwa w obu kierunkach.

**Ważne:** podczas użycia trzeba odwracać identyfikatory tokenów zgodnie z treningiem; ponowna tokenizacja odwróconych słów może dać inny ciąg.

**Argument dla zarządu:** model jest komplementarnym modelem kierunkowym; opłacalność pokazuje dopiero poprawa jakości w konkretnym zadaniu, nie sam fakt treningu.
