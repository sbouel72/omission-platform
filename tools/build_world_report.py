#!/usr/bin/env python3
"""Build the World Report and Pattern Observatory from the current ratings.

Source: data/world-report-2027-01-rerating.json (H, W and the basis for each).
The June 2026 data in data/ is kept unchanged as the archive. Formulas are the
Platform's, per OMISSION Standard v2.3:
  ORI = H * -log2(W); Current = 100*(1-mean(W*H)); True = 100*(1-mean(H))
  Delta = Current - True. Level: under 10 Low, 10-25 Moderate, 25-40 High,
  40+ Critical. Blind spots = domains with W < 0.3.
Safe to run again. From the repository root:
  python3 tools/build_world_report.py
"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "world-report-2027-01-rerating.json"
WR = ROOT / "world-report.html"
OBS = ROOT / "nexus-observatory.html"
ARCHIVE = ROOT / "data" / "observatory-2026-06.json"
BLOB = "https://github.com/sbouel72/omission-platform/blob/main/"
VERDICT = {
    "Critical": "Immediate structural reform required.",
    "High": "Reform recommended — significant blind spots.",
    "Moderate": "Targeted improvements recommended.",
    "Low": "Framework performing adequately.",
}

def level(d):
    return "Critical" if d >= 40 else "High" if d >= 25 else "Moderate" if d >= 10 else "Low"

def status(w):
    return "VISIBLE" if w >= 50 else "ESTIMATED" if w >= 25 else "BLIND SP." if w >= 10 else "OMITTED"

def link(path, text):
    return f'<a href="{BLOB}{path}" target="_blank" rel="noopener" style="color:#d4824a;">{text} ↗</a>'

def load():
    rows = []
    for i, f in enumerate(json.loads(SRC.read_text(encoding="utf-8"))):
        dom = {k: {"w": x["w"], "h": x["h"], "ori": round(-x["h"] / 100 * math.log2(x["w"] / 100), 2) + 0.0,
                   "status": status(x["w"])} for k, x in f["domains"].items()}
        n = len(dom)
        cur = 100 * (1 - sum(x["w"] * x["h"] for x in dom.values()) / 1e4 / n)
        tru = 100 * (1 - sum(x["h"] for x in dom.values()) / 100 / n)
        lv = level(cur - tru)
        summary = f["summary"] + (f" Read for this rating: {f['read_note']}." if f["read_note"] else "")
        rows.append({"framework": f["framework"], "country": f["country"], "sector": f["sector"],
                     "summary": summary, "current": round(cur), "true": round(tru), "delta": round(cur - tru),
                     "blind_spots": f"{sum(x['w'] < 30 for x in dom.values())}/{n}", "risk_level": lv,
                     "verdict": VERDICT[lv], "domains": dom, "_exact": (cur, tru, cur - tru), "_i": i})
    rows.sort(key=lambda f: (-f["_exact"][2], f["_i"]))
    for i, f in enumerate(rows, 1):
        f["rank"] = i
    return rows

class Page:
    def __init__(self, path):
        self.path, self.s = path, path.read_text(encoding="utf-8")
    def sub(self, pattern, repl, count=1):
        self.s, k = re.subn(pattern, repl, self.s, count=count, flags=re.S)
        if k != count:
            sys.exit(f"{self.path.name}: pattern not found {count}x: {pattern[:70]}")
    def save(self):
        self.path.write_text(self.s, encoding="utf-8")

def main():
    rows = load()
    n = len(rows)
    mc, mt, md = (sum(f["_exact"][i] for f in rows) / n for i in range(3))
    juris = len({f["country"] for f in rows})
    lv = {k: sum(f["risk_level"] == k for f in rows) for k in VERDICT}
    st = {k: sum(x["status"] == k for f in rows for x in f["domains"].values())
          for k in ("VISIBLE", "ESTIMATED", "BLIND SP.", "OMITTED")}
    public = [{k: v for k, v in f.items() if not k.startswith("_")} for f in rows]

    p = Page(WR)
    data = json.dumps(public, ensure_ascii=False, separators=(",", ":"))
    p.sub(r"const DATA=\[.*?\];\n", lambda m: f"const DATA={data};\n")
    p.sub(r"World Report · (June 2026|January 2027)", "World Report · January 2027")
    p.sub(r"(<div class=\"hero-desc\">)\d+ frameworks scored across \d+ jurisdictions", rf"\g<1>{n} frameworks scored across {juris} jurisdictions")
    p.sub(r"(<div class=\"hero-context\"[^>]*>\s*).*?(<a href=\"omission-platform.html\")",
          lambda m: m.group(1) + f"Documents re-rated in January 2027 on the {link('OMISSION_Standard_v2.3_Amendments.md', 'OMISSION Standard v2.3')}. "
          f"The basis for every rating is in the {link('data/world-report-2027-01-rerating.json', 'data file')}. Scores represent structural visibility gaps, not policy intent. " + m.group(2))
    note = ('<strong style="color:#c83c32;">Warning: provisional ratings, not verified.</strong> One rater, an AI (Claude), rated these and no person has checked them. '
            "Visibility was rated from each document's text, mostly by keyword search and reading the matching parts, so &ldquo;omitted&rdquo; means the search found nothing. "
            "Harm was set by type of document, not read from its text. Some entries were read only in part, or use a different document from June (noted on the entry). "
            "Ireland's Adoption Act 2010 and the UN Convention on the Rights of the Child are each listed twice. "
            "These ratings replace the June 2026 ones, some of which came from web page headers and contents lists.")
    p.sub(r"(<div class=\"hero-note\" role=\"note\"[^>]*>\s*).*?(\s*</div>)", lambda m: m.group(1) + note + m.group(2))
    for cls, val, lab in (("c", f"{mc:.1f}", "current score"), ("h", f"{mt:.1f}", "true score"), ("c", f"+{md:.1f}", "risk delta")):
        p.sub(rf"(<div class=\"hs-val {cls}\">)[^<]*(</div>\s*<div class=\"hs-lbl\">World {lab})", rf"\g<1>{val}\2")
    for val, lab in ((f"{mc:.1f}", "Current score"), (f"{mt:.1f}", "True score"), (f"+{md:.1f}", "Risk delta")):
        p.sub(rf"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">{lab}</div>)", rf"\g<1>{val}\2")
    p.sub(r"(<div class=\"ss-val\">)\d+(</div>\s*<div class=\"ss-lbl\">Frameworks</div>\s*<div class=\"ss-sub\">)[^<]*", rf"\g<1>{n}\g<2>Rated from the documents")
    for k in VERDICT:
        p.sub(rf"(<div class=\"ss-val\"[^>]*>)\d+(</div>\s*<div class=\"ss-lbl\">{k}</div>)", rf"\g<1>{lv[k]}\2")
    p.sub(r"Coverage Status — \d+ domain slots", f"Coverage Status — {n * 8} domain slots")
    for k, lab, rule in (("VISIBLE", "Visible", "W ≥ 50 · In frame"), ("ESTIMATED", "Estimated", "W = 25 · In passing"),
                         ("BLIND SP.", "Blind spot", "W = 10 · Barely present"), ("OMITTED", "Omitted", "W = 1 · Absent")):
        p.sub(rf"(<div class=\"sg-val\"[^>]*>)\d+(</div>\s*<div class=\"sg-lbl\">{lab}</div>\s*<div class=\"sg-sub\">)[^<]*", rf"\g<1>{st[k]}\g<2>{rule}")
    p.sub(r"(<div class=\"fw-count\" id=\"fw-count\">)\d+ frameworks", rf"\g<1>{n} frameworks")
    p.s = re.sub(r"<!-- INSUFFICIENT DOCUMENTS -->.*?(?=<div class=\"footer\">)", "", p.s, flags=re.S)
    p.sub(r"· Scored (June 2026|January 2027)", "· Scored January 2027")
    p.sub(r">\d+ frameworks · \d+ jurisdictions<br>", f">{n} frameworks · {juris} jurisdictions<br>")
    p.save()

    # Observatory: type and category come from the June list; the rest from the new ratings.
    june = json.loads(ARCHIVE.read_text(encoding="utf-8"))["DATA"]
    def june_index(f):
        name = f"{f['framework']}, {f['country']}"
        for match in (lambda k: k == name, lambda k: k.split(",")[0] == f["framework"] and f["country"] in k):
            for i, v in enumerate(june):
                if match(v["name"]):
                    return i
        sys.exit(f"not in the June observatory list: {name}")
    obs, used = [], set()
    for f in rows:
        i = june_index(f)
        used.add(i)
        dom = f["domains"]
        weak = sorted((k for k in dom if dom[k]["w"] < 30), key=lambda k: -dom[k]["ori"])
        flags = [k.lower().replace("-", "_").replace(" ", "_") for k in dom if dom[k]["w"] < 10]
        if len(weak) >= 4:
            flags.append("systemic_blindspot")
        obs.append({"name": f"{f['framework']}, {f['country']}", "type": june[i]["type"], "domain": june[i]["domain"],
                    "current": f["current"], "true": f["true"], "delta": f["delta"],
                    "key_omissions": ", ".join(k.lower() for k in weak[:3]) or "none rated below 0.30", "flags": flags})
    removed = [v["name"] for i, v in enumerate(june) if i not in used]
    if len(used) != n:
        sys.exit(f"matched {len(used)} June entries for {n} frameworks")

    pats = []
    for d in rows[0]["domains"]:
        v = [f["domains"][d] for f in rows]
        ori = sum(x["ori"] for x in v) / n
        om = sum(x["status"] == "OMITTED" for x in v)
        bs = sum(x["status"] == "BLIND SP." for x in v)
        pats.append({"domain": d, "ori": round(ori, 2), "occurrence": om + bs, "omitted": om, "blindspot": bs,
                     "severity": "Systemic" if ori >= 1.5 else "Significant" if ori >= 1.0 else "Lower",
                     "summary": f"Avg ORI {ori:.2f} across {n} frameworks — omitted in {om}, blind spot in {bs}."})
    pats.sort(key=lambda x: -x["ori"])
    cats = sorted({f["domain"] for f in obs})

    p = Page(OBS)
    p.sub(r"const PATTERNS = \[.*?\];\n", lambda m: "const PATTERNS = " + json.dumps(pats, ensure_ascii=False) + ";\n")
    p.sub(r"const DATA = \[.*?\];\n", lambda m: "const DATA = " + json.dumps(obs, ensure_ascii=False) + ";\n")
    p.s = re.sub(r"across \d+ scored frameworks", f"across {n} scored frameworks", p.s)
    p.sub(r"— \d+ frameworks scored across 8 survivor-centred rights domains\..*?(\s*</div>)",
          lambda m: f"— {n} frameworks scored across 8 survivor-centred rights domains. Re-rated in January 2027 on the {link('OMISSION_Standard_v2.3_Amendments.md', 'OMISSION Standard v2.3')} "
          "by one AI rater (Claude). <strong style=\"color:#c83c32;\">Provisional: no person has checked these ratings.</strong>" + m.group(1))
    p.sub(r"(<div class=\"hs-val c\">)[^<]*(</div><div class=\"hs-lbl\">Most omitted domain · avg ORI )[0-9.]+", rf"\g<1>{pats[0]['domain']}\g<2>{pats[0]['ori']:.2f}")
    p.sub(r"(<div class=\"hs-val h\">)\d+(</div><div class=\"hs-lbl\">Frameworks scored)", rf"\g<1>{n}\2")
    p.sub(r"(<div class=\"hs-val c\">)[^<]*(</div><div class=\"hs-lbl\">Avg risk delta)", rf"\g<1>+{md:.1f}\2")
    for val, lab in ((f"{mc:.1f}", "Avg current score"), (f"{mt:.1f}", "Avg true score"), (f"+{md:.1f}", "Avg risk delta")):
        p.sub(rf"(<div class=\"ss-val\"[^>]*>)[^<]*(</div>\s*<div class=\"ss-lbl\">{lab}</div>)", rf"\g<1>{val}\2")
    p.sub(r"(<div class=\"ss-val\">)\d+(</div>\s*<div class=\"ss-lbl\">Frameworks</div>\s*<div class=\"ss-sub\">)[^<]*", rf"\g<1>{n}\g<2>{len(removed)} removed (see note below)")
    p.sub(r"Aggregated from the \d+ domain ratings across the \d+ scored frameworks\.", f"Aggregated from the {n * 8} domain ratings across the {n} scored frameworks.")
    p.sub(r"across \d+ categories: [^.]*\.", f"across {len(cats)} categories: {', '.join(cats)}.")
    p.sub(r"<div class=\"note\">\d+ entries .*?</div>", lambda m: f'<div class="note">{len(removed)} entries from the June 2026 list are not scored here: scraping artifacts with no policy content, '
          "and entries whose June figures showed a negative risk delta, which the scoring formula cannot produce. Removed: " + "; ".join(removed) + ".</div>")
    p.sub(r"Pattern data recalculated [0-9-]+ from", "Pattern data recalculated 2027-01-01 from")
    p.save()

    print(f"{n} frameworks, {juris} jurisdictions; current {mc:.1f} true {mt:.1f} delta +{md:.1f}; {lv}; {st}; removed {len(removed)}")
    for f in rows:
        if level(f["delta"]) != f["risk_level"]:
            print("rounding mismatch:", f["framework"], f["_exact"][2])
    for x in pats:
        print(f"  {x['domain']:22} {x['ori']:.2f} {x['severity']}")

if __name__ == "__main__":
    main()
