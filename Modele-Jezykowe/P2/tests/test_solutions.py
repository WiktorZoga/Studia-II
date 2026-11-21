import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import torch

from common import Model, accuracy, load_riddles, save_result
from zad1 import binomial_tail, make_data, make_prompt, sample_facts
from zad2 import WordSampler
from zad3 import BM25, hybrid_rank
from zad4 import beam_search, parse_variants
from zad5 import generate_candidate, quality_score, valid_sentence

ROOT = Path(__file__).resolve().parents[1]


class Batch(dict):
    def __init__(self, ids):
        super().__init__(input_ids=ids)
        self.input_ids = ids

    def to(self, device):
        return self


class Tokenizer:
    eos_token_id = 0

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

    def test_arithmetic_keeps_historical_facts_and_prompts(self):
        previous = json.loads((ROOT/"results/zad1-full.json").read_text())
        demos, development, test = make_data()
        self.assertFalse(set(demos) & {fact for group in test.values() for fact in group})
        self.assertFalse({f for group in development.values() for f in group}
                         & {f for group in test.values() for f in group})
        for fact, row in zip(sample_facts(test, 128), previous["test"]["records"]):
            self.assertEqual(fact, (row["fact"]["a"], row["fact"]["b"]))
            self.assertEqual(make_prompt(demos, fact), row["prompt"])
        self.assertAlmostEqual(binomial_tail(24, 128, 1/11),
                               previous["test"]["summary"]["one_sided_exact_binomial_p"])

    def test_trie_short_word_and_excluded_branches(self):
        sampler = WordSampler(fake_lm(), ["kot", "kotek", "pies"])
        self.assertEqual(sampler.sample("prompt", n=9)["samples"], ["kot"]*9)
        self.assertEqual(sampler.sample("prompt", n=1, exclude={"kot"})["samples"], ["kotek"])
        self.assertEqual(sampler.sample("prompt", n=1, exclude={"kot", "kotek"})["samples"], ["pies"])
        self.assertEqual(sampler.sample("prompt", n=1, exclude={"kotek"})["samples"], ["kot"])
        with self.assertRaises(ValueError):
            sampler.sample("prompt", exclude={"kot", "kotek", "pies"})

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

    def test_definition_retrieval_and_hybrid(self):
        index = BM25({"kot": ["mruczy zwierzę"], "pies": ["szczeka zwierzę"]})
        self.assertEqual(index.rank("mruczy")[0][0], "kot")
        self.assertEqual(index.rank("nieznane"), [("kot", 0), ("pies", 0)])
        self.assertEqual(hybrid_rank([("kot", 10), ("pies", 5)], {"pies": 8}, 8), ["kot", "pies"])

    def test_beam_beats_greedy_and_ignores_variant_order(self):
        scores = {"a": -1, "b": -2, "a x": -20, "b x": -3}
        model = SimpleNamespace(score_texts=lambda texts: [scores[text] for text in texts])
        groups = parse_variants("b|a x")
        self.assertEqual(beam_search(groups, model, 1)[0][0], ["a", "x"])
        self.assertEqual(beam_search(groups, model, 2)[0][0], ["b", "x"])
        self.assertEqual(beam_search(groups, model), beam_search(parse_variants("a|b x"), model))

    def test_sentence_rules_and_probability_drop_penalty(self):
        self.assertTrue(valid_sentence("Życzliwy żeglarz żartuje."))
        for text in ["Piekarz  piecze.", "Piekarz piekarz.", "Piekarz gotuje.", "Piekarz piecze"]:
            self.assertFalse(valid_sentence(text))
        self.assertLess(quality_score([-1, -10, -1])["selection_score"],
                        quality_score([-4, -4, -4])["selection_score"])

    def test_alliteration_reuses_sampler_and_scores_original_text(self):
        calls = []

        def sample(prompt, **kwargs):
            calls.append(kwargs)
            return {"samples": [["przed", "podaniem"][len(calls)-1]]}

        lm = SimpleNamespace(score_continuations=lambda prompt, texts: [-1., -100.],
                             token_log_probs=lambda prompt, suffix: [-2., -2., -2.])
        result = generate_candidate(lm, SimpleNamespace(sample=sample), "Prawdziwy piekarz")
        self.assertEqual(result["text"], "Prawdziwy piekarz przed podaniem.")
        self.assertIn("przed", calls[1]["exclude"])
        self.assertEqual(result["termination"], "model_period")
        self.assertEqual(result["selection_score"], -2.5)

    def test_saving_preserves_existing_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"output.json"
            save_result(path, {"value": 1})
            with self.assertRaises(FileExistsError):
                save_result(path, {"value": 2})
            self.assertEqual(json.loads(path.read_text()), {"value": 1})


if __name__ == "__main__":
    unittest.main()
