"""Osadzenia pojedynczych słów: tablica wejściowa, HerBERT lub oba naraz."""
import argparse
from pathlib import Path
import numpy as np
import torch
from common import DEVICE, load_herbert, load_papuga


def normalized(x):
    norm = np.linalg.norm(x)
    return x / norm if norm else x


def embeddings(words, method, layer):
    static = contextual = None
    if method in ('static', 'combined'):
        tokenizer, model = load_papuga()
        table = model.get_input_embeddings().weight.detach()
        static = []
        for word in words:
            ids = tokenizer.encode(' ' + word, add_special_tokens=False)
            if not ids or tokenizer.unk_token_id in ids:
                raise ValueError(f'Brak tokenizacji: {word}')
            static.append(table[ids].mean(0).cpu().numpy())
        del model
    if method in ('contextual', 'combined'):
        tokenizer, model = load_herbert()
        contextual = []
        for offset in range(0, len(words), 32):
            encoded = tokenizer(words[offset:offset+32], padding=True, truncation=True,
                                return_special_tokens_mask=True, return_tensors='pt')
            special = encoded.pop('special_tokens_mask').to(DEVICE)
            encoded = encoded.to(DEVICE)
            with torch.inference_mode():
                hidden = model(**encoded, output_hidden_states=True).hidden_states[layer]
            mask = encoded['attention_mask'].bool() & ~special.bool()
            if not mask.any(dim=1).all():
                raise ValueError('Słowo bez tokenów')
            contextual.extend(((hidden * mask.unsqueeze(-1)).sum(1) /
                               mask.sum(1, keepdim=True)).cpu().numpy())
    if method == 'static':
        return static
    if method == 'contextual':
        return contextual
    return [np.concatenate((normalized(a), normalized(b))) for a, b in zip(static, contextual)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--words', type=Path, required=True, help='Jedno słowo na wiersz')
    p.add_argument('--method', choices=['static', 'contextual', 'combined'], default='static')
    p.add_argument('--layer', type=int, default=-1)
    p.add_argument('--output', type=Path, default=Path('word_embedings_file.txt'))
    args = p.parse_args()
    words = args.words.read_text(encoding='utf-8').splitlines()
    if not words or any(not word or len(word.split()) != 1 or word != word.strip() for word in words):
        raise ValueError('Plik musi zawierać po jednym niepustym słowie na wiersz')
    if len(set(words)) != len(words):
        raise ValueError('Powtórzone słowa')
    vectors = embeddings(words, args.method, args.layer)
    if len(vectors) != len(words) or any(not np.isfinite(v).all() or not np.linalg.norm(v) for v in vectors):
        raise ValueError('Brakujący lub niepoprawny wektor')
    with args.output.open('x', encoding='utf-8') as out:
        for word, vector in zip(words, vectors):
            out.write(word + ' ' + ' '.join(f'{v:.8g}' for v in vector) + '\n')
    print(f'{len(words)} słów; D={len(vectors[0])}; {args.output}')


if __name__ == '__main__':
    main()
