"""P3.2: dev-only CV selection, then separate frozen test evaluation."""
import argparse
import json
import os
from pathlib import Path
os.environ.setdefault('HF_HUB_OFFLINE', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
import torch
import common
import zad2

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'
DEV = RESULTS / 'zad2-lexical-dev-20261124.json'
TEST = RESULTS / 'zad2-lexical-test-20261124.json'

def vectorizers(kind):
    result = []
    if kind in ('word', 'both'):
        result.append(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True))
    if kind in ('char', 'both'):
        result.append(TfidfVectorizer(analyzer='char', ngram_range=(2, 5), min_df=2, sublinear_tf=True))
    return result

def matrices(texts, dense, fit_idx, eval_idx, kind, weight):
    scaler = StandardScaler().fit(dense[fit_idx])
    a = scaler.transform(dense[fit_idx]); b = scaler.transform(dense[eval_idx])
    a[:, -2:] *= 2; b[:, -2:] *= 2
    aa, bb = [csr_matrix(a)], [csr_matrix(b)]
    for vectorizer in vectorizers(kind):
        aa.append(vectorizer.fit_transform([texts[i] for i in fit_idx]) * weight)
        bb.append(vectorizer.transform([texts[i] for i in eval_idx]) * weight)
    return hstack(aa, format='csr'), hstack(bb, format='csr')

def classifier(c):
    return LogisticRegression(C=c, max_iter=3000, random_state=42)

def select(texts, labels, dense):
    folds = list(StratifiedKFold(5, shuffle=True, random_state=42).split(dense, labels))
    results = []
    for kind in ('word', 'char', 'both'):
        for weight in (2.0, 5.0, 10.0):
            fold_data = [(matrices(texts, dense, tr, va, kind, weight), tr, va) for tr, va in folds]
            for c in (.001, .01, .1):
                scores = []
                for (a, b), tr, va in fold_data:
                    scores.append(float(accuracy_score(labels[va], classifier(c).fit(a, labels[tr]).predict(b))))
                row = {'kind': kind, 'weight': weight, 'C': c, 'folds': scores, 'accuracy': float(np.mean(scores))}
                results.append(row); print(row, flush=True)
    # Stable order breaks ties in favor of fewer feature groups and lower weight/C.
    best = max(results, key=lambda row: row['accuracy'])
    DEV.write_text(json.dumps({'protocol': 'five-fold stratified CV on original train+validation, seed 42', 'selected': best, 'results': results}, indent=2) + '\n', encoding='utf-8')

def test_features(texts):
    tok, model = common.load_herbert(); rows = []
    for i in range(0, len(texts), 16):
        inputs = tok(texts[i:i+16], padding=True, truncation=True, max_length=256, return_tensors='pt').to(common.DEVICE)
        with torch.inference_mode(): hidden = model(**inputs, output_hidden_states=True).hidden_states[-4]
        mask = inputs['attention_mask'].unsqueeze(-1)
        rows.append(((hidden * mask).sum(1) / mask.sum(1)).cpu().numpy())
    bert = np.concatenate(rows); del tok, model
    tok, model = common.load_papuga()
    return np.c_[bert, zad2.lm_features(texts, tok, model)]

def main():
    parser = argparse.ArgumentParser(); parser.add_argument('stage', choices=('select', 'test')); args = parser.parse_args()
    texts, labels, train, val, test = common.load_reviews(); dev = np.r_[train, val]
    devtexts = [texts[i] for i in dev]; y = labels[dev]
    dense = np.c_[np.load(ROOT / '.cache/p32-dev-pooling.npz')['early'], np.load(ROOT / '.cache/p32-dev-lm.npz')['original']]
    if args.stage == 'select':
        if DEV.exists(): raise FileExistsError(DEV)
        select(devtexts, y, dense); return
    if TEST.exists(): raise FileExistsError(TEST)
    config = json.loads(DEV.read_text(encoding='utf-8'))['selected']
    testtexts = [texts[i] for i in test]
    alltexts = devtexts + testtexts
    allfeatures = np.vstack([dense, test_features(testtexts)])
    a, b = matrices(alltexts, allfeatures, np.arange(len(dev)), np.arange(len(dev), len(alltexts)), config['kind'], config['weight'])
    pred = classifier(config['C']).fit(a, y).predict(b); actual = labels[test]
    accuracy = float(accuracy_score(actual, pred))
    result = {'configuration': config, 'accuracy': accuracy, 'correct': int((pred == actual).sum()), 'count': len(actual), 'f1': float(f1_score(actual, pred)), 'confusion_matrix': confusion_matrix(actual, pred, labels=[0, 1]).tolist(), 'bonus_formula': 20 * (accuracy - .85)}
    TEST.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8'); print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
