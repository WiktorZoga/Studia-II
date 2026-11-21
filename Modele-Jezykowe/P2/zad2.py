from common import (Model, accuracy, generate_words, load_riddles,
                    make_trie, read_definitions, rerank_by_definition, save_result)

LIMIT = 200
BEAMS = 8

def main():
    lm = Model()
    words = read_definitions()
    trie, paths = make_trie(lm.tokenizer, words)
    rows = []

    for i, riddle in enumerate(load_riddles(LIMIT), 1):
        generated = generate_words(lm, riddle["query"], trie, paths, BEAMS)
        ranking = rerank_by_definition(lm, riddle["query"], generated)
        rows.append({**riddle, "generated": generated, "ranking": ranking})
        print(f"{i}/{LIMIT}: {ranking[0]}", flush=True)

    plain = accuracy([{**r, "ranking": r["generated"]} for r in rows])
    final = accuracy(rows)
    recall = sum(r["answer"] in r["generated"] for r in rows) / len(rows)
    print("Generacja:", plain)
    print("Po rerankingu:", final)
    print(f"Recall@{BEAMS}: {recall:.1%}")

    save_result("results/zad2.json", {
        "model": lm.info(), "generation": plain, "reranking": final,
        "recall": recall, "rows": rows,
    })


if __name__ == "__main__":
    main()
