"""Generowanie zdań na jedną literę za pomocą ograniczonego samplingu słów."""
import argparse
import json
import random
import re
from pathlib import Path

import torch
from common import Model
from transformers import LogitsProcessor, LogitsProcessorList

DATA = Path(__file__).resolve().parent / "data"
PREFIXES = DATA / "prefiksy.txt"
WORDS = DATA / "official" / "superbazy_clean.txt"
OUTPUT = Path(__file__).resolve().parent / "results" / "zad5-new.json"
SAMPLES = 6
NEW_WORDS = 4
WORD = r"[^\W\d_]+"
# A prefix is an unfinished sentence; commas are attached to preceding words.
PREFIX_PATTERN = re.compile(rf"{WORD}(?:,? {WORD})*,? ?", re.UNICODE)
SENTENCE_PATTERN = re.compile(rf"{WORD}(?:,? {WORD})*[.!?]", re.UNICODE)


def prefix_words(text):
    return re.findall(WORD, text.casefold())


def valid_prefix(prefix):
    words = prefix_words(prefix)
    return (bool(PREFIX_PATTERN.fullmatch(prefix)) and bool(words)
            and all(word[0] == words[0][0] for word in words))


def valid_sentence(text, prefix=""):
    if not text.startswith(prefix) or not SENTENCE_PATTERN.fullmatch(text):
        return False
    words = prefix_words(text)
    return (bool(words) and all(word[0] == words[0][0] for word in words)
            and len(words) == len(set(words)))


def select_prefixes(lines, count, seed):
    prefixes = [line for line in lines if valid_prefix(line)
                and len(prefix_words(line)) == len(set(prefix_words(line)))]
    if len(prefixes) < count:
        raise ValueError("Za mało poprawnych prefiksów")
    return random.Random(seed).sample(prefixes, count)


def make_vocabulary(tokenizer, words):
    """Keep only token paths that decode exactly to a complete dictionary word."""
    eos = tokenizer.eos_token_id
    paths = {}
    anchor = tokenizer.encode("Test", add_special_tokens=False)
    decoded_anchor = tokenizer.decode(anchor, clean_up_tokenization_spaces=False)
    for word in sorted(words):
        if not word.isalpha():
            continue
        tokens = tokenizer.encode(" " + word, add_special_tokens=False)
        if not tokens or eos in tokens:
            continue
        if tokenizer.decode(anchor + tokens, clean_up_tokenization_spaces=False) != decoded_anchor + " " + word:
            continue
        paths.setdefault(tuple(tokens + [eos]), word)
    return paths


def boundary_tokens(tokenizer):
    """Tokens that begin a following word or punctuation in decoded context."""
    anchor = tokenizer.encode("Test", add_special_tokens=False)
    base = tokenizer.decode(anchor, clean_up_tokenization_spaces=False)
    ids = []
    for token in range(len(tokenizer)):
        decoded = tokenizer.decode(anchor + [token], clean_up_tokenization_spaces=False)
        suffix = decoded[len(base):] if decoded.startswith(base) else ""
        if suffix.startswith(" ") or suffix.startswith((".", ",", "!", "?", ";", ":")):
            ids.append(token)
    return sorted(set(ids + [tokenizer.eos_token_id]))


class WordConstraint(LogitsProcessor):
    """Replace the artificial word-end EOS with actual boundary probability mass."""
    def __init__(self, trie, start, eos, boundaries):
        self.trie, self.start, self.eos = trie, start, eos
        self.boundaries = boundaries

    def __call__(self, input_ids, scores):
        result = torch.full_like(scores, -float("inf"))
        for row, ids in enumerate(input_ids):
            node = self.trie
            for token in ids[self.start:].tolist():
                node = node[token]
            for token in node:
                if token == self.eos:
                    # A boundary can be punctuation or any token beginning a new word.
                    result[row, token] = torch.logsumexp(scores[row, self.boundaries], dim=0)
                else:
                    result[row, token] = scores[row, token]
        return result


def sample_word(model, prompt, paths, used, top_k, top_p, seed, boundaries):
    """Sample subwords in their actual prefix context, constrained to trie paths."""
    trie, lookup = {}, {}
    for path, word in paths.items():
        if word.casefold() in used:
            continue
        lookup[path] = word
        node = trie
        for token in path:
            node = node.setdefault(token, {})
    if not lookup:
        raise ValueError("Brak niewykorzystanych słów dla tego prefiksu")
    inputs = model.tokenizer(prompt, return_tensors="pt").to(model.device)
    start = inputs.input_ids.shape[1]
    eos = model.tokenizer.eos_token_id
    constraint = WordConstraint(trie, start, eos, boundaries)
    torch.manual_seed(seed)
    with torch.inference_mode():
        result = model.model.generate(
            **inputs, do_sample=True, max_new_tokens=max(map(len, lookup)),
            logits_processor=LogitsProcessorList([constraint]), top_k=top_k, top_p=top_p,
            temperature=0.8, eos_token_id=eos, pad_token_id=eos,
        )
    tail = result[0, start:].tolist()
    if eos not in tail:
        raise RuntimeError("Generowanie nie zakończyło pełnego słowa")
    path = tuple(tail[:tail.index(eos) + 1])
    if path not in lookup:
        raise RuntimeError("Model wygenerował niedozwoloną ścieżkę tokenów")
    return lookup[path]


