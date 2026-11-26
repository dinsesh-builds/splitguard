# SplitGuard

![CI](https://github.com/dinsesh-builds/splitguard/actions/workflows/ci.yml/badge.svg) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

I made this because my own model score was lying to me.

SplitGuard checks one thing. Are the rows you kept for testing almost copies of rows the model trained on? If yes, it prints `LEAK`. If no, it prints `CLEAN`.

It does not fix your split. It only tells you that the split is bad.

## Try it in ten seconds

```bash
pip install -e .
splitguard examples/leaky.csv --explain
```

The example file is in this repo. It has 220 rows and 20 duplicate pairs. The tool finds 7 of them.

## How I found the problem

I was training a classifier for ASL fingerspelling. I added small noise to my images to make more training samples. Then I split the data into train and test.

That order was wrong. A noisy copy could land in train while its original sat in test. The model had already seen the test image, just with a bit of noise.

I moved the split before the augmentation. Then I checked the raw data anyway, with no augmentation at all.

It found 416 test rows out of 2155 with a near copy in train. That is 19.3 percent.

The full story is in [docs/CASE-STUDY.md](docs/CASE-STUDY.md).

## Run it on your data

```bash
splitguard data.csv
splitguard data.csv --threshold 0.01
splitguard data.csv --explain
splitguard data.csv --json
```

CSV files need the label in the last column. A header row is fine. A UTF-8 BOM is fine too, because that crashed the first version and I fixed it.

Pickle files need an extra flag:

```bash
splitguard data.pickle --allow-pickle
```

I added that on purpose. Python pickle can run code when it opens a file. I do not want a tool that quietly opens any pickle you point at it. See [SECURITY.md](SECURITY.md).

From Python:

```python
from splitguard import check

report = check(X, y)
print(report["verdict"], report["leaked"], report["ratio"])
```

The command exits 1 on a leak, 0 when clean, and 2 on a bad input. I use that in CI.

## What you get back

| Field | Meaning |
| --- | --- |
| `train_size`, `test_size` | How many rows went into each set |
| `leaked` | Test rows with a near copy in train |
| `ratio` | That count as a fraction |
| `threshold` | Distance cutoff, default 0.05 |
| `verdict` | `LEAK` or `CLEAN` |
| `examples` | First ten row numbers that were flagged |
| `matches` | Test row, closest train row, distance and label |

`--explain` prints the matches in plain text. `--json` prints the whole report for other tools to read.

## Speed

I ran `benchmarks/bench.py` on this machine with 8 feature columns:

| Rows | Seconds |
| --- | --- |
| 1000 | 0.009 |
| 5000 | 0.055 |
| 10000 | 0.133 |

Your machine will differ. The check compares each test row to each train row, so it grows fast on big data.

## Where it falls short

This is distance between feature rows. It is a check, not proof.

It does not replace grouped splitting. If your rows come from the same person, the same session or the same camera burst, group them yourself.

It will not catch label leaks in filenames or metadata.

The default threshold worked for my landmark features. On a tiny two column CSV it flagged two clean rows. At 0.01 it went quiet. So yes, you need to tune it for your data.

## Check it yourself

```bash
python -m unittest discover -s tests
python benchmarks/bench.py
```

There are four tests. One catches an injected leak. One keeps clean data clean. One covers a CSV with a BOM and a header. One makes sure pickle needs permission.

## What it is not

It is not a replacement for a held out set. It is not a metric. It does not make a bad dataset good.

If it says `LEAK`, go look at your split.

## License

MIT. See [LICENSE](LICENSE).
