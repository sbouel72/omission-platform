#!/usr/bin/env python3
"""Rebuild the Pattern Observatory from the recalculated World Report.

Run after tools/recalc_world_report.py, from the repository root:
  python3 tools/recalc_observatory.py

The Observatory keeps only the frameworks the World Report scores (28, on
the Standard v2.3 scale). Its own descriptive fields (type, category, key
omissions, flags) are kept from the June 2026 version, archived unchanged in
data/observatory-2026-06.json. Domain averages are recomputed over the same
frameworks. Severity follows a stated rule tied to the Standard's ORI band:
  average ORI 1.5+ Systemic (the Standard's "harmful and structurally
  invisible" band), 1.0-1.5 Significant, below 1.0 Lower.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WR = ROOT / "world-report.html"
OBS = ROOT / "nexus-observatory.html"
ARCHIVE = ROOT / "data" / "observatory-2026-06.json"

DOMAINS = ["Identity Continuity", "Family Integrity", "Cultural Continuity", "Information Rights",
           "Agency", "Consent", "Self-Determination", "Memory Preservation"]
NOTES = {"Identity Continuity": " Directly relevant to TD's adoptee-identity focus."}

def severity(o):
    return "Systemic" if o >= 1.5 else "Significant" if o >= 1.0 else "Lower"

def main():
    w = WR.read_text(encoding="utf-8")
    if 'id="insufficient"' not in w:
        sys.exit("run tools/recalc_world_report.py first")
    wd = json.loads(re.search(r"const DATA=(\[.*?\]);\n", w, re.S).group(1))
    s = OBS.read_text(encoding="utf-8")
    if "Recalculated on Standard v2.3" in s:
        sys.exit("page already recalculated")
    od = json.loads(re.search(r"const DATA = (\[.*?\]);\n", s, re.S).group(1))
    op = json.loads(re.search(r"const PATTERNS = (\[.*?\]);\n", s, re.S).group(1))
    ARCHIVE.write_text(json.dumps({"PATTERNS": op, "DATA": od}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    by_key = {f"{f['framework']}, {f['country']}": f for f in wd}
    def match(name):
        return by_key.get(name) or next((v for k, v in by_key.items()
                                         if k.split(",")[0] == name.split(",")[0] and v["country"] in name), None)
    kept, removed = [], []
    for f in od:
        m = match(f["name"])
        if m:
            kept.append({**f, "current": m["current"], "true": m["true"], "delta": m["delta"], "_rank": m["rank"]})
        else:
            removed.append(f["name"])
    if len(kept) != len(wd):
        sys.exit(f"matched {len(kept)} of {len(wd)} World Report frameworks")
    kept.sort(key=lambda f: f["_rank"])
    for f in kept:
        del f["_rank"]
    n = len(kept)

    # Exact means, from the domain ratings (as the World Report's hero figures)
    def exact(f):
        H = [min(1, x["h"] / 100) for x in f["domains"].values()]
        W = [max(0.01, min(1, x["w"] / 100)) for x in f["domains"].values()]
        c = 100 * (1 - sum(a * b for a, b in zip(W, H)) / 8); t = 100 * (1 - sum(H) / 8)
        return c, t, c - t
    ex = [exact(f) for f in wd]
    mc, mt, md = (sum(e[i] for e in ex) / n for i in range(3))

    pats = []
    for d in DOMAINS:
        v = [f["domains"][d] for f in wd]
        ori = sum(x["ori"] for x in v) / n
        om = sum(x["status"] == "OMITTED" for x in v)
        bs = sum(x["status"] == "BLIND SP." for x in v)
        pats.append({"domain": d, "ori": round(ori, 2), "occurrence": om + bs, "omitted": om, "blindspot": bs,
                     "severity": severity(ori),
                     "summary": f"Avg ORI {ori:.2f} across {n} frameworks — omitted in {om}, blind spot in {bs}.{NOTES.get(d, '')}"})
    pats.sort(key=lambda p: -p["ori"])
    top = pats[0]
    cats = sorted({f["domain"] for f in kept})

    def sub(pattern, repl, count=1):
        nonlocal s
        s2, k = re.subn(pattern, repl, s, count=count, flags=re.S)
        if k != count:
            sys.exit(f"pattern not found {count}x: {pattern[:70]}")
        s = s2

    sub(r"const PATTERNS = \[.*?\];\n", lambda m: "const PATTERNS = " + json.dumps(pats, ensure_ascii=False, indent=0).replace("\n", "") + ";\n")
    sub(r"const DATA = \[.*?\];\n", lambda m: "const DATA = " + json.dumps(kept, ensure_ascii=False) + ";\n")
    sub(r"(<div class=\"hero-desc\">[^<]*?)across 39 scored frameworks\.", rf"\g<1>across {n} scored frameworks.")
    std23 = ('<a href="https://github.com/sbouel72/omission-platform/blob/main/OMISSION_Standard_v2.3_Amendments.md" '
             'target="_blank" rel="noopener" style="color:#d4824a;">OMISSION Standard v2.3 ↗</a>')
    sub(r"— 39 frameworks scored across 8 survivor-centred rights domains\. Methodology governed by the <a [^>]*>OMISSION Standard v2\.2\.1 ↗</a>\.",
        lambda m: f"— {n} frameworks scored across 8 survivor-centred rights domains. Recalculated on Standard v2.3 on 6 December 2026 from the June 2026 domain ratings; documents not yet re-scanned. Methodology: {std23}.")
    sub(r"(<div class=\"hs-val c\">)[^<]*(</div><div class=\"hs-lbl\">Most omitted domain · avg ORI )[0-9.]+",
        rf"\g<1>{top['domain']}\g<2>{top['ori']:.2f}")
    sub(r"(<div class=\"hs-val h\">)\d+(</div><div class=\"hs-lbl\">Frameworks scored)", rf"\g<1>{n}\2")
    sub(r"(<div class=\"hs-val c\">)[^<]*(</div><div class=\"hs-lbl\">Avg risk delta)", rf"\g<1>+{md:.1f}\2")
    for lab, val, sub_ in (("Avg current score", f"{mc:.1f}", "Harm concealed · higher is worse"),
                           ("Avg true score", f"{mt:.1f}", "If every domain were visible"),
                           ("Avg risk delta", f"+{md:.1f}", "Harm not visible")):
        sub(rf"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">{lab}</div>\s*<div class=\"ss-sub\">)[^<]*",
            rf"\g<1>{val}\g<2>{sub_}")
    sub(r"(<div class=\"ss-val\">)\d+(</div>\s*<div class=\"ss-lbl\">Frameworks</div>\s*<div class=\"ss-sub\">)[^<]*",
        rf"\g<1>{n}\g<2>{len(removed)} removed (see note below)")
    sub(r"Aggregated from the 312-row Domain Detail breakdown across every scored framework\.",
        f"Aggregated from the {n * 8} domain ratings across the {n} scored frameworks.")
    sub(r"(the more consistently this domain is missing from governance frameworks that should account for it\.)",
        r"\1 Severity: average ORI 1.5 or more is Systemic (the Standard's &ldquo;harmful and structurally invisible&rdquo; band), 1.0 to 1.5 Significant, below 1.0 Lower (left out less often than the others, not unimportant).")
    sub(r"Every framework scored to date, across 4 jurisdictionally-mixed categories: Child Welfare, Governance, Human Rights, Other\.",
        f"Every scored framework, across {len(cats)} categories: {', '.join(cats)}. Ordered as in the World Report.")
    note = (f"{len(removed)} entries from the June 2026 list are not scored here: three whose scan read only a website header, "
            "a contents page or an HTML wrapper (listed in the World Report); five scraping artifacts with no policy content; "
            "and three whose June figures showed a negative risk delta, which the scoring formula cannot produce. Removed: "
            + "; ".join(removed) + ".")
    sub(r"<div class=\"note\">5 entries .*?</div>", lambda m: f'<div class="note">{note}</div>')
    sub(r"Pattern data generated 2026-06-20 · Aggregated from the OMISSION World Report",
        "Pattern data recalculated 2026-12-06 from the OMISSION World Report (Standard v2.3) · First generated 2026-06-20")
    sub(r'(<div class="hero-context" style="margin-top:1\.25rem;)', r"\1margin-bottom:2rem;")
    sub(r"function dc\(d\)\{return d>=50\?", "function dc(d){return d>=40?")
    sub(r"function level\(d\)\{return d>=50\?", "function level(d){return d>=40?")
    sub(r'(<meta name="description" content="[^"]*?)across 39 scored frameworks', rf"\g<1>across {n} scored frameworks")

    OBS.write_text(s, encoding="utf-8")
    print(f"{n} kept, {len(removed)} removed; avg current {mc:.1f} true {mt:.1f} delta +{md:.1f}")
    for p in pats:
        print(f"  {p['domain']:22} {p['ori']:.2f} {p['severity']}")

if __name__ == "__main__":
    main()
