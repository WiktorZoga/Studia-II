"""Osadzenia słów do testu ABX. Omówienie jest w zad1.md."""
import argparse
from pathlib import Path
import numpy as np
import torch
from common import DEVICE, load_herbert, load_papuga

# hidden_states[0] to tablica tokenów, [12] to ostatnia warstwa.
CONTEXT_LAYER = 4


def normalized(vector):
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def remove_shared_directions(vectors, count):
    matrix = np.vstack(vectors)
    centered = matrix - matrix.mean(axis=0)
    directions = np.linalg.svd(centered, full_matrices=False).Vh[:count]
    for direction in directions:
        centered = centered - np.outer(centered @ direction, direction)
    return list(centered)


def static_vectors(words):
    tokenizer, model = load_papuga()
    table = model.get_input_embeddings().weight.detach().cpu().numpy()
    rows = []
    for word in words:
        ids = tokenizer.encode(' ' + word, add_special_tokens=False)
        if not ids or tokenizer.unk_token_id in ids:
            raise ValueError(f'Brak tokenizacji: {word}')
        rows.append(table[ids].mean(0))
    del model
    return remove_shared_directions(rows, 1)


def contextual_vectors(words):
    tokenizer, model = load_herbert()
    encoded = tokenizer(words, padding=True, truncation=True,
                        return_special_tokens_mask=True, return_tensors='pt')
    special = encoded.pop('special_tokens_mask').to(DEVICE)
    encoded = encoded.to(DEVICE)
    with torch.inference_mode():
        hidden = model(**encoded, output_hidden_states=True).hidden_states[CONTEXT_LAYER]
    token = encoded['attention_mask'].bool() & ~special.bool()
    if not token.any(dim=1).all():
        raise ValueError('Słowo bez tokenów')
    weights = token.unsqueeze(-1)
    rows = ((hidden * weights).sum(1) / weights.sum(1)).cpu().numpy()
    del model
    return remove_shared_directions(rows, 2)


def embeddings(words, method):
    if method == 'static':
        return static_vectors(words)
    if method == 'contextual':
        return contextual_vectors(words)
    left = [normalized(row) for row in static_vectors(words)]
    right = [normalized(row) for row in contextual_vectors(words)]
    return [np.concatenate((a, b)) for a, b in zip(left, right)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--words', type=Path, required=True, help='Jedno słowo na wiersz')
    parser.add_argument('--method', choices=['static', 'contextual', 'combined'], default='combined')
    parser.add_argument('--output', type=Path, default=Path('word_embedings_file.txt'))
    args = parser.parse_args()
    words = args.words.read_text(encoding='utf-8').splitlines()
    if not words or any(not word or len(word.split()) != 1 or word != word.strip() for word in words):
        raise ValueError('Plik musi zawierać po jednym niepustym słowie na wiersz')
    if len(set(words)) != len(words):
        raise ValueError('Powtórzone słowa')
    vectors = embeddings(words, args.method)
    if len(vectors) != len(words) or any(not np.isfinite(v).all() or not np.linalg.norm(v) for v in vectors):
        raise ValueError('Brakujący lub niepoprawny wektor')
    with args.output.open('x', encoding='utf-8') as out:
        for word, vector in zip(words, vectors):
            out.write(word + ' ' + ' '.join(f'{value:.8g}' for value in vector) + '\n')
    print(f'{len(words)} słów; D={len(vectors[0])}; {args.output}')


if __name__ == '__main__':
    main()
