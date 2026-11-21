import gzip
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from common import load_reviews
from zad1 import normalized
from zad3 import SENTIMENT, compatible_tags, generate_variants, mechanical, mechanical_variants, word2vec_variants


class Tests(unittest.TestCase):
    def test_split_is_disjoint_and_stratified(self):
        texts, labels, train, val, test = load_reviews()
        self.assertFalse(set(train) & set(test))
        self.assertFalse(set(train) & set(val))
        self.assertFalse(set(val) & set(test))
        self.assertEqual([len(train), len(val), len(test)], [240, 80, 80])
        self.assertEqual([int(labels[x].sum()) for x in (train, val, test)], [120, 40, 40])
        self.assertEqual(len(set(texts)), len(texts))

    def test_mechanical_preserves_words_and_is_reproducible(self):
        text = 'Ładny hotel i miła obsługa.'
        self.assertEqual(mechanical(text, random.Random(3)), mechanical(text, random.Random(3)))
        self.assertEqual(len(mechanical(text, random.Random(3))), len(text))
        self.assertNotEqual(mechanical(text, random.Random(3)), text)
        variants = mechanical_variants([text], 2, random.Random(3))
        self.assertEqual(len(set(variants + [text])), 3)

    def test_normalization(self):
        self.assertAlmostEqual(np.linalg.norm(normalized(np.array([3., 4.]))), 1.)

    def test_generated_variants_preserve_original_and_retry_duplicates(self):
        class Batch(dict):
            def to(self, device):
                return self

        class Tokenizer:
            eos_token_id = 0
            def __call__(self, prompts, **kwargs):
                n = len(prompts) if isinstance(prompts, list) else 1
                return Batch(input_ids=torch.ones((n, 1), dtype=torch.long))
            def batch_decode(self, tokens, **kwargs):
                return [' to samo' for _ in tokens]
            def decode(self, tokens, **kwargs):
                return ' coś innego'

        class Generator:
            def generate(self, input_ids, **kwargs):
                return torch.cat([input_ids, torch.ones_like(input_ids)], dim=1)

        with tempfile.TemporaryDirectory() as temp:
            with patch('zad3.ROOT', Path(temp)), patch('zad3.DEVICE', 'cpu'):
                variants = generate_variants(['Nie polecam.'], [0], 2, Tokenizer(), Generator())
        self.assertEqual(variants, ['Nie polecam. to samo', 'Nie polecam. coś innego'])

    def test_morphological_features_allow_overlapping_values(self):
        self.assertTrue(compatible_tags('subst:sg:gen:m3', 'subst:sg:gen.loc:m3'))
        self.assertFalse(compatible_tags('subst:sg:gen:m3', 'subst:sg:inst:m3'))
        self.assertFalse(compatible_tags('subst:sg:gen:m3', 'adj:sg:gen:m3:pos'))
        self.assertFalse(compatible_tags('subst:sg:nom.acc:m3', 'subst:sg:nom:m3'))
        self.assertIn('koniec', SENTIMENT)

    def test_protects_negation_and_never_fakes_a_variant(self):
        try:
            import morfeusz2
        except ImportError:
            self.skipTest('Morfeusz nie jest zainstalowany')
        class Vectors:
            def __contains__(self, key):
                return False
        variants, eligible = word2vec_variants(['Nie polecam.'], [0], Vectors(), 1, random.Random(42))
        self.assertEqual((variants, eligible), ([], []))

    def test_ambiguous_verb_and_time_units_are_not_replaced(self):
        try:
            import morfeusz2
        except ImportError:
            self.skipTest('Morfeusz nie jest zainstalowany')
        class Vectors:
            def __contains__(self, key):
                return True
            def most_similar(self, key, topn):
                return [('intelekt', .99), ('sekunda', .99)]
        variants, eligible = word2vec_variants(['Nie rozumie.', '5 minut'], [0, 0],
                                                Vectors(), 1, random.Random(42))
        self.assertEqual((variants, eligible), ([], []))

    def test_real_morfeusz_ambiguous_case(self):
        try:
            import morfeusz2
        except ImportError:
            self.skipTest('Morfeusz nie jest zainstalowany')
        morph = morfeusz2.Morfeusz()
        source = [item[2][2] for item in morph.analyse('hotelu')]
        target = [item[2][2] for item in morph.analyse('pensjonatu')]
        self.assertTrue(any(compatible_tags(a, b) for a in source for b in target))
        self.assertFalse(all(any(compatible_tags(a, b) for b in target) for a in source))



if __name__ == '__main__':
    unittest.main()
