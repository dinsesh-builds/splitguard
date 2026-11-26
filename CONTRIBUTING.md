# Contributing

Send issues or patches. That is enough.

## If something looks wrong

Tell me the file format, roughly how many rows you have, the threshold you used, and what the report printed. If you think the verdict is wrong, a few example rows help a lot. Do not upload private data.

## Working on it

```bash
python -m venv .venv
pip install -e .
python -m unittest discover -s tests
```

## Two rules I try to keep

Keep this a checker. Do not turn it into a splitting library.

If you change the distance logic, add a test that fails without your change. Add a line to the changelog too.
