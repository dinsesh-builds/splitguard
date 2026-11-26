# Contributing

Issues and patches are welcome.

## Before you open an issue

Include the input format, approximate number of rows, the threshold used and the report you got. If you think the verdict is wrong, include a small example dataset.

## Development

```bash
python -m venv .venv
pip install -e .
python -m unittest discover -s tests
```

## Changes

Keep the tool a detector, not a splitting library. Add a test for any change to the distance logic. Add a line to `CHANGELOG.md` under Unreleased.
