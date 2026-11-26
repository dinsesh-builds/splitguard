import pickle
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from splitguard.cli import load


class CliTests(unittest.TestCase):
    def test_csv_with_bom_and_header(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            path.write_text("\ufefff1,f2,label\n1.0,2.0,a\n3.0,4.0,b\n", encoding="utf-8")
            X, y = load(str(path))
            self.assertEqual(X.shape, (2, 2))
            self.assertEqual(list(y), ["a", "b"])

    def test_pickle_needs_permission(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.pickle"
            with open(path, "wb") as handle:
                pickle.dump({"data": [[1.0]], "labels": ["a"]}, handle)
            with self.assertRaises(ValueError):
                load(str(path))
            X, y = load(str(path), allow_pickle=True)
            self.assertEqual(X.shape, (1, 1))
            self.assertEqual(list(y), ["a"])


if __name__ == "__main__":
    unittest.main()
