from sklearn.feature_extraction.text import TfidfVectorizer
from common import (Model, accuracy, generate_words, load_riddles,
                    make_trie, read_definitions, rerank_by_definition, save_result)

LIMIT = 200
SHORTLIST = 64
BEAMS = 8


def main():
    definitions = read_definitions()
    words = list(definitions)
    texts = [" ".join(definitions[word]) for word in words]

    # Podobieństwo zagadki do definicji słownikowych.
    tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
    vectors = tfidf.fit_transform(texts)
    lm = Model()
    rows = []

    for i, riddle in enumerate(load_riddles(LIMIT), 1):
        similarities = (vectors @ tfidf.transform([riddle["query"]]).T).toarray().ravel()
        best = similarities.argsort()[::-1][:SHORTLIST]
        candidates = [words[j] for j in best]

        trie, paths = make_trie(lm.tokenizer, candidates)
        generated = generate_words(lm, riddle["query"], trie, paths, BEAMS)
        ranking = rerank_by_definition(lm, riddle["query"], generated)
        rows.append({**riddle, "retrieval": candidates, "generated": generated,
                     "ranking": ranking})
        print(f"{i}/{LIMIT}: {ranking[0]}", flush=True)

    lexical = accuracy([{**r, "ranking": r["retrieval"]} for r in rows])
    plain = accuracy([{**r, "ranking": r["generated"]} for r in rows])
    final = accuracy(rows)
    recall = sum(r["answer"] in r["retrieval"] for r in rows) / len(rows)

    print("TF-IDF:", lexical)
    print("Generacja:", plain)
    print("Po rerankingu:", final)
    print(f"Recall@{SHORTLIST}: {recall:.1%}")

    save_result("results/zad3.json", {
        "model": lm.info(), "tfidf": lexical, "generation": plain,
        "reranking": final, "recall": recall, "rows": rows,
    })


if __name__ == "__main__":
    main()
