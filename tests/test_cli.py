import io
import json
import pickle
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from splitguard.cli import load, main


class CliTests(unittest.TestCase):
    def test_csv_with_bom_and_header(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            path.write_text("\ufefff1,f2,label\n1.0,2.0,a\n3.0,4.0,b\n", encoding="utf-8")
            X, y = load(str(path))
            self.assertEqual(X.shape, (2, 2))
            self.assertEqual(list(y), ["a", "b"])

    def test_csv_rejects_bad_numeric_row(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("f1,f2,label\n1.0,2.0,a\noops,4.0,b\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Bad CSV row 3"):
                load(str(path))

    def test_csv_rejects_ragged_row(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ragged.csv"
            path.write_text("f1,f2,label\n1.0,2.0,a\n3.0,b\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected 2 feature columns"):
                load(str(path))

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

    def test_pickle_missing_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.pickle"
            with open(path, "wb") as handle:
                pickle.dump({"wrong": [1]}, handle)
            with self.assertRaisesRegex(ValueError, "data' and 'labels"):
                load(str(path), allow_pickle=True)

    def _write_clean_csv(self, folder):
        path = Path(folder) / "clean.csv"
        rows = ["f1,label"]
        for i in range(20):
            rows.append(f"{i * 1000}.0,{'a' if i % 2 == 0 else 'b'}")
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")
        return path

    def test_cli_json_clean_exit_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._write_clean_csv(folder)
            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main([str(path), "--json"])
            self.assertEqual(code, 0)
            report = json.loads(out.getvalue())
            self.assertEqual(report["verdict"], "CLEAN")
            self.assertEqual(err.getvalue(), "")

    def test_cli_explain_shows_matches(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "leaky.csv"
            rows = ["f1,f2,label"]
            for i in range(20):
                rows.append(f"{i}.0,{i}.0,a")
            for i in range(5):
                rows.append(f"{i}.01,{i}.01,a")
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(path), "--explain", "--threshold", "0.05"])
            text = out.getvalue()
            self.assertEqual(code, 1)
            self.assertIn("Verdict: LEAK", text)
            self.assertIn("Closest training row for each flagged test row:", text)

    def test_python_m_splitguard_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._write_clean_csv(folder)
            result = subprocess.run(
                [sys.executable, "-m", "splitguard", str(path), "--json"],
                cwd=str(Path(__file__).resolve().parents[1]),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0)
            report = json.loads(result.stdout)
            self.assertEqual(report["verdict"], "CLEAN")


if __name__ == "__main__":
    unittest.main()
