# Contributing to ScholarDiff

Thanks for helping make academic revision safer and easier to review.

## Good first contributions

- report a false positive or false negative with a minimal text pair
- add a test for a discipline-specific wording change
- improve LaTeX citation handling
- improve sentence alignment without making the tool opaque
- improve documentation and demo examples

## Development setup

```bash
python -m pip install -e .
python -m pip install pytest
pytest -q
```

## Adding a check

1. Add the rule to `src/scholardiff/checks.py`.
2. Give it a stable `SDxxx` code.
3. Add at least one focused test.
4. Update the checks table in `README.md`.
5. Prefer warnings over silent rewriting. ScholarDiff should not edit the author's manuscript.

## Pull requests

Keep PRs focused. Explain the academic failure mode the change catches and include before/after examples when possible.
