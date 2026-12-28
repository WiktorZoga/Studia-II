import random
import unittest
from types import SimpleNamespace

import torch
from transformers import TopKLogitsWarper, TopPLogitsWarper
from zad5 import (generate, make_vocabulary, prefix_words, quality_score,
                  sample_word, select_prefixes, valid_prefix, valid_sentence, WordConstraint, candidate_log_probs)


class Tokenizer:
    eos_token_id = 0
    pieces = {1: ' ż', 2: 'aba', 3: 'ółw', 4: ' żubr', 5: 'ż', 6: 'ubr', 9: 'Test'}

    def encode(self, text, add_special_tokens=False):
        return {'Test': [9], ' żaba': [1, 2], ' żółw': [1, 3], ' żubr': [4],
                'żubr': [5, 6]}.get(text, [])

    def decode(self, tokens, clean_up_tokenization_spaces=False):
        return ''.join(self.pieces[t] for t in tokens)

    def __call__(self, prompt, return_tensors):
        class Batch(dict):
            def to(self, device):
                return self
        batch = Batch(input_ids=torch.tensor([[9]]))
        batch.input_ids = batch['input_ids']
        return batch


class FakeGenerator:
    def generate(self, input_ids, logits_processor, **kwargs):
        self.kwargs = kwargs
        row = input_ids[0].tolist()
        while True:
            scores = torch.zeros((1, 10))
            scores = logits_processor(torch.tensor([row]), scores)
            token = int(torch.where(torch.isfinite(scores[0]))[0].min())
            row.append(token)
            if token == 0:
                return torch.tensor([row])



