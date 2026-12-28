import json
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import torch

from common import Model, accuracy, generate_words, load_riddles, make_trie, read_definitions, save_result
from zad1 import create_tests, p_value
from zad3 import rank_candidates

ROOT = Path(__file__).resolve().parents[1]


class Batch(dict):
    def __init__(self, ids):
        super().__init__(input_ids=ids)
        self.input_ids = ids

    def to(self, device):
        return self


class Tokenizer:
    eos_token_id = 0
    bos_token_id = None

    def encode(self, text, add_special_tokens=False):
        return {"": [], "a": [1], "b": [2], "bc": [2, 3],
                " kot": [1], " kotek": [1, 2], " pies": [3]}[text]

    def __call__(self, text, return_tensors="pt"):
        return Batch(torch.tensor([[8, 9]]))


class FakeModel:
    def __call__(self, input_ids, attention_mask, use_cache=False):
        logits = torch.tensor([0., 1., 2., 3.]).repeat(*input_ids.shape, 1)
        return SimpleNamespace(logits=logits)

    def generate(self, input_ids, prefix_allowed_tokens_fn, num_return_sequences,
                 max_new_tokens, **kwargs):
        rows = []
        for _ in range(num_return_sequences):
            row = input_ids[0].tolist()
            for _ in range(max_new_tokens):
                token = min(prefix_allowed_tokens_fn(0, torch.tensor(row)))
                row.append(token)
                if token == 0:
                    break
            rows.append(row)
        width = max(map(len, rows))
        return torch.tensor([row + [0]*(width-len(row)) for row in rows])


def fake_lm():
    lm = Model.__new__(Model)
    lm.device, lm.context_length = "cpu", 100
    lm.tokenizer, lm.model = Tokenizer(), FakeModel()
    return lm


class SolutionsTests(unittest.TestCase):
    def test_scoring_excludes_prompt_and_padding(self):
        lm = fake_lm()
        expected = torch.tensor([0., 1., 2., 3.]).log_softmax(-1)
        scores = lm.score_continuations("a", ["b", "bc", ""])
        self.assertAlmostEqual(scores[0], float(expected[2]))
        self.assertAlmostEqual(scores[1], float(expected[2]+expected[3]), places=6)
        self.assertEqual(scores[2], 0)
        self.assertAlmostEqual(lm.score_texts(["b"])[0], float(expected[2]))
        self.assertEqual(lm.token_log_probs("a", "bc"), [float(expected[2]), float(expected[3])])

    def test_context_guard(self):
        lm = fake_lm()
        lm.context_length = 2
        with self.assertRaises(ValueError):
            lm.score_continuations("a", ["bc"])

    def test_arithmetic_examples_are_disjoint_and_options_are_valid(self):
        for row in create_tests():
            self.assertNotIn(row["task"], row["examples"])
            self.assertEqual(len(set(row["options"])), 4)
            self.assertIn(row["answer"], row["options"])
        self.assertAlmostEqual(p_value(1, 2), 1 - .75**2)

    def test_trie_supports_short_word_and_its_longer_extension(self):
        lm = fake_lm()
        trie, paths = make_trie(lm.tokenizer, ["kot", "kotek", "pies"])
        self.assertEqual(trie[1], {0: {}, 2: {0: {}}})
        self.assertEqual(paths[(1, 2, 0)], "kotek")
        self.assertEqual(generate_words(lm, "pytanie", trie, paths, beams=1), ["kot"])

    def test_riddle_split_matches_previous_evaluation(self):
        previous = json.loads((ROOT/"results/zad2-test200.json").read_text())
        self.assertEqual(load_riddles(200), [{key: row[key] for key in ("id", "query", "answer")}
                                           for row in previous["predictions"]])

    def test_accuracy_and_reciprocal_rank(self):
        result = accuracy([{"answer": "a", "ranking": ["a", "b"]},
                           {"answer": "b", "ranking": ["a", "b"]},
                           {"answer": "z", "ranking": ["a"]}])
        self.assertEqual(result["accuracy"], 1/3)
        self.assertEqual(result["mrr@20"], 0.5)

    def test_course_definition_parser_keeps_distinct_single_word_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "definitions.txt"
            path.write_text("Kot ;; { { zool } } zwierzę\nkot ;; zwierzę\npies ;; ssak\n",
                            encoding="utf-8")
            self.assertEqual(read_definitions(path), {"kot": ["zwierzę"], "pies": ["ssak"]})

    def test_fusion_keeps_full_vocabulary_and_caps_output(self):
        words = [f"term{i:03d}" for i in range(100)]
        ranking, lexical = rank_candidates(words, list(range(100, 0, -1)), [words[-1]])
        self.assertEqual(len(ranking), 20)
        self.assertIn(words[-1], ranking)
        self.assertNotIn(words[-1], lexical)

    def test_bonus_for_zero_and_answer_below_rank_twenty(self):
        summary = accuracy([{"answer": "a", "ranking": []},
                            {"answer": "b", "ranking": ["x"] * 20 + ["b"]}])
        self.assertEqual(summary["mrr@20"], 0)
        self.assertEqual(summary["bonus"], 0)
        self.assertEqual(accuracy([{"answer": "a", "ranking": ["a"]}])["bonus"],
                         0.5 + math.log2(20))

    def test_saving_preserves_existing_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"output.json"
            save_result(path, {"value": 1})
            with self.assertRaises(FileExistsError):
                save_result(path, {"value": 2})
            self.assertEqual(json.loads(path.read_text()), {"value": 1})


if __name__ == "__main__":
    unittest.main()
