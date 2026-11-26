# Changelog

## v0.1.0

First version.

- `check(X, y)` tells you if test rows have a near copy in train.
- A command line tool for pickle and CSV files. It exits 1 on a leak.
- Three tests. One for an injected leak, one for clean data, one for a CSV with a BOM and a header.
- The README has the real number from my ASL data, not a made up one.

The CSV loader crashed on a BOM during my own run. That is fixed here.
