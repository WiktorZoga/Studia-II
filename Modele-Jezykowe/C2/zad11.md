# 11. OneRuler — benchmark długiego kontekstu w 26 językach

**Pytanie:** czy model potrafi rzeczywiście wykorzystać cały długi kontekst, również poza angielskim?

**Metoda:** 26 języków, 6 modeli w głównym porównaniu, konteksty **8K, 32K, 64K i 128K tokenów**, **7 zadań syntetycznych**:

- **5× NIAH** (*needle in a haystack*): odszukać dane, wiele kluczy/wartości/pytań albo poprawnie stwierdzić brak informacji;
- **2× CWE**: wskazać najczęstsze słowa w długim materiale (agregacja, nie pojedyncze wyszukanie).

**Wyniki warte zapamiętania:**

- Przy 64K–128K w zadaniach NIAH **polski 88%**, angielski **83,9%** (6. miejsce) — **średnia po testowanych modelach**, nie przewaga polskiego we wszystkim.
- Model często błędnie odpowiada „brak”, mimo że informacja jest obecna; w CWE-hard żaden testowany model nie przekroczył 1% trafności.
- Przy dłuższych kontekstach rośnie luka między językami o dużych i małych zasobach; w eksperymentach cross-lingual zmiana języka instrukcji potrafi przesunąć wynik do ok. 20%.

**Ważne metodologicznie:** długość kontrolowano w tokenach *każdego modelu*, więc modele widziały różną ilość tekstu. Test na tych samych tekstach dał podobny ranking (`τ` Kendalla = 0,82). To benchmark syntetyczny — nie dowodzi, że każdy LLM lepiej rozumie polski niż angielski.

Źródło: [Kim i in., *One ruler to measure them all*](https://arxiv.org/html/2503.01996).
