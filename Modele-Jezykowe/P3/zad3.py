"""Augmentacja mechaniczna i generatywna oraz klasyfikacja HerBERT + regresja."""
import argparse
import hashlib
from collections import defaultdict
from pathlib import Path
import json
import random
import re
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import ROOT, DEVICE, cached_features, load_herbert, load_papuga, load_reviews


def mechanical(text, rng):
    chars = list(text)
    letters = [i for i, char in enumerate(chars) if char.isalpha()]
    if not letters:
        return text
    for i in rng.sample(letters, min(len(letters), max(1, len(letters)//20))):
        char = chars[i]
        replacement = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ')
        if rng.random() < .5 and char.translate(replacement) != char:
            chars[i] = char.translate(replacement)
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


def generate_variants(texts, labels, k, tokenizer, model, seed=42):
    """Dopisz kontynuację do całej recenzji, zachowując jej oryginalną treść."""
    key = hashlib.sha256(('v3\0' + '\0'.join(texts) + str(list(labels)) + str(k) + str(seed)).encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'generated-{key}.json'
    if path.exists():
        return json.loads(path.read_text(encoding='utf-8'))
    torch.manual_seed(seed)
    tokenizer.padding_side = 'left'
    tokenizer.truncation_side = 'left'
    prompts, prefixes = [], []
    for text, label in zip(texts, labels):
        prefix = text
        for _ in range(k):
            prefixes.append(prefix)
            prompts.append(('Pozytywna' if label else 'Negatywna') + ' recenzja: ' + prefix)
    variants = []
    for i in range(0, len(prompts), 8):
        inputs = tokenizer(prompts[i:i+8], padding=True, truncation=True,
                           max_length=128, return_tensors='pt').to(DEVICE)
        with torch.inference_mode():
            generated = model.generate(**inputs, do_sample=True, top_p=.9, top_k=40,
                                       max_new_tokens=16, pad_token_id=tokenizer.eos_token_id)
        continuations = tokenizer.batch_decode(generated[:, inputs['input_ids'].shape[1]:],
                                                skip_special_tokens=True)
        for prefix, continuation in zip(prefixes[i:i+8], continuations):
            continuation = continuation.split('\n')[0]
            variants.append(prefix + continuation)
    for i, text in enumerate(texts):
        seen = {text}
        for j in range(i * k, (i + 1) * k):
            for _ in range(50):
                if variants[j] not in seen:
                    seen.add(variants[j])
                    break
                inputs = tokenizer(prompts[j], truncation=True, max_length=128,
                                   return_tensors='pt').to(DEVICE)
                with torch.inference_mode():
                    generated = model.generate(**inputs, do_sample=True, top_p=.9, top_k=40,
                                               max_new_tokens=16, pad_token_id=tokenizer.eos_token_id)
                continuation = tokenizer.decode(generated[0, inputs['input_ids'].shape[1]:],
                                                skip_special_tokens=True).split('\n')[0]
                variants[j] = prefixes[j] + continuation
            else:
                raise ValueError(f'Nie udało się wygenerować {k} różnych wariantów: {text!r}')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(variants, ensure_ascii=False), encoding='utf-8')
    return variants


# Word2Vec zbliża także antonimy. Chronimy negację i częste wyrazy oceniające.
SENTIMENT = set('dobry zły ładny piękny brzydki miły niemiły polecać odradzać świetny fatalny super okropny pyszny czysty brudny tani drogi drogo zadowolony kiepski doskonały nie brak nigdy początek koniec lepszy gorszy porażka czas minuta sekunda godzina ręka luksus rytm'.split())


def compatible_tags(a, b):
    """Forma docelowa obejmuje wszystkie możliwe wartości cech źródła."""
    left, right = a.split(':'), b.split(':')
    return (len(left) == len(right) and left[0] == right[0]
            and all(set(x.split('.')) <= set(y.split('.')) for x, y in zip(left[1:], right[1:])))


def word2vec_variants(texts, labels, vectors, k, rng, threshold=.75, topn=40, details=False):
    """Losuj bliskie lemata; odmieniaj je z Morfeuszem, bez zastępowania braków."""
    import morfeusz2
    morph = morfeusz2.Morfeusz()
    synsets = defaultdict(set)
    with (ROOT / '.models' / 'wn-data-pol.tab').open(encoding='utf-8') as stream:
        for line in stream:
            fields = line.rstrip('\n').split('\t')
            if len(fields) >= 3 and fields[1] == 'pol:lemma' and fields[2].isalpha():
                synsets[fields[2].casefold()].add(fields[0])
    analyses = {}
    for text in texts:
        for match in re.finditer(r"[^\W\d_]+", text):
            word = match.group().casefold()
            if word in analyses:
                continue
            entries = [item[2] for item in morph.analyse(word) if item[0] == 0 and item[1] == 1]
            if any(e[2].split(':')[0] not in ('subst', 'adj') for e in entries):
                analyses[word] = None
                continue
            lemmas = {e[1].split(':')[0] for e in entries}
            parts = {e[2].split(':')[0] for e in entries}
            if len(word) < 4 or len(lemmas) != 1 or len(parts) != 1 or any(
                    any(name != 'nazwa_pospolita' for name in e[3]) for e in entries):
                analyses[word] = None
            else:
                analyses[word] = (next(iter(lemmas)), [e[2] for e in entries])
    counts = defaultdict(lambda: [0, 0])
    for text, label in zip(texts, labels):
        present = {analyses[w.casefold()][0] for w in re.findall(r"[^\W\d_]+", text)
                   if analyses.get(w.casefold()) is not None}
        for lemma in present:
            counts[lemma][int(label)] += 1
    def risky(lemma):
        neg, pos = counts[lemma]
        return lemma in SENTIMENT or (neg + pos >= 2 and not .4 <= (pos+1)/(neg+1) <= 2.5)
    choices, neighbours = {}, {}
    for word, analysis in analyses.items():
        if analysis is None:
            continue
        lemma, tags = analysis
        if risky(lemma) or lemma not in vectors:
            continue
        if lemma not in neighbours:
            neighbours[lemma] = vectors.most_similar(lemma, topn=topn)
        candidates = {}
        for neighbour, similarity in neighbours[lemma]:
            if similarity < threshold or risky(neighbour) or not neighbour.isalpha():
                continue
            # Różnice typu chilli/chili nie są zamianą znaczeniową.
            if re.sub(r'(.)\1+', r'\1', lemma) == re.sub(r'(.)\1+', r'\1', neighbour):
                continue
            expected_pos = ('-n',) if tags[0].startswith('subst:') else ('-a', '-s')
            if not any(synset.endswith(expected_pos) for synset in synsets[lemma] & synsets[neighbour]):
                continue
            # Neznane wartości polaryzacji przymiotników są zbyt ryzykowne.
            if tags[0].startswith('adj:') and sum(counts[neighbour]) < 2:
                continue
            forms = defaultdict(list)
            for form, _, tag, names, _ in morph.generate(neighbour):
                if (form.isalpha() and form.casefold() != word and
                        not any(name != 'nazwa_pospolita' for name in names)):
                    forms[form.casefold()].append(tag)
            for form, form_tags in forms.items():
                if all(any(compatible_tags(t, target) for target in form_tags) for t in tags):
                    candidates[form] = (neighbour, float(similarity))
        if candidates:
            choices[word] = sorted((form, lemma, target, score)
                                   for form, (target, score) in candidates.items())
    variants, eligible, records = [], [], []
    for i, text in enumerate(texts):
        options = {}
        for match in re.finditer(r"[^\W\d_]+", text):
            original = match.group()
            # Wewnętrzne wielkie litery często oznaczają nazwę własną.
            if original.isupper() or (original.istitle() and match.start() and
                                      text[:match.start()].rstrip()[-1:] not in '.!?'):
                continue
            for replacement, source_lemma, target_lemma, similarity in choices.get(original.casefold(), []):
                if original.istitle():
                    replacement = replacement.capitalize()
                variant = text[:match.start()] + replacement + text[match.end():]
                if variant != text:
                    options[variant] = {'source': original, 'replacement': replacement,
                                        'lemma': source_lemma, 'neighbour': target_lemma,
                                        'similarity': similarity}
        if len(options) >= k:
            eligible.append(i)
            for variant in rng.sample(sorted(options), k):
                variants.append(variant)
                records.append(options[variant])
    return (variants, eligible, records) if details else (variants, eligible)


def fit_augmented(base, aug, labels, train, val, owners):
    best = None
    X = np.concatenate([base[train], aug])
    y = np.concatenate([labels[train], labels[owners]])
    for c in (.01, .1, 1., 10.):
        model = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=2000, random_state=42))
        model.fit(X, y)
        score = accuracy_score(labels[val], model.predict(base[val]))
        if best is None or score > best[0]:
            best = score, c
    return best


def final_score(base, aug, labels, train, val, test, owners, c):
    X = np.concatenate([base[train], base[val], aug])
    y = np.concatenate([labels[train], labels[val], labels[owners]])
    model = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=2000, random_state=42))
    model.fit(X, y)
    pred = model.predict(base[test])
    return {'accuracy': accuracy_score(labels[test], pred), 'f1': f1_score(labels[test], pred),
            'confusion_matrix': confusion_matrix(labels[test], pred, labels=[0, 1]).tolist()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--method', choices=['mechanical', 'generative', 'word2vec'], required=True)
    parser.add_argument('--vectors', type=Path, help='Plik Word2Vec w formacie tekstowym (.txt lub .txt.gz)')
    parser.add_argument('--audit', action='store_true', help='Pokaż przykłady Word2Vec bez trenowania klasyfikatora')
    args = parser.parse_args()
    if args.method == 'word2vec' and (not args.vectors or not args.vectors.exists()):
        parser.error('Word2Vec wymaga --vectors ze ścieżką do pobranych wektorów')
    texts, labels, train, val, test = load_reviews()
    tokenizer, model = load_herbert()
    base = cached_features(texts, tokenizer, model, 'reviews')
    training_texts = [texts[i] for i in train]
    if args.method == 'mechanical':
        rng = random.Random(42)
        variants = mechanical_variants(training_texts, 2, rng)
    elif args.method == 'word2vec':
        try:
            from gensim.models import KeyedVectors
        except ImportError as error:
            raise RuntimeError('Word2Vec wymaga pakietu gensim') from error
        vectors = KeyedVectors.load_word2vec_format(str(args.vectors), binary=False, limit=50000)
        if args.audit:
            examples, seen, first_eligible = [], set(), []
            for seed in (42, 43):
                variants, eligible, records = word2vec_variants(training_texts, labels[train], vectors, 1,
                                                                 random.Random(seed), threshold=.65, details=True)
                if seed == 42:
                    first_eligible = eligible
                for variant, i, record in zip(variants, eligible, records):
                    if variant not in seen and len(examples) < 15:
                        seen.add(variant)
                        examples.append({'original': training_texts[i], 'variant': variant, **record})
            neighbours = {lemma: [(word, float(score)) for word, score in vectors.most_similar(lemma, topn=8)]
                          for lemma in list(dict.fromkeys(row['lemma'] for row in examples))[:3]}
            print(json.dumps({'threshold': .65, 'seed_42_coverage': len(first_eligible),
                              'total_training_reviews': len(train), 'examples': examples,
                              'unaugmented': [{'index': int(train[i]), 'text': training_texts[i]}
                                              for i in range(len(train)) if i not in set(first_eligible)],
                              'neighbours': neighbours}, ensure_ascii=False, indent=2))
            return
        from zad2 import fit_select
        baseline, c, _ = fit_select(base, labels, train, val)
        comparisons = []
        for threshold in (.75, .65):
            variants, eligible = word2vec_variants(training_texts, labels[train], vectors, 1,
                                                   random.Random(42), threshold=threshold)
            if not eligible:
                continue
            aug = cached_features(variants, tokenizer, model, 'word2vec')
            owners = train[eligible]
            score, c = fit_augmented(base, aug, labels, train, val, owners)
            comparisons.append({'threshold': threshold, 'k': 1, 'validation_accuracy': score,
                                'C': c, 'eligible_reviews': len(eligible),
                                'unaugmented_indices': [int(train[i]) for i in range(len(train)) if i not in set(eligible)]})
        if not comparisons:
            raise ValueError('Brak recenzji z dopuszczalnymi zamianami')
        best = max(comparisons, key=lambda result: result['validation_accuracy'])
        print(json.dumps({'baseline_validation_accuracy': baseline, 'total_training_reviews': len(train),
                          'comparisons': comparisons, 'selected': best}, ensure_ascii=False, indent=2))
        return
    else:
        del model, tokenizer
        gen_tokenizer, gen_model = load_papuga()
        variants = generate_variants(training_texts, labels[train], 2, gen_tokenizer, gen_model)
        del gen_model, gen_tokenizer
        tokenizer, model = load_herbert()
    aug_all = cached_features(variants, tokenizer, model, args.method)
    # Variants are ordered by source, so K=1 takes the first of each pair.
    experiments = []
    for k in (1, 2):
        sources = train[eligible] if args.method == 'word2vec' else train
        chosen = np.array([i*2+j for i in range(len(sources)) for j in range(k)])
        owners = np.repeat(sources, k)
        aug = aug_all[chosen]
        score, c = fit_augmented(base, aug, labels, train, val, owners)
        experiments.append((score, k, c, aug, owners))
    score, k, c, aug, owners = max(experiments, key=lambda item: item[0])
    result = {'method': args.method, 'validation_by_k': {str(x[1]): x[0] for x in experiments},
              'selected_k': k, 'C': c, 'test': final_score(base, aug, labels, train, val, test, owners, c)}
    if args.method == 'word2vec':
        result['eligible_reviews'] = len(eligible)
        result['total_training_reviews'] = len(train)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