class TaskFiveTests(unittest.TestCase):
    def test_polish_punctuation_and_whitespace(self):
        self.assertTrue(valid_prefix('Życzliwy żeglarz, '))
        self.assertTrue(valid_sentence('Życzliwy żeglarz, żartuje!', 'Życzliwy żeglarz, '))
        for text in ['Żaba  żubr.', 'Żaba , żubr.', 'Żaba żubr', 'Żaba zając.',
                     'Żaba żABA.', 'Żaba żubr. ']:
            self.assertFalse(valid_sentence(text), text)
        self.assertFalse(valid_prefix('Żaba pies'))
        self.assertEqual(prefix_words('Śmiały śpiewak'), ['śmiały', 'śpiewak'])

    def test_random_prefix_selection_preserves_content(self):
        prefixes = ['Żaba żartuje ', 'Piekarz piecze', 'Kot kroczy', 'Ryba rośnie']
        selected = select_prefixes(prefixes, 4, 4)
        self.assertEqual(set(selected), set(prefixes))
        self.assertNotEqual(selected, prefixes)
        self.assertEqual(selected, select_prefixes(prefixes, 4, 4))

    def test_subwords_and_excluded_words(self):
        tokenizer = Tokenizer()
        paths = make_vocabulary(tokenizer, ['żaba', 'żółw', 'żubr', 'żaba2'])
        self.assertIn((1, 2, 0), paths)
        fake = FakeGenerator()
        model = SimpleNamespace(tokenizer=tokenizer, model=fake, device='cpu')
        self.assertEqual(sample_word(model, 'Żeglarz', paths, {'żaba'}, 40, 1.0, 7, [0]), 'żółw')
        self.assertEqual(fake.kwargs['top_k'], 40)
        self.assertEqual(fake.kwargs['top_p'], 1.0)
        self.assertEqual(sample_word(model, 'Żeglarz', paths, {'żaba', 'żółw'}, 0, 0.9, 7, [0]), 'żubr')
        self.assertEqual(fake.kwargs['top_p'], 0.9)
        with self.assertRaises(ValueError):
            sample_word(model, 'Żeglarz', paths, {'żaba', 'żółw', 'żubr'}, 0, .9, 7, [0])

    def test_score_penalizes_drops_and_repetitions(self):
        smooth = quality_score([-4, -4, -4], 'Żaba żubr żółw.')
        drop = quality_score([-1, -10, -1], 'Żaba żubr żółw.')
        repeat = quality_score([-4, -4, -4], 'Żaba żubr żaba.')
        self.assertGreater(smooth['selection_score'], drop['selection_score'])
        self.assertGreater(smooth['selection_score'], repeat['selection_score'])
        self.assertEqual(drop['max_drop'], 9)

    def test_candidate_scores_full_sentence_with_prefix_context(self):
        class FullTokenizer:
            def __call__(self, text, **kwargs):
                self.text = text
                return {"input_ids": [10, 11, 12, 13],
                        "offset_mapping": [(0, 0), (0, 3), (3, 7), (7, 8)]}
        tokenizer = FullTokenizer()
        model = SimpleNamespace(tokenizer=tokenizer,
                                _token_scores=lambda sequences, starts, batch_size: [[-1, -2, -3]])
        full, continuation = candidate_log_probs(model, 'Kot', ['Kot kpi.'])[0]
        self.assertEqual(tokenizer.text, 'Kot kpi.')
        self.assertEqual(full, [-1, -2, -3])
        self.assertEqual(continuation, [-2, -3])

    def test_boundary_probability_uses_original_logits(self):
        trie = {1: {0: {}, 2: {0: {}}}}
        processor = WordConstraint(trie, 1, 0, [3, 4])
        logits = torch.tensor([[0., 1., 2., 3., 4.]])
        result = processor(torch.tensor([[9, 1]]), logits)
        self.assertAlmostEqual(result[0, 0].item(), torch.logsumexp(logits[0, [3, 4]], 0).item())
        self.assertEqual(result[0, 2].item(), 2.)
        self.assertTrue(torch.isneginf(result[0, 3]))

    def test_finished_word_keeps_valid_distribution_if_generation_continues(self):
        processor = WordConstraint({1: {0: {}}}, 1, 0, [0, 2])
        logits = torch.tensor([[0., 1., 2.]])
        for tail in ([1, 0], [1, 0, 0]):
            filtered = processor(torch.tensor([[9, *tail]]), logits)
            probabilities = torch.softmax(filtered, dim=-1)
            self.assertTrue(torch.isfinite(probabilities).all())
            self.assertEqual(probabilities.tolist(), [[1.0, 0.0, 0.0]])

    def test_top_k_and_top_p_truncate_constrained_distribution(self):
        constrained = WordConstraint({1: {}, 2: {}, 3: {}}, 1, 0, [0])
        ids = torch.tensor([[9]])
        logits = constrained(ids, torch.tensor([[0., 3., 2., 1., 100.]]))
        top_k = TopKLogitsWarper(2)(ids, logits)
        top_p = TopPLogitsWarper(0.7)(ids, logits)
        self.assertEqual(torch.isfinite(top_k).sum().item(), 2)
        self.assertEqual(torch.isfinite(top_p).sum().item(), 2)
        self.assertTrue(torch.isneginf(top_k[0, 4]))
        self.assertTrue(torch.isneginf(top_p[0, 4]))

    def test_generation_preserves_prefix_and_can_stop_early(self):
        from unittest.mock import patch
        prefix = 'Życzliwy żeglarz, '
        words = ['żartuje', 'żongluje', 'żuje', 'żurawinę']
        logps = [([-2, -2], [-2]), ([-4, -4], [-4]),
                 ([-5, -5], [-5]), ([-6, -6], [-6])]
        with patch('zad5.sample_word', side_effect=words), \
             patch('zad5.candidate_log_probs', return_value=logps):
            result = generate(None, prefix, {}, 40, 1, 1, [])
        self.assertEqual(result['text'], prefix + 'żartuje.')
        self.assertTrue(valid_sentence(result['text'], prefix))

    def test_related_forms_penalized(self):
        self.assertGreater(quality_score([-3, -3], 'Śmiały śpiewak śmieje.')['selection_score'],
                           quality_score([-3, -3], 'Śmiały śpiewak śpiewa.')['selection_score'])



if __name__ == '__main__':
    unittest.main()
