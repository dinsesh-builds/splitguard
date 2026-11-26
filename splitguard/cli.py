import argparse
import csv
import pickle
import sys
from pathlib import Path

import numpy as np

from .check import check


def load(path):
    suffix = Path(path).suffix.lower()
    if suffix in (".pickle", ".pkl"):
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
    parser.add_argument("path", help="pickle with data and labels, or CSV with label in last column")
    parser.add_argument("--threshold", type=float, default=0.05, help="standardised distance threshold")
    args = parser.parse_args(argv)

    X, y = load(args.path)
    report = check(X, y, threshold=args.threshold)

    print("SplitGuard report")
    print("Source: " + args.path)
    print("Train / test: {train_size} / {test_size}".format(**report))
    print("Near duplicates in test: {} ({:.1%})".format(report["leaked"], report["ratio"]))
    print("Threshold: {threshold}".format(**report))
    print("Verdict: " + report["verdict"])
    if report["examples"]:
        print("Example test rows: " + ", ".join(str(i) for i in report["examples"]))
    print("This checks for near duplicates. It does not fix the split.")

    return 1 if report["verdict"] == "LEAK" else 0


if __name__ == "__main__":
    sys.exit(main())
