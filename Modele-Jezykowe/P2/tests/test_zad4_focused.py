import itertools
import unittest
from types import SimpleNamespace

from common import Model
from zad4 import EXAMPLE, parse_variants, solve


class Scorer:
    def __init__(self, scores):
        self.scores = scores
        self.calls = []

    def score_texts(self, texts, *, normalize):
        assert normalize
        self.calls.append(texts)
        return [self.scores[text] for text in texts]


class TaskFourTests(unittest.TestCase):
    def test_score_texts_preserves_zero_bos_and_falls_back_only_for_none(self):
        model = Model.__new__(Model)
        captured = []
        model.tokenizer = SimpleNamespace(bos_token_id=0, eos_token_id=9,
                                          encode=lambda text, add_special_tokens: [4, 5])
        model._token_scores = lambda sequences, starts, batch_size: (
            captured.append((sequences, starts)) or [[-1.0, -2.0]])
        self.assertEqual(model.score_texts(['tekst']), [-3.0])
        self.assertEqual(captured[-1], ([[0, 4, 5]], [1]))
        model.tokenizer.bos_token_id = None
        self.assertEqual(model.score_texts(['tekst']), [-3.0])
        self.assertEqual(captured[-1], ([[9, 4, 5]], [1]))

    def test_split_uses_whitespace_and_preserves_alternative_content(self):
        self.assertEqual(parse_variants(' \tŻaba|żółw\t w|we  łódce|łodzi\n'),
                         [['Żaba', 'żółw'], ['w', 'we'], ['łódce', 'łodzi']])
        self.assertEqual(parse_variants('  \t\n'), [])
        for text in ('kot| pies', '|kot', 'kot|', 'kot||pies'):
            with self.assertRaises(ValueError):
                parse_variants(text)

    def test_beam_outperforms_greedy_and_uses_whole_context(self):
        scores = {'a': -1, 'b': -2, 'a x': -20, 'b x': -3}
        greedy, beam = Scorer(scores), Scorer(scores)
        groups = parse_variants('a|b x')
        self.assertEqual(solve(groups, greedy, 1), ['a', 'x'])
        self.assertEqual(solve(groups, beam, 2), ['b', 'x'])
        self.assertEqual(beam.calls[1], ['a x', 'b x'])

    def test_pdf_multiword_group_and_permuted_alternatives(self):
        group = ['wartościach własnych', 'owłosionych']
        self.assertEqual(parse_variants(EXAMPLE)[4], group)
        self.assertEqual(len(parse_variants(EXAMPLE)), 6)
        for text in ('wartościach własnych|owłosionych',
                     '"owłosionych|wartościach własnych"'):
            scores = {'wartościach własnych': -1, 'owłosionych': -2}
            self.assertEqual(solve(parse_variants(text), Scorer(scores), 2), group[:1])

    def test_order_and_ties_do_not_depend_on_first_alternative(self):
        scores = {'a': -1, 'b': -1, 'a x': -3, 'b x': -2}
        for width in (1, 2):
            a = solve(parse_variants('a|b x'), Scorer(scores), width)
            b = solve(parse_variants('b|a x'), Scorer(scores), width)
            self.assertEqual(a, b)
        self.assertEqual(solve(parse_variants('b|a x'), Scorer(scores), 2), ['b', 'x'])
        many = {'a': -1, 'b': -2, 'c': -3, 'a x': -9, 'b x': -1, 'c x': -8}
        for order in itertools.permutations(('a', 'b', 'c')):
            self.assertEqual(solve([list(order), ['x']], Scorer(many), 3), ['b', 'x'])

    def test_invalid_search_inputs(self):
        for groups, width in (([], 1), ([['a']], 0), ([[]], 1), ([['']], 1)):
            with self.assertRaises(ValueError):
                solve(groups, Scorer({}), width)


if __name__ == '__main__':
    unittest.main()
