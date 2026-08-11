import re
from difflib import SequenceMatcher
from .models import Finding
from .parser import Sentence

NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:%|\s+percentage\s+points?)?", re.I)
P_RE = re.compile(r"p\s*(?:=|<|>|≤|≥)\s*(?:\d+(?:\.\d+)?|\.\d+)", re.I)
CITE_RE = re.compile(r"\\cite\w*\{[^}]+\}|\([A-Z][A-Za-z-]+(?:\s+et al\.)?,?\s*\d{4}[a-z]?\)")

HEDGES = {
    "may", "might", "could", "suggest", "suggests", "suggested", "appears", "appear",
    "approximately", "about", "roughly", "potentially", "possibly", "consistent with"
}
CAUSAL = {
    "cause", "causes", "caused", "causal", "effect", "effects", "impact", "impacts",
    "leads to", "led to", "results in", "resulted in", "drives", "increases", "decreases"
}
ASSOCIATIONAL = {
    "associated with", "association", "correlated with", "correlation", "related to", "relationship"
}
SIGNIFICANT_POS = {"statistically significant", "significant", "significantly"}
SIGNIFICANT_NEG = {"not statistically significant", "statistically insignificant", "insignificant", "not significant"}
LIMITATION_MARKERS = {
    "limitation", "limitations", "cannot rule out", "should be interpreted", "caution",
    "may not generalize", "not necessarily causal", "does not establish causality"
}


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower()).strip()


def _similarity(a: str, b: str) -> float:
    # Remove numbers so numerical edits do not prevent sentence pairing.
    aa = NUMBER_RE.sub("<num>", _clean(a))
    bb = NUMBER_RE.sub("<num>", _clean(b))
    return SequenceMatcher(None, aa, bb).ratio()


def align_sentences(original: list[Sentence], revised: list[Sentence]) -> list[tuple[Sentence, Sentence, float]]:
    pairs = []
    used = set()
    for o in original:
        best = None
        best_score = 0.0
        for i, r in enumerate(revised):
            if i in used:
                continue
            score = _similarity(o.text, r.text)
            if score > best_score:
                best_score = score
                best = (i, r)
        if best and best_score >= 0.42:
            used.add(best[0])
            pairs.append((o, best[1], best_score))
    return pairs


def extract_numbers(text: str) -> list[str]:
    return [m.group(0).strip() for m in NUMBER_RE.finditer(text)]


def _num_signature(value: str):
    raw = value.lower().replace(",", "").strip()
    unit = "plain"
    if "%" in raw:
        unit = "percent"
        raw = raw.replace("%", "")
    elif "percentage point" in raw:
        unit = "pp"
        raw = re.sub(r"\s+percentage\s+points?", "", raw)
    try:
        return (round(float(raw), 10), unit)
    except ValueError:
        return (raw, unit)


def _contains_any(text: str, phrases: set[str]) -> bool:
    t = _clean(text)
    return any(p in t for p in phrases)


