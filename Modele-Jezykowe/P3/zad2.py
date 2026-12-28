"""Klasyfikacja recenzji. Omówienie jest w zad2.md."""
import hashlib
import json
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from transformers import AutoModel, AutoTokenizer
from common import ROOT, DEVICE, HERBERT, load_papuga, load_reviews

PROMPTS = ['Pozytywna recenzja:\n', 'Negatywna recenzja:\n']
REVIEW_LAYER = -3
C = 10.


def lm_features(texts, tokenizer, model):
    key = hashlib.sha256(('\0'.join(texts) + '\0'.join(PROMPTS)).encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'lm-{key}.npy'
    if path.exists():
        return np.load(path)
    columns = []
    for prompt in PROMPTS:
        column = []
        for start in range(0, len(texts), 8):
            batch = [prompt + text for text in texts[start:start + 8]]
            encoded = tokenizer(batch, padding=True, truncation=True, max_length=256,
                                return_offsets_mapping=True, return_tensors='pt')
            offsets = encoded.pop('offset_mapping')
            encoded = encoded.to(DEVICE)
            with torch.inference_mode():
                next_token = model(**encoded).logits[:, :-1]
                log_probs = next_token.log_softmax(-1)
                chosen = log_probs.gather(-1, encoded['input_ids'][:, 1:, None]).squeeze(-1)
            review = offsets[:, 1:, 1] > len(prompt)
            review = review.to(DEVICE) & encoded['attention_mask'][:, 1:].bool()
            if not review.any(dim=1).all():
                raise ValueError('Recenzja bez tokenów po prefiksie')
            column.extend(((chosen * review).sum(1) / review.sum(1)).cpu().tolist())
        columns.append(column)
    result = np.array(columns).T
    path.parent.mkdir(exist_ok=True)
    np.save(path, result)
    return result


def load_encoder():
    tokenizer = AutoTokenizer.from_pretrained(HERBERT, local_files_only=True)
    model = AutoModel.from_pretrained(
        HERBERT, local_files_only=True, attn_implementation='eager').to(DEVICE).eval()
    return tokenizer, model


def herbert_vectors(texts, tokenizer, model):
    """Średnia, maksimum i średnia ważona uwagą tokenu CLS."""
    key = hashlib.sha256(('\0'.join(texts) + f'mean-max-attn{REVIEW_LAYER}').encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'reviews-{key}.npy'
    if path.exists():
        return np.load(path)
    rows = []
    for start in range(0, len(texts), 8):
        inputs = tokenizer(texts[start:start + 8], padding=True, truncation=True,
                           max_length=256, return_tensors='pt').to(DEVICE)
        with torch.inference_mode():
            out = model(**inputs, output_hidden_states=True, output_attentions=True)
        hidden = out.hidden_states[REVIEW_LAYER]
        mask = inputs['attention_mask']
        mean = (hidden * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
        strongest = hidden.masked_fill(~mask.bool().unsqueeze(-1), float('-inf')).max(1).values
        # Ostatnia warstwa mówi, na które słowa patrzy CLS. Te wagi nakładamy
        # na wektory z REVIEW_LAYER.
        weights = out.attentions[-1].mean(1)[:, 0] * mask
        weights = weights / weights.sum(1, keepdim=True).clamp_min(1e-6)
        weighted = (hidden * weights.unsqueeze(-1)).sum(1)
        rows.append(torch.cat((mean, strongest, weighted), dim=1).cpu().numpy())
    result = np.concatenate(rows)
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
    correct = int((predictions == labels[test]).sum())
    return {'C': c, 'validation_accuracy': score, 'accuracy': correct / len(test),
            'correct': correct, 'n': int(len(test)),
            'f1': f1_score(labels[test], predictions),
            'confusion_matrix': confusion_matrix(labels[test], predictions, labels=[0, 1]).tolist()}


def fit_combined(X_train, y_train):
    scaler = StandardScaler().fit(X_train)
    classifier = LogisticRegression(C=C, max_iter=2000, random_state=42)
    classifier.fit(scaler.transform(X_train), y_train)
    return scaler, classifier


def predict_combined(scaler, classifier, rows):
    return classifier.predict(scaler.transform(rows))


def pack(predicted, actual):
    correct = int((predicted == actual).sum())
    n = int(len(actual))
    return {'C': C, 'correct': correct, 'n': n,
            'accuracy': correct / n,
            'f1': f1_score(actual, predicted),
            'confusion_matrix': confusion_matrix(actual, predicted, labels=[0, 1]).tolist(),
            'bonus': 20 * correct / n - 17}


def report(parts, selected):
    def cell(correct):
        return f'{int(correct)}/80'

    matrix = selected['confusion_matrix']
    val = int(round(selected['validation_accuracy'] * selected['n']))
    lines = [
        'Zadanie 2. Klasyfikacja recenzji',
        'Podział: 240 train / 80 walidacja / 80 test',
        '',
        f"{'':16} {'walidacja':>10} {'test':>10}",
        f"{'Papuga':16} {cell(round(parts['lm']['validation_accuracy'] * 80)):>10} {cell(parts['lm']['correct']):>10}",
        f"{'HerBERT':16} {cell(round(parts['herbert']['validation_accuracy'] * 80)):>10} {cell(parts['herbert']['correct']):>10}",
        f"{'HerBERT+Papuga':16} {cell(val):>10} {cell(selected['correct']):>10}",
        '',
        'Macierz testu. Wiersze: prawdziwe BAD, GOOD. Kolumny: decyzja BAD, GOOD.',
        f'{matrix[0][0]:2d} {matrix[0][1]:2d}',
        f'{matrix[1][0]:2d} {matrix[1][1]:2d}',
        '',
        f"Premia: 20 * ({selected['correct']}/80 - 0.85) = {selected['bonus']}",
    ]
    text = '\n'.join(lines) + '\n'
    print(text, end='')
    (ROOT / 'results' / 'zad2.txt').write_text(text, encoding='utf-8')


def main():
    texts, labels, train, val, test = load_reviews()
    tokenizer, model = load_encoder()
    bert = herbert_vectors(texts, tokenizer, model)
    del model, tokenizer
    tokenizer, model = load_papuga()
    lm = lm_features(texts, tokenizer, model)
    del model, tokenizer

    combined = np.concatenate([bert, lm], axis=1)
    parts = {name: evaluate(X, labels, train, val, test)
             for name, X in {'herbert': bert, 'lm': lm}.items()}
    scaler, classifier = fit_combined(combined[train], labels[train])
    validation = pack(predict_combined(scaler, classifier, combined[val]), labels[val])
    joined = np.concatenate([train, val])
    scaler, classifier = fit_combined(combined[joined], labels[joined])
    selected = pack(predict_combined(scaler, classifier, combined[test]), labels[test])
    selected['validation_accuracy'] = validation['accuracy']
    payload = {'device': DEVICE,
               'split_sizes': [int(len(train)), int(len(val)), int(len(test))],
               'herbert': 'mean, max and CLS-attention pool of hidden_states[-3]',
               'parts': parts, 'selected': selected}
    (ROOT / 'results' / 'zad2-final.json').write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    report(parts, selected)


if __name__ == '__main__':
    main()
