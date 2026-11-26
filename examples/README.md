# Example data

`leaky.csv` has 220 rows, 5 numeric features and a label in the last column. The first 200 rows are random. The last 20 are near copies of rows from the first 100.

Run:

```
splitguard examples/leaky.csv --explain
```

Expected shape of the output:

```
Train / test: 176 / 44
Near duplicates in test: 7 (15.9%)
Verdict: LEAK
```

The exact rows can change if you use a different seed or split size. That is fine.
