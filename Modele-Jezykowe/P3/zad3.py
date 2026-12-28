"""Trzy sposoby dorobienia recenzji. Omówienie jest w zad3.md."""
import argparse
import hashlib
from collections import defaultdict
from pathlib import Path
import json
import random
import re
import numpy as np
import torch
from functools import lru_cache
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import ROOT, DEVICE, cached_features, load_herbert, load_papuga, load_reviews

POLISH = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ')
WORD = re.compile(r'[^\W\d_]+')
# Słowa, z których łatwo zrobić przeciwną ocenę. Zostają w tekście.
SENTIMENT = set('dobry zły ładny piękny brzydki miły niemiły polecać odradzać świetny '
                'fatalny super okropny pyszny czysty brudny tani drogi drogo zadowolony '
                'kiepski doskonały lepszy gorszy porażka nie brak nigdy nic nikt żaden '
                'początek koniec czas minuta sekunda godzina ręka luksus rytm'.split())


def mechanical(text, rng):
    chars = list(text)
    letters = [i for i, char in enumerate(chars) if char.isalpha()]
    if not letters:
        return text
    for i in rng.sample(letters, min(len(letters), max(1, len(letters) // 20))):
        char = chars[i]
        if rng.random() < .5 and char.translate(POLISH) != char:
            chars[i] = char.translate(POLISH)
        else:
            chars[i] = char.swapcase()
    return ''.join(chars)


def mechanical_variants(texts, k, rng):
    variants = []
    for text in texts:
        seen = {text}
        for _ in range(k):
            for _ in range(50):
                variant = mechanical(text, rng)
                if variant not in seen:
                    seen.add(variant)
                    variants.append(variant)
                    break
            else:
                raise ValueError(f'Nie udało się wygenerować {k} różnych wariantów: {text!r}')
    return variants


def separate_continuation(original, variant):
    suffix = variant[len(original):]
    return original + ' ' + suffix if suffix and suffix[0].isalnum() else variant


def generate_variants(texts, labels, k, tokenizer, model, seed=42):
    key = hashlib.sha256(('v4\0' + '\0'.join(texts) + str(list(labels)) + str(k) + str(seed)).encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'generated-{key}.json'
    if path.exists():
        return json.loads(path.read_text(encoding='utf-8'))
    torch.manual_seed(seed)
    tokenizer.padding_side = 'left'
    tokenizer.truncation_side = 'left'
    prompts, prefixes = [], []
    for text, label in zip(texts, labels):
        mood = 'Pozytywna' if label else 'Negatywna'
        for _ in range(k):
            prefixes.append(text)
            prompts.append(f'{mood} recenzja: {text}')
    variants = []
    for start in range(0, len(prompts), 8):
        inputs = tokenizer(prompts[start:start + 8], padding=True, truncation=True,
                           max_length=128, return_tensors='pt').to(DEVICE)
        with torch.inference_mode():
            generated = model.generate(**inputs, do_sample=True, top_p=.9, top_k=40,
                                       max_new_tokens=16, pad_token_id=tokenizer.eos_token_id)
        tail = tokenizer.batch_decode(generated[:, inputs['input_ids'].shape[1]:], skip_special_tokens=True)
        variants += [prefix + piece.split('\n')[0] for prefix, piece in zip(prefixes[start:start + 8], tail)]
    for i, text in enumerate(texts):
        seen = {text}
        for j in range(i * k, (i + 1) * k):
            for _ in range(50):
                if separate_continuation(text, variants[j]).strip() not in seen:
                    seen.add(separate_continuation(text, variants[j]).strip())
                    break
                inputs = tokenizer(prompts[j], truncation=True, max_length=128, return_tensors='pt').to(DEVICE)
                with torch.inference_mode():
                    generated = model.generate(**inputs, do_sample=True, top_p=.9, top_k=40,
                                               max_new_tokens=16, pad_token_id=tokenizer.eos_token_id)
                piece = tokenizer.decode(generated[0, inputs['input_ids'].shape[1]:], skip_special_tokens=True)
                variants[j] = prefixes[j] + piece.split('\n')[0]
            else:
                raise ValueError(f'Nie udało się wygenerować {k} różnych wariantów: {text!r}')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(variants, ensure_ascii=False), encoding='utf-8')
    return variants


def compatible_tags(a, b):
    left, right = a.split(':'), b.split(':')
    return (len(left) == len(right) and left[0] == right[0]
            and all(set(x.split('.')) <= set(y.split('.')) for x, y in zip(left[1:], right[1:])))


def word2vec_variants(texts, labels, vectors, k, rng, threshold=.80, topn=40):
    """Zamień jedno słowo na bliskie, w tej samej formie."""
    import morfeusz2
    morph = morfeusz2.Morfeusz()
    inflect = lru_cache(maxsize=None)(morph.generate)
    synsets = defaultdict(set)
    with (ROOT / '.models' / 'wn-data-pol.tab').open(encoding='utf-8') as stream:
        for line in stream:
            fields = line.rstrip('\n').split('\t')
            if len(fields) >= 3 and fields[1] == 'pol:lemma' and fields[2].isalpha():
                synsets[fields[2].casefold()].add(fields[0])

    analyses = {}
    for text in texts:
        for match in WORD.finditer(text):
            word = match.group().casefold()
            if word in analyses:
                continue
            entries = [item[2] for item in morph.analyse(word) if item[0] == 0 and item[1] == 1]
            kinds = {entry[2].split(':')[0] for entry in entries}
            lemmas = {entry[1].split(':')[0] for entry in entries}
            named = any(name != 'nazwa_pospolita' for entry in entries for name in entry[3])
            if kinds <= {'subst', 'adj'} and len(word) >= 4 and len(lemmas) == 1 and len(kinds) == 1 and not named:
                analyses[word] = (next(iter(lemmas)), [entry[2] for entry in entries])
            else:
                analyses[word] = None

    counts = defaultdict(lambda: [0, 0])
    for text, label in zip(texts, labels):
        present = {analyses[word.casefold()][0] for word in WORD.findall(text)
                   if analyses.get(word.casefold())}
        for lemma in present:
            counts[lemma][int(label)] += 1

    def blocked(lemma):
        neg, pos = counts[lemma]
        uneven = neg + pos >= 2 and not .4 <= (pos + 1) / (neg + 1) <= 2.5
        return lemma in SENTIMENT or uneven

    choices, neighbours = {}, {}
    for word, analysis in analyses.items():
        if not analysis or blocked(analysis[0]) or analysis[0] not in vectors:
            continue
        lemma, tags = analysis
        neighbours.setdefault(lemma, vectors.most_similar(lemma, topn=topn))
        noun = tags[0].startswith('subst:')
        found = {}
        for neighbour, similarity in neighbours[lemma]:
            folded = re.sub(r'(.)\1+', r'\1', neighbour)
            if similarity < .65 or blocked(neighbour) or not neighbour.isalpha():
                continue
            if folded == re.sub(r'(.)\1+', r'\1', lemma):
                continue
            same_group = synsets[lemma] & synsets[neighbour]
            suffix = ('-n',) if noun else ('-a', '-s')
            synonym = any(item.endswith(suffix) for item in same_group)
            if not synonym and (not noun or similarity < threshold):
                continue
            if not noun and sum(counts[neighbour]) < 2:
                continue
            forms = defaultdict(list)
            for form, _, tag, names, _ in inflect(neighbour):
                if form.isalpha() and form.casefold() != word and all(name == 'nazwa_pospolita' for name in names):
                    forms[form.casefold()].append(tag)
            for form, form_tags in forms.items():
                if all(any(compatible_tags(tag, target) for target in form_tags) for tag in tags):
                    found[form] = (neighbour, float(similarity), synonym)
        if found:
            choices[word] = sorted((form, lemma, other, score, synonym)
                                   for form, (other, score, synonym) in found.items())

    variants, eligible = [], []
    for i, text in enumerate(texts):
        options = {}
        for match in WORD.finditer(text):
            original = match.group()
            inside_name = original.isupper() or (
                original.istitle() and match.start() and text[:match.start()].rstrip()[-1:] not in '.!?')
            if inside_name:
                continue
            for form, source, other, similarity, synonym in choices.get(original.casefold(), []):
                replacement = form.capitalize() if original.istitle() else form
                variant = text[:match.start()] + replacement + text[match.end():]
                if variant != text:
                    options[variant] = synonym
        if len(options) >= k:
            eligible.append(i)
            for _ in range(k):
                pool = sorted(options)
                drawn = rng.choices(pool, weights=[3 if options[item] else 1 for item in pool])[0]
                variants.append(drawn)
                options.pop(drawn)
    return variants, eligible


def sentiment_order(classifier, features, labels, pool_size):
    margins = classifier.decision_function(features).reshape(-1, pool_size)
    signed = margins * (2 * np.asarray(labels)[:, None] - 1)
    return np.argsort(-signed, axis=1, kind='stable'), signed


def score(base, aug, labels, train, val, test, owners):
    model = make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=2000, random_state=42))
    model.fit(np.concatenate([base[train], base[val], aug]),
              np.concatenate([labels[train], labels[val], labels[owners]]))
    pred = model.predict(base[test])
    matrix = confusion_matrix(labels[test], pred, labels=[0, 1])
    print(f'{(pred == labels[test]).sum()}/80')
    print(f'{matrix[0, 0]:2d} {matrix[0, 1]:2d}')
    print(f'{matrix[1, 0]:2d} {matrix[1, 1]:2d}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--method', choices=['mechanical', 'generative', 'word2vec'], required=True)
    parser.add_argument('--vectors', type=Path)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if args.method == 'word2vec' and (not args.vectors or not args.vectors.exists()):
        parser.error('Word2Vec wymaga --vectors')
    texts, labels, train, val, test = load_reviews()
    tokenizer, model = load_herbert()
    base = cached_features(texts, tokenizer, model, 'reviews')
    training = [texts[i] for i in train]

    # K i C=0.1 wygrały na walidacji. Porównanie jest w results/zad3.txt.
    if args.method == 'mechanical':
        variants = mechanical_variants(training, 2, random.Random(args.seed))
        aug = cached_features(variants, tokenizer, model, 'mechanical')
        print('a) literówki')
        score(base, aug, labels, train, val, test, np.repeat(train, 2))
    elif args.method == 'generative':
        from zad2 import fit_select
        del model, tokenizer
        gen_tok, gen_model = load_papuga()
        raw = generate_variants(training, labels[train], 4, gen_tok, gen_model, args.seed)
        del gen_model, gen_tok
        tokenizer, model = load_herbert()
        features = cached_features(
            [separate_continuation(training[i // 4], item) for i, item in enumerate(raw)],
            tokenizer, model, 'generative')
        _, _, classifier = fit_select(base, labels, train, val)
        order, _ = sentiment_order(classifier, features, labels[train], 4)
        keep = (np.arange(len(train))[:, None] * 4 + order[:, :2]).ravel()
        print('b) dopiski Papugi')
        score(base, features[keep], labels, train, val, test, np.repeat(train, 2))
    else:
        from gensim.models import KeyedVectors
        vectors = KeyedVectors.load_word2vec_format(str(args.vectors), binary=False, limit=50000)
        variants, eligible = word2vec_variants(training, labels[train], vectors, 1, random.Random(args.seed))
        aug = cached_features(variants, tokenizer, model, 'word2vec')
        print('c) Word2Vec')
        score(base, aug, labels, train, val, test, train[np.array(eligible)])


if __name__ == '__main__':
    main()
