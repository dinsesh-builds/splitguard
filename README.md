# SplitGuard

![CI](https://github.com/dinsesh-builds/splitguard/actions/workflows/ci.yml/badge.svg) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

I made this because my own model score was lying to me.

SplitGuard checks one thing. Are the rows you kept for testing almost copies of rows the model trained on? If yes, it prints `LEAK`. If no, it prints `CLEAN`.

It does not fix your split. It only tells you that the split is bad.

## How I found the problem

I was training a classifier for ASL fingerspelling. I added small noise to my images to make more training samples. Then I split the data into train and test.

That order was wrong. A noisy copy could land in train while its original sat in test. The model had already seen the test image, just with a bit of noise.

I moved the split before the augmentation. Then I checked the raw data anyway, with no augmentation at all.

It found 416 test rows out of 2155 with a near copy in train. That is 19.3 percent.

I measured that on my own `data.pickle`. I did not guess it.

## Install

```bash
pip install -e .
```

You can also run it straight from the folder:

```bash
python -m splitguard.cli data.pickle
```

## Run it

```bash
splitguard data.pickle
splitguard notes.csv --threshold 0.01
```

From Python:

```python
from splitguard import check

report = check(X, y)
print(report["verdict"], report["leaked"], report["ratio"])
```

Pickle files need a dictionary with `data` and `labels`. CSV files need the label in the last column. A header row is fine.

The command exits 1 on a leak and 0 when clean. I use that in CI.

## What you get back

| Field | Meaning |
| --- | --- |
| `train_size`, `test_size` | How many rows went into each set |
| `leaked` | Test rows with a near copy in train |
| `ratio` | That count as a fraction |
| `threshold` | Distance cutoff, default 0.05 |
| `verdict` | `LEAK` or `CLEAN` |
| `examples` | First ten row numbers that were flagged |

## Where it falls short

This is distance between feature rows. It is a check, not proof.

It does not replace grouped splitting. If your rows come from the same person, the same session or the same camera burst, group them yourself.

It will not catch label leaks in filenames or metadata.

It compares every test row to every train row, so big datasets get slow.

The default threshold worked for my landmark features. On a tiny two column CSV it flagged two clean rows. I lowered the threshold to 0.01 and it went quiet. So yes, you need to tune it for your data.

I found that out by running it on a toy CSV. That bug is fixed in `tests/test_cli.py`.

## Check it yourself

```bash
python -m unittest discover -s tests
```

There are three tests. One catches an injected leak. One makes sure clean data stays clean. One checks a CSV with a BOM and a header, because that crashed the first version.

## What it is not

It is not a replacement for a held out set. It is not a metric. It does not make a bad dataset good.

If it says `LEAK`, go look at your split.

## Related

[asl-sign-language](https://github.com/dinsesh-builds/asl-sign-language) is the project this came from.

## License

MIT. See [LICENSE](LICENSE).
