import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from splitguard import check


class SplitGuardTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
