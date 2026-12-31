#!/usr/bin/env python3
"""Recalculate the OMISSION World Report on the Standard v2.3 scale.

Reads the June 2026 domain ratings (data/world-report-2026-06-v2.2.1.json,
the report's original data, kept unchanged) and rewrites the DATA block and
the fixed numbers in world-report.html.

The formulas are the Platform's own (omission-platform.html, perDomain and
aggregate), per Standard v2.3:
  W = max(0.01, w/100), H = h/100
  Current = 100 * (1 - mean(W*H))      higher = more harm concealed, for the same True Score
  True    = 100 * (1 - mean(H))
  Delta   = Current - True = 100 * mean(H*(1-W))
  Blind spots = domains with W < 0.3
  Level: Delta 0-10 Low, 10-25 Moderate, 25-40 High, 40+ Critical

Documents whose own scan record says only a header, contents page or HTML
wrapper was read are listed as "insufficient document" and not scored.
No domain rating (H or W) is changed. Run from the repository root:
  python3 tools/recalc_world_report.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "world-report-2026-06-v2.2.1.json"
PAGE = ROOT / "world-report.html"

# Confirmed from the original results file (AI Training Resources/omission_results.xlsx):
INSUFFICIENT = {
    ("Truth and Reconciliation Commission", "South Korea"): "the scan read a website header",
    ("Jeugdwet", "Netherlands"): "the scan read metadata and a table of contents, not the Act",
    ("Children, Youth and Families Act 2005", "Victoria, Australia"): "the scan read an HTML wrapper, not the Act",
}
VERDICT = {
    "Critical": "Immediate structural reform required.",
    "High": "Reform recommended — significant blind spots.",
    "Moderate": "Targeted improvements recommended.",
    "Low": "Framework performing adequately.",
}

def level(d):
    return "Critical" if d >= 40 else "High" if d >= 25 else "Moderate" if d >= 10 else "Low"

def score(f):
    ds = list(f["domains"].values())
    H = [min(1, max(0, x["h"] / 100)) for x in ds]
    W = [max(0.01, min(1, x["w"] / 100)) for x in ds]
    n = len(ds)
    cur = 100 * (1 - sum(w * h for w, h in zip(W, H)) / n)
    tru = 100 * (1 - sum(H) / n)
    return cur, tru, cur - tru, sum(w < 0.3 for w in W)

def main():
    orig = json.loads(SRC.read_text(encoding="utf-8"))
    scored, skipped = [], []
    for f in orig:
        key = (f["framework"], f["country"])
        if key in INSUFFICIENT:
            skipped.append({**f, "reason": INSUFFICIENT[key]})
            continue
        cur, tru, dl, bs = score(f)
        lv = level(dl)
        scored.append({**f, "current": round(cur), "true": round(tru), "delta": round(dl),
                       "delta_exact": round(dl, 2), "blind_spots": f"{bs}/8",
                       "risk_level": lv, "verdict": VERDICT[lv], "rank_june": f["rank"]})
    assert len(skipped) == len(INSUFFICIENT), "an insufficient-document entry was not found"
    scored.sort(key=lambda f: (-f["delta_exact"], f["rank_june"]))
    for i, f in enumerate(scored, 1):
        f["rank"] = i

    n = len(scored)
    exact = [score(f) for f in scored]
    mc, mt, md = (sum(e[i] for e in exact) / n for i in range(3))
    juris = len({f["country"] for f in scored})
    lv = {k: sum(f["risk_level"] == k for f in scored) for k in VERDICT}
    st = {k: sum(x["status"] == k for f in scored for x in f["domains"].values())
          for k in ("VISIBLE", "ESTIMATED", "BLIND SP.", "OMITTED")}

    s = PAGE.read_text(encoding="utf-8")
    def sub(pattern, repl, count=1):
        nonlocal s
        s2, k = re.subn(pattern, repl, s, count=count, flags=re.S)
        if k != count:
            sys.exit(f"pattern not found {count}x: {pattern[:70]}")
        s = s2

    data = json.dumps([{k: v for k, v in f.items() if k not in ("delta_exact", "rank_june")}
                       for f in scored], ensure_ascii=False, separators=(",", ":"))
    sub(r"const DATA=\[.*?\];\n", lambda m: f"const DATA={data};\n")

    # Hero
    sub(r"(<div class=\"hero-desc\">)\d+ frameworks assessed across \d+ jurisdictions",
        rf"\g<1>{n} frameworks scored across {juris} jurisdictions")
    sub(r"(<div class=\"hs-val c\">)[^<]*(</div>\s*<div class=\"hs-lbl\">World current score)", rf"\g<1>{mc:.1f}\2")
    sub(r"(<div class=\"hs-val h\">)[^<]*(</div>\s*<div class=\"hs-lbl\">World true score)", rf"\g<1>{mt:.1f}\2")
    sub(r"(<div class=\"hs-val c\">)[^<]*(</div>\s*<div class=\"hs-lbl\">World risk delta)", rf"\g<1>+{md:.1f}\2")

    # Overview strip
    sub(r"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">Current score</div>\s*<div class=\"ss-sub\">)[^<]*",
        rf"\g<1>{mc:.1f}\2As the framework sees it")
    sub(r"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">True score</div>\s*<div class=\"ss-sub\">)[^<]*",
        rf"\g<1>{mt:.1f}\2If every domain were visible")
    sub(r"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">Risk delta</div>\s*<div class=\"ss-sub\">)[^<]*",
        rf"\g<1>+{md:.1f}\2Harm not visible")
    sub(r"(<div class=\"ss-val\">)\d+(</div>\s*<div class=\"ss-lbl\">Frameworks)", rf"\g<1>{n}\2")
    for k in VERDICT:
        sub(rf"(<div class=\"ss-val\"[^>]*>)\d+(</div>\s*<div class=\"ss-lbl\">{k}</div>)", rf"\g<1>{lv[k]}\2")

    # Coverage status
    sub(r"Coverage Status — \d+ domain slots", f"Coverage Status — {n * 8} domain slots")
    for k, lab in (("VISIBLE", "Visible"), ("ESTIMATED", "Estimated"), ("BLIND SP.", "Blind spot"), ("OMITTED", "Omitted")):
        sub(rf"(<div class=\"sg-val\"[^>]*>)\d+(</div>\s*<div class=\"sg-lbl\">{lab}</div>)", rf"\g<1>{st[k]}\2")

    # Counts elsewhere
    sub(r"(<div class=\"fw-count\" id=\"fw-count\">)\d+ frameworks", rf"\g<1>{n} frameworks")
    sub(r">\d+ frameworks · \d+ jurisdictions<br>", f">{n} frameworks · {juris} jurisdictions<br>")
    # Jurisdiction level used 50 for Critical; the Standard and Platform use 40.
    sub(r"r\.avg>=50\?'Critical'", "r.avg>=40?'Critical'")
    sub(r"function dc\(d\)\{return d>=50\?", "function dc(d){return d>=40?")

    # Source line and note
    sub(r"31 governance frameworks scored across 16 jurisdictions using the (<a [^>]*>OMISSION Standard v2\.2\.1 ↗</a>)\.",
        f"Domain ratings from the June 2026 assessment (rated under the \\1). Scores recalculated on Standard v2.3 on 6 December 2026.")
    note = (f"<strong style=\"color:#c83c32;\">Warning: these ratings have not been verified.</strong> Some June 2026 scans read only a web page wrapper, header or contents page instead of the document, and it is not confirmed how much of the other documents was read. A trial re-rating of three laws gave much lower Risk Deltas. "
            f"<strong style=\"color:#c83c32;\">Recalculated, not yet re-scanned.</strong> Scores now use the "
            f"<a href=\"https://github.com/sbouel72/omission-platform/blob/main/OMISSION_Standard_v2.3_Amendments.md\" target=\"_blank\" rel=\"noopener\" style=\"color:#d4824a;\">v2.3 Standard ↗</a>, "
            f"the same formulas as the Platform: for the same True Score, a higher Current Score means more harm is concealed. "
            f"Three entries were removed because the scan read a page header or contents page instead of the document (listed at the end). "
            f"The domain ratings themselves are from June 2026 and have not been re-checked; treat rankings as provisional until the documents are re-scanned. "
            f"(Updated 6 December 2026.)")
    sub(r"(<div class=\"hero-note\" role=\"note\"[^>]*>\s*).*?(\s*</div>)", lambda m: m.group(1) + note + m.group(2))

    # Insufficient documents list, after the framework index
    items = "".join(f"<li><strong>{f['framework']}</strong> ({f['country']}): {f['reason']}.</li>" for f in skipped)
    block = ("<!-- INSUFFICIENT DOCUMENTS -->\n<div class=\"section\" id=\"insufficient\">\n"
             "  <div class=\"s-head\">Not scored: insufficient document</div>\n"
             "  <p style=\"font-size:13px;color:#7a7874;line-height:1.7;max-width:680px;margin:0 0 .75rem\">"
             "These were in the June 2026 report, ranked among the most blind. Their scan records show the text read "
             "was not the framework itself, so the near-zero visibility reflects a missing document, not the framework. "
             "They will be scored when the full texts are scanned.</p>\n"
             f"  <ul style=\"font-size:13px;color:#7a7874;line-height:1.8;margin:0;padding-left:1.2rem\">{items}</ul>\n"
             "</div>\n\n")
    if 'id="insufficient"' in s:
        sys.exit("page already recalculated")
    sub(r"(<div class=\"footer\">)", lambda m: block + m.group(1))

    PAGE.write_text(s, encoding="utf-8")
    print(f"{n} scored, {len(skipped)} not scored, {juris} jurisdictions")
    print(f"world current {mc:.1f}  true {mt:.1f}  delta +{md:.1f}")
    print("levels", lv, "status", st)

if __name__ == "__main__":
    main()
