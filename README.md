# pr-readiness-copilot

A zero-dependency Python CLI that scores open pull requests (`Ready`, `Needs Work`, `Stale`), flags blockers, and drafts a changelog from merged PRs.

## Quickstart

Run the sample PR report:

```sh

python copilot.py sample_prs.json --out report.md
```
Run it in strict mode to flag diffs over 15 files:
```sh
python copilot.py sample_prs.json --out report.md --strict
```

## Tests
Run the standard-library test suite with:
```sh
python -m unittest
```
