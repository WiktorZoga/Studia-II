import argparse
import json
from pathlib import Path
import re
import shlex

from common import Model

BEAM_WIDTH = 8
INPUT = Path(__file__).parent / "data/variants_demo.txt"
EXAMPLE = (
    "wprost|wyprosty|wyprostu|wyprost "
    "uwielbiała|wielbił|wielbiła|uwielbił|wielbiło|uwielbiał|uwielbiało|uwielbiały "
    "słuchać|osłuchać|słychać|usłuchać "
    "o|i|e|a|ó|ę|y|ą|u "
    "wartościach własnych|owłosionych "
    "macierzy|mocarz|macierzą|macierze|mocarza|mocarze|mocarzy|macierz"
)


def parse_variants(text):
    """Zacytuj całą grupę wielowyrazową, np. "duży dom|pałac"."""
    text = re.sub(r'(?<!\S)wartościach własnych\|owłosionych(?!\S)',
                  '"wartościach własnych|owłosionych"', text)
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = lexer.escape = ""
    lexer.quotes = '"'
    groups = [part.split("|") for part in lexer]
    if any(not option for group in groups for option in group):
        raise ValueError("Pusty wariant słowa")
    return groups


def solve(groups, model, width):
    """Przechowuj width najbardziej prawdopodobnych częściowych zdań."""
    if width < 1 or not groups or any(not group or any(not word for word in group) for group in groups):
        raise ValueError("Potrzebne są niepuste warianty i dodatnia szerokość wiązki")
    beam = [([], 0.0)]
    for options in groups:
        sentences = [words + [word] for words, _ in beam for word in sorted(set(options))]
        # Suma log-p preferowałaby krótszy wariant już w grupie wielowyrazowej.
        scores = model.score_texts([" ".join(words) for words in sentences], normalize=True)
        beam = sorted(zip(sentences, scores), key=lambda x: -x[1])[:width]
    return beam[0][0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--output", type=Path, default=Path("results/zad4-new.json"))
    parser.add_argument("--beam-width", type=int, default=BEAM_WIDTH)
    args = parser.parse_args()
    if args.beam_width < 1:
        parser.error("--beam-width musi być dodatnie")
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.input == INPUT and not args.input.exists():
        texts = [EXAMPLE]
    else:
        texts = args.input.read_text(encoding="utf-8").splitlines()
    model = Model()
    results = []

    for text in texts:
        groups = parse_variants(text)
        if not groups:
            continue
        reference = [group[0] for group in groups] 
        result = {"input": text, "reference": " ".join(reference)}
        for method, width in [("greedy", 1), ("beam", args.beam_width)]:
            prediction = solve(groups, model, width)
            result[method] = {
                "prediction": " ".join(prediction),
                "correct_positions": sum(x == y for x, y in zip(prediction, reference)),
                "n": len(reference),
                "exact_match": prediction == reference,
            }
        results.append(result)
        print("Wzorzec:", result["reference"])
        print("Greedy:  ", result["greedy"]["prediction"])
        print("Beam:    ", result["beam"]["prediction"], "\n")

    for method in ("greedy", "beam"):
        hits = sum(r[method]["correct_positions"] for r in results)
        total = sum(r[method]["n"] for r in results)
        if total:
            print(f"{method}: {hits}/{total} = {hits/total:.1%} pozycji")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump({"model": model.info(), "beam_width": args.beam_width, "score": "mean_token_logp",
                   "samples": results}, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")
    print(f"Wyniki: {args.output}")


if __name__ == "__main__":
    main()
