import html
import json
from pathlib import Path
from .models import Finding


def summary(findings: list[Finding]) -> dict[str, int]:
    out = {"high": 0, "medium": 0, "low": 0}
    for f in findings:
        out[f.severity] = out.get(f.severity, 0) + 1
    return out


def write_json(path: str | Path, findings: list[Finding]):
    Path(path).write_text(json.dumps({
        "summary": summary(findings),
        "findings": [f.to_dict() for f in findings],
    }, indent=2, ensure_ascii=False), encoding="utf-8")


def write_markdown(path: str | Path, findings: list[Finding]):
    s = summary(findings)
    lines = [
        "# ScholarDiff report", "",
        f"**{s['high']} high · {s['medium']} medium · {s['low']} low**", ""
    ]
    if not findings:
        lines.append("No academic meaning-drift warnings found.")
    for f in findings:
        lines += [
            f"## {f.severity.upper()} · {f.code} · {f.title}", "",
            f.message, "",
        ]
        if f.original:
            lines += [f"**Original (line {f.original_line})**", "", f"> {f.original}", ""]
        if f.revised:
            lines += [f"**Revised (line {f.revised_line})**", "", f"> {f.revised}", ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def write_html(path: str | Path, findings: list[Finding], original_name: str, revised_name: str):
    s = summary(findings)
    cards = []
    for f in findings:
        cards.append(f"""
        <article class="card {html.escape(f.severity)}">
          <div class="meta"><span class="badge">{html.escape(f.severity.upper())}</span> <code>{html.escape(f.code)}</code></div>
          <h2>{html.escape(f.title)}</h2>
          <p>{html.escape(f.message)}</p>
          {('<div class="pair"><div><h3>Original' + (f' · line {f.original_line}' if f.original_line else '') + '</h3><pre>' + html.escape(f.original) + '</pre></div><div><h3>Revised' + (f' · line {f.revised_line}' if f.revised_line else '') + '</h3><pre>' + html.escape(f.revised) + '</pre></div></div>') if f.original or f.revised else ''}
        </article>
        """)
    if not cards:
        cards.append('<article class="card"><h2>No warnings found</h2><p>ScholarDiff did not detect any rule-based academic meaning drift.</p></article>')

    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ScholarDiff report</title>
<style>
:root{{--bg:#f6f7f9;--ink:#15171a;--muted:#656b73;--card:#fff;--line:#dfe3e8}}
*{{box-sizing:border-box}} body{{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}}
main{{max-width:1080px;margin:0 auto;padding:48px 24px 80px}} .eyebrow{{font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:12px}}
h1{{font-size:44px;line-height:1.05;margin:8px 0 12px}} .sub{{color:var(--muted);font-size:18px;max-width:800px}}
.summary{{display:flex;gap:12px;flex-wrap:wrap;margin:28px 0}} .pill{{background:#fff;border:1px solid var(--line);border-radius:999px;padding:10px 14px;font-weight:650}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:24px;margin:18px 0;box-shadow:0 8px 25px rgba(0,0,0,.035)}}
.card.high{{border-left:6px solid #b3261e}} .card.medium{{border-left:6px solid #a35d00}} .card.low{{border-left:6px solid #4169a1}}
.meta{{display:flex;gap:10px;align-items:center;color:var(--muted)}} .badge{{font-size:12px;font-weight:800;letter-spacing:.06em}}
h2{{margin:10px 0 8px;font-size:22px}} h3{{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px}} pre{{white-space:pre-wrap;background:#f8f9fb;border:1px solid #eceff2;padding:14px;border-radius:12px;font-family:inherit;line-height:1.5}}
footer{{margin-top:36px;color:var(--muted);font-size:13px}} @media(max-width:760px){{.pair{{grid-template-columns:1fr}}h1{{font-size:36px}}}}
</style></head><body><main>
<div class="eyebrow">ScholarDiff · academic meaning drift report</div>
<h1>What did the revision change beyond words?</h1>
<p class="sub"><strong>{html.escape(original_name)}</strong> → <strong>{html.escape(revised_name)}</strong>. Rule-based checks flag numerical, statistical, causal, citation, hedging, and limitation changes.</p>
<div class="summary"><div class="pill">{s['high']} high</div><div class="pill">{s['medium']} medium</div><div class="pill">{len(findings)} total</div></div>
{''.join(cards)}
<footer>ScholarDiff v0.1.0 · Local-first · No document upload required.</footer>
</main></body></html>"""
    Path(path).write_text(doc, encoding="utf-8")
