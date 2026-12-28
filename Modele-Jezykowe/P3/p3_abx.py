from pathlib import Path
import ast
import numpy as np

def load_vectors(path):
    rows = [line.split() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    words = [row[0] for row in rows]
    x = np.array([list(map(float, row[1:])) for row in rows])
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    if len(set(words)) != len(words) or not np.isfinite(x).all() or (norms == 0).any():
        raise ValueError("Niepoprawne embeddingi")
    return words, x / norms

def load_groups(path="word_emb_evaluation.py"):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "clusters_txt" for t in node.targets):
            return [line.split()[1:] for line in ast.literal_eval(node.value).splitlines() if line.strip()]
    raise ValueError("Brak clusters_txt")

def exact_abx(gram, words, groups):
    index = {w: i for i, w in enumerate(words)}
    groups = [np.array([index[w] for w in g]) for g in groups]
    score = 0.
    for i, g in enumerate(groups):
        for a in g:
            same = g[g != a]
            for j, b in enumerate(groups):
                if i != j:
                    score += (gram[a, same, None] > gram[a, b][None, :]).mean() / (len(groups)*len(g)*(len(groups)-1))
    return score

def combine(a, b, weight):
    return np.concatenate([np.sqrt(weight)*a, np.sqrt(1-weight)*b], axis=1)

def save_vectors(path, words, vectors):
    with Path(path).open("w", encoding="utf-8") as out:
        for word, v in zip(words, vectors):
            out.write(word + " " + " ".join(f"{x:.8g}" for x in v) + "\n")
