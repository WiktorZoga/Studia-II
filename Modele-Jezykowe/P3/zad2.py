"""Klasyfikacja recenzji: HerBERT, prawdopodobieństwa PapuGi i regresja."""
import hashlib
import json
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import ROOT, DEVICE, cached_features, load_herbert, load_papuga, load_reviews

PROMPTS = ['Pozytywna recenzja:\n', 'Negatywna recenzja:\n']


def lm_features(texts, tokenizer, model):
    key = hashlib.sha256(('\0'.join(texts) + '\0'.join(PROMPTS)).encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'lm-{key}.npy'
    if path.exists():
        return np.load(path)
    features = []
    for prompt in PROMPTS:
        values = []
        for start in range(0, len(texts), 8):
            full = [prompt + text for text in texts[start:start+8]]
            encoded = tokenizer(full, padding=True, truncation=True, max_length=256,
                                return_offsets_mapping=True, return_tensors='pt')
            offsets = encoded.pop('offset_mapping')
            encoded = encoded.to(DEVICE)
            with torch.inference_mode():
                logits = model(**encoded).logits[:, :-1].log_softmax(-1)
                selected = logits.gather(-1, encoded['input_ids'][:, 1:, None]).squeeze(-1)
            mask = (offsets[:, 1:, 1] > len(prompt)).to(DEVICE) & encoded['attention_mask'][:, 1:].bool()
            if not mask.any(dim=1).all():
                raise ValueError('Recenzja bez tokenów po prefiksie')
            values.extend(((selected * mask).sum(1) / mask.sum(1)).cpu().tolist())
        features.append(values)
    result = np.array(features).T
    path.parent.mkdir(exist_ok=True)
    np.save(path, result)
    return result


def fit_select(X, labels, train, val):
    best = None
    for c in (.01, .1, 1., 10.):
        classifier = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=2000, random_state=42))
        classifier.fit(X[train], labels[train])
        score = accuracy_score(labels[val], classifier.predict(X[val]))
        if best is None or score > best[0]:
            best = (score, c, classifier)
    return best


def evaluate(X, labels, train, val, test):
    score, c, _ = fit_select(X, labels, train, val)
    classifier = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=2000, random_state=42))
    joined = np.concatenate([train, val])
    classifier.fit(X[joined], labels[joined])
    predictions = classifier.predict(X[test])
    return {'C': c, 'validation_accuracy': score,
            'accuracy': accuracy_score(labels[test], predictions),
            'f1': f1_score(labels[test], predictions),
            'confusion_matrix': confusion_matrix(labels[test], predictions, labels=[0, 1]).tolist()}


def main():
    texts, labels, train, val, test = load_reviews()
    tokenizer, model = load_herbert()
    bert = cached_features(texts, tokenizer, model, 'reviews')
    del model, tokenizer
    tokenizer, model = load_papuga()
    lm = lm_features(texts, tokenizer, model)
    features = {'herbert': bert, 'lm': lm, 'combined': np.concatenate([bert, lm], axis=1)}
    results = {name: evaluate(X, labels, train, val, test) for name, X in features.items()}
    print(json.dumps({'device': DEVICE, 'split_sizes': [len(train), len(val), len(test)],
                      'results': results}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
