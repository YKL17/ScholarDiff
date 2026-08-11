# ScholarDiff

> **See what AI changed in your paper — beyond words.**

ScholarDiff is a local-first linter for academic revisions. It compares an original draft with an AI-assisted revision and flags changes that may alter the scholarly meaning of the text: numbers, percent vs. percentage points, p-values, statistical significance, causal language, hedging, citations, negation, and limitations.

It does **not** decide whether a revision is correct. It tells you where to look.

## Why ScholarDiff?

Ordinary text diff tools show that words changed. Academic writers often need to know whether the *claim* changed.

```text
Original
"The estimate is positive but not statistically significant (p = 0.084)."

AI revision
"The treatment has a significant positive effect (p = 0.041)."

ScholarDiff
HIGH SD201  Statistical significance was reversed
HIGH SD203  p-value expression changed
```

## What v0.1 checks

| Code | Check | Severity |
|---|---|---|
| `SD101` | Numerical content changed | High |
| `SD102` | Percent ↔ percentage-point unit changed | High |
| `SD201` | Statistical significance reversed | High |
| `SD202` | Significance claim added | Medium |
| `SD203` | p-value expression changed | High |
| `SD301` | Associational wording strengthened to causal language | High |
| `SD302` | Hedging language removed | Medium |
| `SD303` | Negation may have been removed | High |
| `SD401` | Citation removed | Medium |
| `SD501` | Limitation/caution language disappeared | Medium |

## Quick start

ScholarDiff requires Python 3.10+ and has no runtime dependencies in v0.1.

```bash
python -m pip install -e .
scholardiff examples/original.tex examples/revised.tex \
  --html scholardiff-report.html \
  --markdown scholardiff-report.md \
  --json scholardiff-report.json
```

Or run directly from the repository:

```bash
PYTHONPATH=src python -m scholardiff examples/original.tex examples/revised.tex --html report.html
```

## Demo

The files in `examples/` intentionally contain risky AI revisions. Running ScholarDiff on them produces a report with changes such as:

- `8.1 percent` → `8.1 percentage points`
- `not statistically significant` → `statistically significant`
- `p = 0.084` → `p = 0.041`
- `associated with` → `causes`
- a citation being removed
- `N = 2,252` → `N = 2,591`
- limitation language disappearing

A generated HTML example is included at [`docs/demo-report.html`](docs/demo-report.html).

## Local-first by design

ScholarDiff v0.1 runs entirely on your machine. Your manuscript does not need to be uploaded to a third-party service.

This matters for unpublished research, restricted projects, referee reports, and drafts that authors may not want to send to an external model.

## Supported input

v0.1 is intentionally small and predictable:

- `.txt`
- `.md`
- `.tex`

The current parser is rule-based. LaTeX support focuses on prose and common citation commands rather than full TeX compilation.

## CI / pre-merge use

You can fail a command when a high-severity finding is detected:

```bash
scholardiff original.tex revised.tex --fail-on high
```

Exit code `2` indicates that the selected threshold was reached.

## Roadmap

### v0.2
- better sentence alignment across paragraph rewrites
- tracked-change style HTML view
- stronger citation parsing
- confidence scores and suppressions
- configuration file for field-specific terminology

### v0.3
- optional semantic matching model
- distinguish causal wording that is justified by experimental/IV/RD context
- section-aware checks for abstract, results, discussion, and limitations
- DOCX support

### v0.4
- VS Code extension
- GitHub Action
- pre-commit integration
- batch comparison for paper revision history

## Philosophy

ScholarDiff should be conservative. The goal is not to replace author judgment or peer review. The goal is to surface edits that deserve a second look.

Deterministic checks remain useful even if optional language-model features are added later: numbers, p-values, citations, and units should not depend on a model's opinion.

## Contributing

Bug reports, false positives, new academic-writing checks, and example revisions are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](LICENSE).
