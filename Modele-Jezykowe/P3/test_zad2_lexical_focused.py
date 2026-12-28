import unittest
import numpy as np
from zad2_lexical_experiment import matrices


class LexicalPreprocessingTests(unittest.TestCase):
    def test_validation_only_word_is_not_learned(self):
        texts = ['dobry wspolny', 'zly wspolny', 'walidacjajedyna']
        dense = np.array([[1., 2., 3.], [2., 3., 4.], [3., 4., 5.]])
        train, validation = matrices(texts, dense, np.array([0, 1]), np.array([2]), 'word', 2.)
        self.assertEqual(train.shape[1], 4)
        self.assertEqual(validation[:, 3:].nnz, 0)

    def test_scaling_fits_training_examples_only(self):
        texts = ['wspolny film', 'wspolny film', 'wspolny film']
        dense = np.array([[0., 0., 0.], [2., 2., 2.], [101., 101., 101.]])
        _, validation = matrices(texts, dense, np.array([0, 1]), np.array([2]), 'word', 2.)
        np.testing.assert_allclose(validation.toarray()[0, :3], [100., 200., 200.])


if __name__ == '__main__':
    unittest.main()
