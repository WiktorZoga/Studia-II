"""Generuj odpowiedzi z pełnego słownika przez beam search z trie."""
import argparse
from pathlib import Path

from common import MODEL_NAME, Model, accuracy, generate_words, load_riddles, make_trie, read_definitions, save_result

RESULTS = Path(__file__).parent / "results"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--output", type=Path, default=RESULTS / "zad2-final.json")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit musi być nieujemne (0 = cały podział testowy)")
    if args.output.exists():
        raise FileExistsError(args.output)
    lm = Model(args.model)
    words = read_definitions()
    trie, paths = make_trie(lm.tokenizer, words)
    riddles = load_riddles(args.limit)
    rows = []
    for i, riddle in enumerate(riddles, 1):
        ranking = generate_words(lm, riddle["query"], trie, paths, beams=20)
        rows.append({**riddle, "ranking": ranking})
        if i % 20 == 0:
            print(f"{i}/{len(riddles)}", flush=True)
    summary = accuracy(rows)
    print(summary)
    save_result(args.output, {
        "model": lm.info(), "vocabulary_size": len(words), "beam_width": 20,
        "summary": summary,
        "top8_of_beam20": accuracy([{**row, "ranking": row["ranking"][:8]} for row in rows]),
        "rows": rows,
    })


if __name__ == "__main__":
    main()
