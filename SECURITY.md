# Security

## The pickle problem

Python `pickle` can execute code while loading a file. A pickle from someone you do not trust can run something on your machine.

SplitGuard refuses pickle files by default. You must pass `--allow-pickle` yourself:

```
splitguard data.pickle --allow-pickle
```

Use CSV when you can. CSV here only reads numbers and labels.

## Other choices

- No network calls. The tool reads files and prints text.
- No secrets, tokens or environment values are read.
- Inputs are validated before the check runs. Bad files exit 2 with a short message.
- The JSON output contains only feature indexes, distances and labels from your own data.

## If you find a problem

Report it privately through GitHub's security reporting or message the repository owner. Please do not paste real data into a public issue.
