import argparse
import sys
from pathlib import Path
from .parser import read_text, split_sentences
from .checks import run_checks
from .report import write_html, write_json, write_markdown, summary


def build_parser():
    p = argparse.ArgumentParser(
        prog="scholardiff",
        description="Detect academic meaning drift between an original draft and an AI-assisted revision.",
    )
    p.add_argument("original", help="Original .txt, .md, or .tex file")
    p.add_argument("revised", help="Revised .txt, .md, or .tex file")
    p.add_argument("--html", metavar="PATH", help="Write an HTML report")
    p.add_argument("--markdown", metavar="PATH", help="Write a Markdown report")
    p.add_argument("--json", metavar="PATH", help="Write a JSON report")
    p.add_argument("--fail-on", choices=["high", "medium", "never"], default="never",
                   help="Exit non-zero when findings reach this severity")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    original_text = read_text(args.original)
    revised_text = read_text(args.revised)
    findings = run_checks(split_sentences(original_text), split_sentences(revised_text))
    s = summary(findings)

    print(f"ScholarDiff: {s['high']} high, {s['medium']} medium, {s['low']} low warning(s)")
    for f in findings:
        where = f" original:{f.original_line} revised:{f.revised_line}" if f.original_line or f.revised_line else ""
        print(f"[{f.severity.upper():6}] {f.code} {f.title}{where}")

    if args.html:
        write_html(args.html, findings, Path(args.original).name, Path(args.revised).name)
    if args.markdown:
        write_markdown(args.markdown, findings)
    if args.json:
        write_json(args.json, findings)

    if args.fail_on == "high" and s["high"]:
        return 2
    if args.fail_on == "medium" and (s["high"] or s["medium"]):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