def run_checks(original: list[Sentence], revised: list[Sentence]) -> list[Finding]:
    findings: list[Finding] = []
    pairs = align_sentences(original, revised)

    for o, r, score in pairs:
        ot, rt = _clean(o.text), _clean(r.text)

        # SD101: numerical drift
        onums = [_num_signature(x) for x in extract_numbers(o.text)]
        rnums = [_num_signature(x) for x in extract_numbers(r.text)]
        if onums != rnums and (onums or rnums):
            findings.append(Finding(
                "SD101", "high", "Numerical content changed",
                f"Matched sentences contain different numbers or units (similarity {score:.2f}).",
                o.text, r.text, o.line, r.line
            ))

        # SD102: percent vs percentage-point unit change, even if number is the same.
        if any(u in {"percent", "pp"} for _, u in onums + rnums):
            if [u for _, u in onums] != [u for _, u in rnums]:
                findings.append(Finding(
                    "SD102", "high", "Percent / percentage-point meaning changed",
                    "A percent expression changed to percentage points (or vice versa). These are not interchangeable.",
                    o.text, r.text, o.line, r.line
                ))

        # SD201: significance reversed or strengthened.
        o_pos, r_pos = _contains_any(ot, SIGNIFICANT_POS), _contains_any(rt, SIGNIFICANT_POS)
        o_neg, r_neg = _contains_any(ot, SIGNIFICANT_NEG), _contains_any(rt, SIGNIFICANT_NEG)
        if o_neg and r_pos and not r_neg:
            findings.append(Finding(
                "SD201", "high", "Statistical significance was reversed",
                "The original describes a result as insignificant, while the revision describes it as significant.",
                o.text, r.text, o.line, r.line
            ))
        elif (not o_pos and not o_neg) and r_pos:
            findings.append(Finding(
                "SD202", "medium", "Significance claim was added",
                "The revision adds a statistical-significance claim that is not present in the original sentence.",
                o.text, r.text, o.line, r.line
            ))

        # SD203: p-value changed.
        op, rp = P_RE.findall(o.text), P_RE.findall(r.text)
        if op != rp and (op or rp):
            findings.append(Finding(
                "SD203", "high", "p-value expression changed",
                f"Original p-value expression(s): {op or 'none'}; revised: {rp or 'none'}.",
                o.text, r.text, o.line, r.line
            ))

        # SD301: association -> causal language.
        if _contains_any(ot, ASSOCIATIONAL) and _contains_any(rt, CAUSAL):
            findings.append(Finding(
                "SD301", "high", "Causal interpretation strengthened",
                "Associational wording in the original was replaced with language that can imply causality.",
                o.text, r.text, o.line, r.line
            ))

        # SD302: hedge removed.
        o_hedges = sorted(p for p in HEDGES if p in ot)
        r_hedges = sorted(p for p in HEDGES if p in rt)
        removed = [p for p in o_hedges if p not in r_hedges]
        if removed:
            findings.append(Finding(
                "SD302", "medium", "Hedging language removed",
                "The revision removes cautionary wording: " + ", ".join(removed) + ".",
                o.text, r.text, o.line, r.line
            ))

        # SD303: negation disappearance.
        o_negation = bool(re.search(r"\b(?:not|no|never|cannot|can't|does not|did not)\b", ot))
        r_negation = bool(re.search(r"\b(?:not|no|never|cannot|can't|does not|did not)\b", rt))
        if o_negation and not r_negation and score >= 0.5:
            findings.append(Finding(
                "SD303", "high", "Negation may have been removed",
                "A negation appears in the original matched sentence but not in the revision.",
                o.text, r.text, o.line, r.line
            ))

        # SD401: citation removed.
        ocites, rcites = CITE_RE.findall(o.text), CITE_RE.findall(r.text)
        if len(rcites) < len(ocites):
            findings.append(Finding(
                "SD401", "medium", "Citation removed",
                f"The matched sentence contains fewer citations after revision ({len(ocites)} → {len(rcites)}).",
                o.text, r.text, o.line, r.line
            ))

    # Document-level limitation marker removal.
    orig_all = _clean(" ".join(s.text for s in original))
    rev_all = _clean(" ".join(s.text for s in revised))
    removed_limits = sorted(p for p in LIMITATION_MARKERS if p in orig_all and p not in rev_all)
    if removed_limits:
        findings.append(Finding(
            "SD501", "medium", "Limitation language disappeared",
            "The revision no longer contains one or more caution/limitation markers: " + ", ".join(removed_limits) + "."
        ))

    # Document-level citation count catches citations in sentences that were deleted
    # entirely and therefore cannot be sentence-aligned.
    orig_cites = CITE_RE.findall(" ".join(s.text for s in original))
    rev_cites = CITE_RE.findall(" ".join(s.text for s in revised))
    if len(rev_cites) < len(orig_cites):
        findings.append(Finding(
            "SD401", "medium", "Citation count decreased",
            f"The revision contains fewer recognizable citations overall ({len(orig_cites)} → {len(rev_cites)})."
        ))

    return _dedupe(findings)


def _dedupe(findings: list[Finding]) -> list[Finding]:
    seen = set()
    out = []
    for f in findings:
        key = (f.code, f.original_line, f.revised_line, f.title)
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out
