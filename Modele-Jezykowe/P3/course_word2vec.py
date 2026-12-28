"""Model i słowniki z notebooka prowadzącego."""
import gzip
from collections import defaultdict
from pathlib import Path
import re
import numpy as np

WORD = re.compile(r"[^\W\d_]+")
PROTECTED = set("nie bez brak nigdy nic nikt żaden ani tylko nawet bardzo mało więcej mniej tak ale czy lub oraz przez przed pod nad przy dla który ten być mieć móc musieć chcieć swój mój twój".split())
FILES = {
    "word2vec.model": ("1jTd-OmchBUpN6tRGbthcdvVTce5zfCMd", 40848935),
    "word2vec.model.wv.vectors.npy": ("1W-vgrZYhVkjCGA0rJkhuiTQymCGYWtGD", 958166528),
    "word2vec.model.syn1neg.npy": ("1WW077ca3hdczGbhVml6YbdDZ4Ww2m6Ca", 958166528),
}

def load_course_model(directory=".models"):
    import gdown
    from gensim.models import Word2Vec
    directory = Path(directory)
    directory.mkdir(exist_ok=True, parents=True)
    for name, (file_id, size) in FILES.items():
        path = directory / name
        if path.exists() and path.stat().st_size == size:
            continue
        tmp = directory / (name + ".part")
        gdown.download(id=file_id, output=str(tmp), quiet=False)
        if not tmp.exists() or tmp.stat().st_size != size:
            raise IOError(f"Niekompletny plik: {name}")
        tmp.replace(path)
    return Word2Vec.load(str(directory / "word2vec.model"), mmap="r").wv

def read_dictionary(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return dict(line.split() for line in f if line.strip())

def source_words(texts):
    return {m.group().casefold() for t in texts for m in WORD.finditer(t)
            if len(m.group()) >= 3 and (not m.group().isupper() or t.isupper())}

def dictionary_index(texts, wv, root="."):
    root = Path(root)
    bases = read_dictionary(root / "superbazy.txt.gz")
    tags = read_dictionary(root / "supertags.txt.gz")
    sources = {w: (bases[w], tags[w]) for w in source_words(texts)
               if w in bases and w in tags and bases[w] in wv
               and not set(bases[w].split("_")) & PROTECTED and w not in PROTECTED}
    wanted = {tag for _, tag in sources.values()}
    forms = defaultdict(dict)
    for form, lemma in bases.items():
        tag = tags.get(form)
        if tag in wanted and lemma in wv and not set(lemma.split("_")) & PROTECTED and form.isalpha():
            forms[tag].setdefault(lemma, form)
    return sources, forms

def candidate_pools(texts, wv, root=".", topn=12, min_similarity=.50, polarity_tolerance=.18):
    sources, forms = dictionary_index(texts, wv, root)
    axis = wv.get_vector("dobry", norm=True) - wv.get_vector("zły", norm=True)
    by_tag = defaultdict(list)
    for word, (lemma, tag) in sorted(sources.items()):
        by_tag[tag].append((word, lemma))
    replacements = {}
    for tag, queries in by_tag.items():
        lemmas = list(forms[tag])
        if len(lemmas) < 2:
            continue
        M = np.asarray([wv.get_vector(w, norm=True) for w in lemmas], dtype=np.float32)
        sentiment = M @ axis
        for start in range(0, len(queries), 32):
            batch = queries[start:start+32]
            Q = np.asarray([wv.get_vector(l, norm=True) for _, l in batch], dtype=np.float32)
            sim = Q @ M.T
            for i, (word, lemma) in enumerate(batch):
                delta = np.abs(sentiment - Q[i] @ axis)
                ids = np.flatnonzero((sim[i] >= min_similarity) & (delta <= polarity_tolerance))
                ids = ids[np.argsort(-sim[i, ids])]
                rows = []
                for j in ids:
                    other, form = lemmas[j], forms[tag][lemmas[j]]
                    if other != lemma and form != word:
                        rows.append(dict(source=word, lemma=lemma, target=other, replacement=form,
                                         tag=tag, similarity=float(sim[i,j]), polarity_delta=float(delta[j])))
                    if len(rows) == topn:
                        break
                replacements[word] = rows
    pools = []
    for text in texts:
        options = {}
        for m in WORD.finditer(text):
            word = m.group()
            if (word.isupper() and not text.isupper()) or (word.istitle() and m.start() and text[:m.start()].rstrip()[-1:] not in ".!?"):
                continue
            for row in replacements.get(word.casefold(), []):
                new = row["replacement"]
                if word.isupper():
                    new = new.upper()
                elif word[0].isupper():
                    new = new.capitalize()
                variant = text[:m.start()] + new + text[m.end():]
                if variant != text:
                    options[variant] = dict(row, text=variant, rank=row["similarity"]-.5*row["polarity_delta"])
        pools.append(sorted(options.values(), key=lambda r: -r["rank"])[:24])
    return pools

def select_variants(pools, margins, original_margins, rng, k=1, max_drop=.75):
    chosen, missing = [], []
    for i, pool in enumerate(pools):
        if len(pool) != len(margins[i]):
            raise ValueError("Niezgodność kandydatów i marginesów")
        allowed = [j for j, v in enumerate(margins[i]) if v >= 0 and v >= original_margins[i]-max_drop]
        if len(allowed) < k:
            missing.append(i)
            continue
        for _ in range(k):
            j = rng.choices(allowed, weights=[max(.01, pool[j]["rank"]) for j in allowed])[0]
            chosen.append(dict(pool[j], owner=i, margin=float(margins[i][j])))
            allowed.remove(j)
    return chosen, missing