def related_pairs(words):
    """A deliberately conservative heuristic, not a Polish stemmer."""
    return sum(1 for i, word in enumerate(words) for previous in words[:i]
               if word != previous and len(word) >= 6 and len(previous) >= 6
               and word[:5] == previous[:5])


def quality_score(logp, text=""):
    """Score mean, the weakest token, sudden drops, and related word forms."""
    if not logp:
        raise ValueError("Brak prawdopodobieństw tokenów")
    mean = sum(logp) / len(logp)
    worst = sum(sorted(logp)[:max(1, (len(logp) + 3) // 4)]) / max(1, (len(logp) + 3) // 4)
    minimum = min(logp)
    drop = max((max(0.0, a - b) for a, b in zip(logp, logp[1:])), default=0.0)
    words = prefix_words(text)
    repeats = len(words) - len(set(words))
    related = related_pairs(words)
    old_score = mean + 0.5 * worst - 0.3 * drop - 3 * repeats - max(0, len(words) - 12) * 0.2
    score = mean + 0.35 * minimum - 0.15 * max(0, drop - 3) - 3 * repeats - 1.5 * related
    return {"mean_logp": mean, "min_logp": minimum, "worst_quarter_logp": worst,
            "max_drop": drop, "related_pairs": related, "old_score": old_score,
            "selection_score": score}


def candidate_log_probs(model, prefix, texts):
    """Score complete retokenized sentences, including punctuation, in context."""
    sequences, starts = [], []
    for text in texts:
        encoded = model.tokenizer(text, add_special_tokens=True, return_offsets_mapping=True)
        offsets = encoded["offset_mapping"]
        starts.append(next((i for i, (_, end) in enumerate(offsets) if end > len(prefix)), len(offsets)))
        sequences.append(encoded["input_ids"])
    full = model._token_scores(sequences, [1] * len(sequences), batch_size=4)
    return [(row, row[max(0, start - 1):]) for row, start in zip(full, starts)]


def generate(model, prefix, paths, top_k, top_p, seed, boundaries):
    if not valid_prefix(prefix):
        raise ValueError("Niepoprawny prefiks")
    used = set(prefix_words(prefix))
    sentence = prefix
    # Consider stopping after each complete word, instead of forcing four words.
    endings = [prefix + "."] if prefix[-1].isalpha() else []
    for step in range(NEW_WORDS):
        try:
            word = sample_word(model, sentence, paths, used, top_k, top_p, seed + step, boundaries)
        except ValueError:
            if not endings:
                raise
            break
        sentence += ("" if sentence.endswith(" ") else " ") + word
        used.add(word.casefold())
        endings.append(sentence + ".")
    scores = candidate_log_probs(model, prefix, endings)
    choices = []
    for text, (logp, continuation_logp) in zip(endings, scores):
        # Stop immediately only when the model gives the period substantial mass.
        if text == prefix + "." and (not continuation_logp or continuation_logp[-1] < -2.3):
            continue
        if not valid_sentence(text, prefix):
            raise ValueError("Nie udało się wygenerować poprawnego zdania z tego prefiksu")
        choices.append({"text": text, **quality_score(logp, text)})
    if not choices:
        raise ValueError("Brak poprawnej kontynuacji dla tego prefiksu")
    return max(choices, key=lambda candidate: candidate["selection_score"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--prefixes", type=Path, default=PREFIXES)
    parser.add_argument("--limit", type=int, default=1, help="liczba losowanych prefiksów")
    parser.add_argument("--samples", type=int, default=SAMPLES)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.limit < 1 or args.samples < 1:
        parser.error("--limit i --samples muszą być dodatnie")
    if args.output.exists():
        raise FileExistsError(args.output)
    prefixes = select_prefixes(args.prefixes.read_text(encoding="utf-8").splitlines(),
                               args.limit, args.seed)
    letters = {prefix_words(prefix)[0][0] for prefix in prefixes}
    all_words = {letter: set() for letter in letters}
    with WORDS.open(encoding="utf-8") as source:
        for line in source:
            fields = line.split()
            if fields:
                word = fields[0].casefold()
                if word.isalpha() and word[0] in letters:
                    all_words[word[0]].add(word)
    model = Model()
    boundaries = boundary_tokens(model.tokenizer)
    vocabularies = {}
    results = []
    for i, prefix in enumerate(prefixes):
        letter = prefix_words(prefix)[0][0]
        if letter not in vocabularies:
            vocabularies[letter] = make_vocabulary(model.tokenizer, all_words[letter])
        methods = {}
        for name, top_k, top_p in [("top-k", 40, 1.0), ("top-p", 0, 0.9)]:
            options = [generate(model, prefix, vocabularies[letter], top_k, top_p,
                                args.seed + i * 1000 + j * 10, boundaries)
                       for j in range(args.samples)]
            best = max(options, key=lambda candidate: candidate["selection_score"])
            methods[name] = {"best": best, "candidates": options}
            print(f"{name}: {best['text']} ({best['selection_score']:.3f})", flush=True)
        results.append({"prefix": prefix, "methods": methods})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump({"model": model.info(), "samples": args.samples, "new_words": NEW_WORDS,
                   "results": results}, output, ensure_ascii=False, indent=2)
    print(f"Zapisano wyniki: {args.output}")


if __name__ == "__main__":
    main()
