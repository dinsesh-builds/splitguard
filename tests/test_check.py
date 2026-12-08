import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from splitguard import check
from splitguard.check import split_and_scale


class SplitGuardTests(unittest.TestCase):
    def test_scaler_is_fitted_on_train_only(self):
        rng = np.random.default_rng(19)
        X = rng.normal(loc=5.0, size=(120, 4))
        y = np.array(["a"] * 60 + ["b"] * 60)
        train_x, test_x, test_y = split_and_scale(X, y)
        self.assertTrue(np.allclose(train_x.mean(axis=0), 0))
        self.assertEqual(len(test_x), len(test_y))

    def test_detects_injected_duplicates(self):
        rng = np.random.default_rng(7)
        clean = rng.normal(size=(60, 8))
        labels = np.array(["a"] * 30 + ["b"] * 30)
        duplicated = np.vstack([clean, clean[:12] + rng.normal(scale=0.001, size=(12, 8))])
        duplicated_labels = np.concatenate([labels, labels[:12]])
        report = check(duplicated, duplicated_labels)
        self.assertEqual(report["verdict"], "LEAK")
        self.assertGreater(report["leaked"], 0)
        self.assertIn("train_row", report["matches"][0])
        self.assertGreaterEqual(report["matches"][0]["distance"], 0)

    def test_clean_data_is_not_flagged(self):
        rng = np.random.default_rng(11)
        X = rng.normal(size=(80, 6))
        y = np.array(["a"] * 40 + ["b"] * 40)
        report = check(X, y)
        self.assertEqual(report["verdict"], "CLEAN")

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            check(np.array([[1.0], [2.0]]), np.array([1]))

    def test_rejects_bad_threshold_and_test_size(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(20, 2))
        y = np.array(["a"] * 10 + ["b"] * 10)
        with self.assertRaises(ValueError):
            check(X, y, threshold=-0.1)
        with self.assertRaises(ValueError):
            check(X, y, test_size=0)
        with self.assertRaises(ValueError):
            check(X, y, test_size=1)


if __name__ == "__main__":
    unittest.main()
