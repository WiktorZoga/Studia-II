"""Cztery przykłady i wybór jednej z czterech odpowiedzi.

W zapisanym eksperymencie Polka uzyskała 235/265 (p < 0.0001 względem
losowych 25%), a PapuGa 67/265 (p = 0.481). To wynik wyboru z listy,
nie pomiar swobodnego generowania odpowiedzi.
"""
import argparse
import gc
import math
import random
from pathlib import Path

import torch

from common import Model, save_result

SEED = 42
MODELS = ["eryk-mazus/polka-1.1b", "flax-community/papuGaPT2"]

# (nazwa, działania, liczba testów, odległość błędnych odpowiedzi)
CATEGORIES = [
    ("Dodawanie cyfr", [(a, "+", b) for a in range(10) for b in range(a, 10)], 40, 1),
    ("Bez przeniesienia", [(a, "+", b) for a in range(10, 90) for b in range(1, 10)
                           if a % 10 + b < 10], 60, 1),
    ("Z przeniesieniem", [(a, "+", b) for a in range(10, 90) for b in range(1, 10)
                           if a % 10 + b >= 10], 60, 1),
    ("Mnożenie cyfr", [(a, "*", b) for a in range(2, 10) for b in range(a, 10)], 25, 1),
    ("Dodawanie 3-cyfrowe", [(a, "+", b) for a in range(120, 900, 17)
                              for b in range(110, 800, 19)], 40, 10),
    ("Mnożenie 2-cyfrowe", [(a, "*", b) for a in range(12, 90)
                             for b in range(11, a + 1)], 40, 10),
]


def calculate(task):
    a, op, b = task
    return a + b if op == "+" else a * b


def prompt_for(task, examples):
    lines = [f"{a} {op} {b} = {calculate((a, op, b))}" for a, op, b in examples]
    a, op, b = task
    return "\n".join(lines + [f"{a} {op} {b} ="])


def make_options(answer, step, rng):
    if step == 1:
        digits = len(str(answer))
        low = 0 if digits == 1 else 10 ** (digits - 1)
        high = 10 ** digits - 1
        start = rng.randint(max(low, answer - 3), min(answer, high - 3))
        options = list(range(start, start + 4))
    else:
        wrong = [answer + d * step for d in (-3, -2, -1, 1, 2, 3)
                 if answer + d * step >= 0
                 and len(str(answer + d * step)) == len(str(answer))]
        rng.shuffle(wrong)
        options = [answer] + wrong[:3]
    rng.shuffle(options)
    return options


def create_tests():
    rng = random.Random(SEED)
    tests = []
    for name, tasks, count, step in CATEGORIES:
        tasks = tasks.copy()
        rng.shuffle(tasks)
        examples = tasks[:4]
        for task in tasks[4:4 + count]:
            tests.append({
                "category": name,
                "task": task,
                "answer": calculate(task),
                "options": make_options(calculate(task), step, rng),
                "examples": examples,
            })
    return tests


def p_value(hits, n):
    """P(X >= hits) dla X ~ Bin(n, 0.25), test jednostronny."""
    return sum(math.comb(n, k) * 0.25**k * 0.75**(n-k)
               for k in range(hits, n + 1))


def pretty_p(p):
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def evaluate(model, tests):
    records = []
    for test in tests:
        for shots in (0, 4):
            prompt = prompt_for(test["task"], test["examples"][:shots])
            scores = model.score_continuations(
                prompt, [f" {value}" for value in test["options"]]
            )
            answer = test["options"][max(range(4), key=lambda i: scores[i])]
            records.append({
                "category": test["category"], "shots": shots,
                "expression": " ".join(map(str, test["task"])),
                "correct_answer": test["answer"],
                "options": test["options"], "prediction": answer,
                "correct": answer == test["answer"],
            })
    summary = []
    for name, *_ in CATEGORIES:
        for shots in (0, 4):
            subset = [row for row in records
                      if row["category"] == name and row["shots"] == shots]
            hits = sum(row["correct"] for row in subset)
            summary.append({"category": name, "shots": shots,
                            "hits": hits, "n": len(subset),
                            "accuracy": hits / len(subset),
                            "p_value": p_value(hits, len(subset))})
    return {"model": model.info(), "summary": summary, "records": records}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results/zad1-final.json")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    tests = create_tests()
    results = []
    print(f"{len(tests)} działań, 0-shot i 4-shot, cztery odpowiedzi (losowo 25%).\n")

    for model_name in MODELS:
        print(f"Model: {model_name}", flush=True)
        model = Model(model_name)
        result = evaluate(model, tests)
        results.append(result)
        print(f"{'Kategoria':24} {'0-shot':>9} {'4-shot':>9} {'p (4-shot)':>12}")
        for name, *_ in CATEGORIES:
            zero, four = [row for row in result["summary"] if row["category"] == name]
            print(f"{name:24} {zero['accuracy']:>8.1%} {four['accuracy']:>9.1%} "
                  f"{pretty_p(four['p_value']):>12}")
        four = [row for row in result["records"] if row["shots"] == 4]
        hits = sum(row["correct"] for row in four)
        print(f"Łącznie 4-shot: {hits}/{len(four)} = {hits / len(four):.1%}, "
              f"p {pretty_p(p_value(hits, len(four)))}\n", flush=True)
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()

    save_result(args.output, {"seed": SEED, "results": results})


if __name__ == "__main__":
    main()
