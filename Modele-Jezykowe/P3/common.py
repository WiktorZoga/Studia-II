"""Wspólne wczytywanie recenzji i modeli."""
from pathlib import Path
import hashlib
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parent
HERBERT = str(ROOT / '.models/herbert')
PAPUGA = 'flax-community/papuGaPT2'
DEVICE = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
torch.set_num_threads(4)


def load_reviews(path=ROOT / 'reviews_for_task3.txt'):
    rows = [line.strip().split(maxsplit=1) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    if any(len(row) != 2 or row[0] not in ('GOOD', 'BAD') for row in rows):
        raise ValueError('Oczekiwano wierszy GOOD/BAD i tekstu recenzji')
    texts = [row[1] for row in rows]
    labels = np.array([int(row[0] == 'GOOD') for row in rows])
    ids = np.arange(len(rows))
    train, test = train_test_split(ids, test_size=.2, random_state=42, stratify=labels)
    train, val = train_test_split(train, test_size=.25, random_state=42, stratify=labels[train])
    return texts, labels, train, val, test


def load_herbert():
    tokenizer = AutoTokenizer.from_pretrained(HERBERT, local_files_only=True)
    model = AutoModel.from_pretrained(HERBERT, local_files_only=True).to(DEVICE).eval()
    return tokenizer, model


def load_papuga():
    tokenizer = AutoTokenizer.from_pretrained(PAPUGA, local_files_only=True)
    tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(PAPUGA, local_files_only=True).to(DEVICE).eval()
    if model.num_parameters() > 1_000_000_000:
        raise ValueError('Model przekracza limit 1 mld parametrów')
    return tokenizer, model


def herbert_features(texts, tokenizer, model, batch_size=16, layer=-1, pool='cls'):
    rows = []
    for i in range(0, len(texts), batch_size):
        inputs = tokenizer(texts[i:i+batch_size], padding=True, truncation=True,
                           max_length=256, return_tensors='pt').to(DEVICE)
        with torch.inference_mode():
            if pool == 'cls' and layer == -1:
                result = model(**inputs).last_hidden_state[:, 0, :]
            else:
                hidden = model(**inputs, output_hidden_states=True).hidden_states[layer]
                if pool == 'cls':
                    result = hidden[:, 0, :]
                else:
                    mask = inputs['attention_mask'].unsqueeze(-1)
                    result = (hidden * mask).sum(1) / mask.sum(1)
        rows.append(result.cpu().numpy())
    return np.concatenate(rows)


def cached_features(texts, tokenizer, model, name, **options):
    extra = '' if not options else repr(sorted(options.items()))
    key = hashlib.sha256(('\0'.join(texts) + extra).encode()).hexdigest()[:16]
    path = ROOT / '.cache' / f'{name}-{key}.npy'
    if path.exists():
        return np.load(path)
    path.parent.mkdir(exist_ok=True)
    features = herbert_features(texts, tokenizer, model, **options)
    np.save(path, features)
    return features
