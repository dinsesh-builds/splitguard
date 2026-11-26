# SplitGuard

![CI](https://github.com/dinsesh-builds/splitguard/actions/workflows/ci.yml/badge.svg) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Find data leakage before it inflates your accuracy.

SplitGuard makes a stratified train/test split, standardises the features, then checks whether each test row has a near duplicate in the training set. It is a detector, not a fix. It will not choose a better split for you.

## Why this exists

While training an ASL fingerspelling classifier, we found that our evaluation was too optimistic. Frames from the same capture burst were almost identical, and augmentation before the split put near copies on both sides.

Running SplitGuard on the raw dataset, with no augmentation at all, gave this:

```
Train / test: 8619 / 2155
Near duplicates in test: 416 (19.3%)
Verdict: LEAK
```

We moved augmentation to after the split. The 19.3 percent figure is a property of the collected data, not of augmentation, and that is the point: a plain stratified split is not always enough.

## Install

```bash
pip install -e .
```

Or run it directly from the source folder:

```bash
python -m splitguard.cli data.pickle
```

## Use it

```python
from splitguard import check

report = check(X, y)
print(report["verdict"], report["leaked"], report["ratio"])
```

From the command line:

```bash
splitguard data.pickle
splitguard notes.csv --threshold 0.02
```

Input formats:

- `.pickle` or `.pkl` with a dictionary containing `data` and `labels`.
- `.csv` with numeric features and the label in the last column.

The command exits with status 1 when leakage is detected, so it can be used in CI.

## What the report means

| Field | Meaning |
| --- | --- |
| `train_size`, `test_size` | Sizes of the split |
| `leaked` | Test rows with a near duplicate in train |
| `ratio` | Fraction of test rows affected |
| `threshold` | Standardised Euclidean distance cutoff, default 0.05 |
| `verdict` | `LEAK` if any row is affected, else `CLEAN` |
| `examples` | First ten affected test row indexes |

Lower the threshold for stricter checking. Raise it if you get false positives from naturally similar samples.

## Limits

- Detection is nearest neighbour distance on standardised features. It is a heuristic, not proof of leakage.
- Complexity is roughly linear in test size times train size. Use it on datasets up to a few tens of thousands of rows.
- It does not detect label leakage through metadata, filenames or duplicate source documents.
- It does not replace grouped splitting. If samples come from the same session, user or capture burst, group them explicitly.
- The default threshold was chosen for landmark style feature vectors. Calibrate it for your domain.

## Run the tests

```bash
python -m unittest discover -s tests
```

## Related

- [asl-sign-language](https://github.com/dinsesh-builds/asl-sign-language), the project this tool came from.

## License

MIT. See [LICENSE](LICENSE).
