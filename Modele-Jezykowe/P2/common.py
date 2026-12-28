"""Model i dane."""
from collections import defaultdict
import json
import math
from pathlib import Path
import random
import re

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_NAME = "eryk-mazus/polka-1.1b"
DATA = Path(__file__).parent / "data" / "official"
COURSE_DEFINITIONS = DATA / "plwiktionary_for_riddles.txt"


class Model:
    def __init__(self, name=MODEL_NAME):
        self.name = name
        torch.set_num_threads(4)
        self.device = "cuda" if torch.cuda.is_available() else (
            "mps" if torch.backends.mps.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(self.name)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(self.name)
        self.model.to(self.device).eval()
        self.context_length = self.model.config.max_position_embeddings

    def info(self):
        return {"name": self.name, "device": self.device}

    def _token_scores(self, sequences, starts, batch_size=8):
        # Logity t przewidują token t+1.
        results = []
        for offset in range(0, len(sequences), batch_size):
            batch = sequences[offset:offset + batch_size]
            width = max(map(len, batch))
            if width > self.context_length:
                raise ValueError("Tekst przekracza kontekst modelu")
            ids = torch.full((len(batch), width), self.tokenizer.eos_token_id,
                             dtype=torch.long, device=self.device)
            mask = torch.zeros_like(ids)
            for row, tokens in enumerate(batch):
                ids[row, :len(tokens)] = torch.tensor(tokens, device=self.device)
                mask[row, :len(tokens)] = 1
            with torch.inference_mode():
                logits = self.model(input_ids=ids, attention_mask=mask, use_cache=False).logits
                log_probs = logits[:, :-1].log_softmax(dim=-1)
                selected = log_probs.gather(2, ids[:, 1:, None]).squeeze(2)
            for row, tokens in enumerate(batch):
                start = starts[offset + row]
                results.append(selected[row, start-1:len(tokens)-1].tolist())
        return results

    def score_continuations(self, prompt, continuations, batch_size=8):
        prefix = self.tokenizer.encode(prompt, add_special_tokens=True)
        if not prefix:
            prefix = [self.tokenizer.eos_token_id]
        sequences = [prefix + self.tokenizer.encode(text, add_special_tokens=False)
                     for text in continuations]
        return [sum(scores) for scores in self._token_scores(
            sequences, [len(prefix)] * len(sequences), batch_size)]

    def score_texts(self, texts, batch_size=8, *, normalize=False):
        bos = self.tokenizer.bos_token_id
        if bos is None:
            bos = self.tokenizer.eos_token_id
        sequences = [[bos] + self.tokenizer.encode(
            text, add_special_tokens=False) for text in texts]
        return [sum(scores) / max(1, len(scores)) if normalize else sum(scores)
                for scores in self._token_scores(sequences, [1]*len(texts), batch_size)]

    def token_log_probs(self, prompt, continuation):
        prefix = self.tokenizer.encode(prompt, add_special_tokens=True) or [self.tokenizer.eos_token_id]
        suffix = self.tokenizer.encode(continuation, add_special_tokens=False)
        return self._token_scores([prefix + suffix], [len(prefix)])[0]


def read_definitions(path=DATA / "plwiktionary_definitions_clean.txt"):
    definitions = defaultdict(list)
    seen = defaultdict(set)
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        word, text = line.split("###" if "###" in line else ";;", 1)
        word = word.strip().casefold()
        if len(word.split()) != 1:
            continue
        text = re.sub(r"\{\s*\{.*?\}\s*\}", " ", text)
        text = re.sub(r"\[\[([^]|]+)\|([^]]+)\]\]", r"\2", text)
        text = " ".join(text.replace("[[", "").replace("]]", "").split())
        if text and text not in seen[word]:
            definitions[word].append(text)
            seen[word].add(text)
    return dict(sorted(definitions.items()))


def load_riddles(limit=200):
    groups = defaultdict(list)
    path = DATA / "zagadki_do_testow_clean.txt"
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            answer, query = line.split(";;", 1)
            query = query.strip()
            groups[query.casefold()].append({"id": number, "query": query,
                                             "answer": answer.strip().casefold()})
    keys = sorted(groups)
    random.Random(42).shuffle(keys)
    test_keys = keys[max(1, len(keys)//5):]
    rows = [row for key in test_keys for row in groups[key]]
    return rows[:limit] if limit else rows


def accuracy(rows):
    correct = sum(row["ranking"][:1] == [row["answer"]] for row in rows)
    reciprocal_ranks = [1/(row["ranking"].index(row["answer"])+1)
                        if row["answer"] in row["ranking"][:20] else 0 for row in rows]
    mrr = sum(reciprocal_ranks) / len(rows)
    return {"correct": correct, "n": len(rows), "accuracy": correct/len(rows),
            "mrr@20": mrr, "bonus": max(0, 0.5 + math.log2(20*mrr)) if mrr else 0}


def save_result(path, result):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
    print(f"Wyniki: {path}")


# Wspólne funkcje do zadań 2 i 3.

def make_trie(tokenizer, words):
    """Trie wszystkich dozwolonych słów zapisanych jako sekwencje tokenów."""
    trie, paths = {}, {}
    eos = tokenizer.eos_token_id
    for word in words:
        path = tuple(tokenizer.encode(" " + word, add_special_tokens=False) + [eos])
        if path in paths and paths[path] != word:
            raise ValueError(f"Te same tokeny dla {word} i {paths[path]}")
        paths[path] = word
        node = trie
        for token in path:
            node = node.setdefault(token, {})
    return trie, paths


def generate_words(lm, definition, trie, paths, beams=8):
    """Beam search, w którym wolno wygenerować tylko słowa z trie."""
    prompt = f"Definicja: {definition}\nHasło:"
    inputs = lm.tokenizer(prompt, return_tensors="pt").to(lm.device)
    start = inputs.input_ids.shape[1]
    eos = lm.tokenizer.eos_token_id
    max_tokens = max(map(len, paths))
    if start + max_tokens > lm.context_length:
        raise ValueError("Przekroczono długość kontekstu modelu")

    def allowed_tokens(_batch_id, ids):
        tail = ids[start:].tolist()
        node = trie
        for token in tail:
            if token == eos:
                return [eos]
            node = node[token]
        return list(node)

    with torch.inference_mode():
        outputs = lm.model.generate(
            **inputs, num_beams=beams, num_return_sequences=beams,
            max_new_tokens=max_tokens, prefix_allowed_tokens_fn=allowed_tokens,
            eos_token_id=eos, pad_token_id=eos, early_stopping=True,
        )

    words = []
    for output in outputs:
        tail = output[start:].tolist()
        path = tuple(tail[:tail.index(eos) + 1])
        word = paths[path]
        if word not in words:
            words.append(word)
    return words


def rerank_by_definition(lm, definition, candidates):
    """Sortuj kandydatów według P(definicja | '<słowo> to')."""
    suffix = lm.tokenizer.encode(" " + definition, add_special_tokens=False)
    prefixes = [lm.tokenizer.encode(f"{word} to", add_special_tokens=True)
                for word in candidates]
    sequences = [prefix + suffix for prefix in prefixes]
    scores = [sum(parts) for parts in lm._token_scores(
        sequences, [len(prefix) for prefix in prefixes])]
    return [word for score, word in sorted(zip(scores, candidates), reverse=True)]
