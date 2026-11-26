import argparse
import csv
import json
import pickle
import sys
from pathlib import Path

import numpy as np

from .check import check


def load(path, allow_pickle=False):
    suffix = Path(path).suffix.lower()
    if suffix in (".pickle", ".pkl"):
        if not allow_pickle:
            raise ValueError(
                "Pickle files can run code when opened. Use CSV, or pass --allow-pickle if you trust this file."
            )
        with open(path, "rb") as handle:
            data = pickle.load(handle)
        return np.asarray(data["data"]), np.asarray(data["labels"])
    if suffix == ".csv":
        features = []
        labels = []
        with open(path, newline="", encoding="utf-8-sig") as handle:
            for row in csv.reader(handle):
                if not row:
                    continue
                try:
                    features.append([float(v) for v in row[:-1]])
                except ValueError:
                    continue
                labels.append(row[-1])
        return np.asarray(features), np.asarray(labels)
    raise ValueError("Use a .pickle, .pkl or .csv file")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find data leakage before it inflates your accuracy")
    parser.add_argument("path", help="CSV file, or pickle with data and labels")
    parser.add_argument("--threshold", type=float, default=0.05, help="standardised distance threshold")
    parser.add_argument("--allow-pickle", action="store_true", help="open pickle files you trust")
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    parser.add_argument("--explain", action="store_true", help="show which train row each test row matched")
    args = parser.parse_args(argv)

    try:
        X, y = load(args.path, allow_pickle=args.allow_pickle)
        report = check(X, y, threshold=args.threshold)
    except (ValueError, KeyError, OSError) as exc:
        print("Error: " + str(exc), file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report))
        return 1 if report["verdict"] == "LEAK" else 0

    print("SplitGuard report")
    print("Source: " + args.path)
    print("Train / test: {train_size} / {test_size}".format(**report))
    print("Near duplicates in test: {} ({:.1%})".format(report["leaked"], report["ratio"]))
    print("Threshold: {threshold}".format(**report))
    print("Verdict: " + report["verdict"])
    if args.explain:
        print("Closest training row for each flagged test row:")
        for match in report["matches"]:
            print(
                "  test {test_row} matches train {train_row}, distance {distance:.4f}, label {label}".format(**match)
            )
    elif report["examples"]:
        print("Example test rows: " + ", ".join(str(i) for i in report["examples"]))
    print("This checks for near duplicates. It does not fix the split.")

    return 1 if report["verdict"] == "LEAK" else 0


if __name__ == "__main__":
    sys.exit(main())
