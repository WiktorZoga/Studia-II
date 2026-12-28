"""Połącz generację z P2.2 z rankingiem wszystkich definicji według TF-IDF."""
import argparse
import hashlib
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

from common import COURSE_DEFINITIONS, Model, accuracy, load_riddles, read_definitions, rerank_by_definition, save_result

RESULTS = Path(__file__).parent / "results"


def rank_candidates(words, similarities, generated):
    """Zsumuj odwrotności przesuniętych rang, z równą wagą obu metod."""
    lexical = sorted(zip(words, similarities), key=lambda pair: (-pair[1], pair[0]))
    generation_rank = {word: i for i, word in enumerate(generated, 1)}
    scores = {}
    for i, (word, similarity) in enumerate(lexical, 1):
        score = 1 / (20 + i) if similarity > 0 else 0
        if word in generation_rank:
            score += 1 / (20 + generation_rank[word])
        scores[word] = score
    return sorted(scores, key=lambda word: (-scores[word], word))[:20], [w for w, _ in lexical[:20]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task2-results", type=Path, default=RESULTS / "zad2-final.json")
    parser.add_argument("--definitions", type=Path, default=COURSE_DEFINITIONS)
    parser.add_argument("--output", type=Path, default=RESULTS / "zad3-final.json")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    generation = json.loads(args.task2_results.read_text(encoding="utf-8"))
    riddles = load_riddles(len(generation["rows"]))
    if [(r["id"], r["query"]) for r in riddles] != [
            (r["id"], r["query"]) for r in generation["rows"]]:
        raise ValueError("Wyniki P2.2 nie odpowiadają temu podziałowi zagadek")
    definitions = read_definitions(args.definitions)
    words = list(definitions)
    texts = [" ".join(definitions[word]) for word in words]
    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    vectors = tfidf.fit_transform(texts)
    lm = Model(generation["model"]["name"])
    rows = []
    for i, (riddle, previous) in enumerate(zip(riddles, generation["rows"]), 1):
        similarities = (vectors @ tfidf.transform([riddle["query"]]).T).toarray().ravel()
        generated = previous["ranking"]
        fused, lexical = rank_candidates(words, similarities, generated)
        ranking = rerank_by_definition(lm, riddle["query"], fused)
        rows.append({**riddle, "retrieval": lexical, "generated": generated,
                     "fused": fused, "ranking": ranking})
        if i % 20 == 0:
            print(f"{i}/{len(riddles)}", flush=True)

    summary = {"tfidf": accuracy([{**r, "ranking": r["retrieval"]} for r in rows]),
               "generation": accuracy([{**r, "ranking": r["generated"]} for r in rows]),
               "before_reranking": accuracy([{**r, "ranking": r["fused"]} for r in rows]),
               "combined": accuracy(rows)}
    print(summary)
    save_result(args.output, {"model": generation["model"], "vocabulary_size": len(words),
                              "definitions_sha256": hashlib.sha256(args.definitions.read_bytes()).hexdigest(),
                              "summary": summary, "rows": rows})


if __name__ == "__main__":
    main()
