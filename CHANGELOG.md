# Changelog

## v0.1.0

First version.

- `check(X, y)` tells you if test rows have a near copy in train.
- A command line tool for CSV files. Pickle needs `--allow-pickle` on purpose.
- `--explain` shows which train row each test row matched.
- `--json` prints the full report for CI or scripts.
- Five tests. A leak, a clean set, a CSV with a BOM and a header, the pickle gate, and a check that the scaler fits on train only.
- An example CSV with known duplicates and a case study from the ASL dataset.
- A small benchmark script and measured timings in the README.

The CSV loader crashed on a BOM during my own run. That is fixed here.
