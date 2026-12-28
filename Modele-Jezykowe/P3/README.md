# Pracownia 3

[Treść zadań](p3.pdf) oraz zbiór [400 recenzji](reviews_for_task3.txt).
Eksperymenty używają podziału 240/80/80, z osobnym zbiorem walidacyjnym.

HerBERT jest w `.models/herbert`, a PapuGaPT2 w lokalnym cache Hugging Face.
P3.3c używa pakietów Morfeusz i gensim z `.deps`, [wektorów IPI PAN](https://dsmodels.nlp.ipipan.waw.pl/w2v.html)
i [mapowania synsetów](https://github.com/omwn/omw-data/blob/main/wns/pol/wn-data-pol.tab)
w `.models/wn-data-pol.tab`. Uruchom z katalogu P3.

```bash
export HF_HUB_OFFLINE=1
export PYTHONPATH=.deps
../.venv/bin/python -m unittest discover -v
../.venv/bin/python zad2.py
../.venv/bin/python zad3.py --method mechanical
../.venv/bin/python zad3.py --method generative --seed 42
OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad3.py --method word2vec \
  --vectors .models/wiki-lemmas-restricted-100-cbow-ns.txt.gz
```

Na zajęcia: [zad1.md](zad1.md), [zad2.md](zad2.md), [zad3.md](zad3.md).
Krótki wynik do pokazania jest w `results/zad1.txt`, `results/zad2.txt`
i `results/zad3.txt`.

P3.1 czyta `abx_words.txt`. Evaluator czyta wyłącznie
`word_embedings_file.txt`, więc złożenie kopiujemy pod tę nazwę.

```bash
../.venv/bin/python zad1.py --words abx_words.txt --method static \
  --output word_embedings_static.txt
../.venv/bin/python zad1.py --words abx_words.txt --method contextual \
  --output word_embedings_contextual.txt
../.venv/bin/python zad1.py --words abx_words.txt --method combined \
  --output word_embedings_combined.txt
cp word_embedings_combined.txt word_embedings_file.txt
../.venv/bin/python word_emb_evaluation.py
```
