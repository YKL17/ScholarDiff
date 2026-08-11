from scholardiff.parser import split_sentences
from scholardiff.checks import run_checks


def codes(original, revised):
    findings = run_checks(split_sentences(original), split_sentences(revised))
    return {f.code for f in findings}


def test_detects_significance_reversal_and_pvalue_change():
    c = codes(
        "The estimate is not statistically significant (p = 0.084).",
        "The estimate is statistically significant (p = 0.041).",
    )
    assert "SD201" in c
    assert "SD203" in c


def test_detects_causal_strengthening():
    c = codes(
        "Treatment is associated with higher employment.",
        "Treatment increases employment.",
    )
    assert "SD301" in c


def test_detects_percent_vs_percentage_points():
    c = codes(
        "The outcome increased by 8.1 percent.",
        "The outcome increased by 8.1 percentage points.",
    )
    assert "SD102" in c


def test_detects_citation_removal():
    c = codes(
        r"Prior work finds similar results \citep{smith2024}.",
        "Prior work finds similar results.",
    )
    assert "SD401" in c


def test_detects_limitation_language_removal():
    c = codes(
        "This limitation means the estimate does not establish causality.",
        "The estimate is informative.",
    )
    assert "SD501" in c
