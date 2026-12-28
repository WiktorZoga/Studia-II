# P3 — notebooki do prezentacji

- [Zadanie 1](P3_01_ABX.ipynb): embeddingi i ABX.
- [Zadanie 2](P3_02_klasyfikacja.ipynb): HerBERT, Papuga, regresja.
- [Zadanie 3](P3_03_augmentacja.ipynb): literówki, Papuga, Word2Vec.

Uruchamiam z katalogu P3. Modele trzymam w `.models/` (nie w Git).
Zachowane wyniki i kod z main pozostają bez zmian.

```bash
python -m venv .venv-p3
source .venv-p3/bin/activate
pip install numpy torch transformers scikit-learn gensim gdown jupyterlab
python -c 'from huggingface_hub import snapshot_download; snapshot_download("allegro/herbert-base-cased", local_dir=".models/herbert"); snapshot_download("flax-community/papuGaPT2")'
python -m jupyter lab
```

Notebook P3.1 korzysta z zapisanych embeddingów; generowanie od nowa jest w `zad1.py`.
P3.3 pobiera kursowy Word2Vec (około 1,96 GB) z notebooka prowadzącego.
Nie trzeba trenować modeli językowych.

## Wyniki
- ABX: 0,814872 / 0,817748 / 0,854522. Dla połączenia 60/40 odtworzenie oficjalnych losowań: 0,857190.
- P3.2: 74/80 = 0,925 (zapisany wynik).
- P3.3: wcześniejszy baseline 0,7875; mechaniczna 0,8125; generatywna 0,7625; Word2Vec 0,7875 przy 59/240.
- Nowe eksperymenty P3.2 i P3.3 wymagają uruchomienia z wagami modeli. Nie ma jeszcze zmierzonego pokrycia nowej augmentacji. Same słowniki gramatyczne mają potencjalne słowo do zamiany dla każdej recenzji.

Parametry dobieram na val. Test był wcześniej wielokrotnie oglądany, więc wynik nie jest niezależnym oszacowaniem generalizacji. Nie deklaruję ukończenia P3.3c bez rzeczywistego pokrycia.
