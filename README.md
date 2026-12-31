# OMISSION Platform 2.3 · Standard v2.3

**Live demo → [Run it now](https://sbouel72.github.io/omission-platform/index.html)**

A self-contained, browser-based tool that measures what governance frameworks say they cover versus what decision-makers actually see — and surfaces the gap as a quantified risk.

No installation. No backend. No data leaves your browser.

---

## Pages

| File | Role |
| :--- | :--- |
| [index.html](https://github.com/sbouel72/omission-platform/blob/main/index.html) | Landing page — explainer, scored UNCRC sample, methodology overview |
| [omission-platform-welcome.html](https://github.com/sbouel72/omission-platform/blob/main/omission-platform-welcome.html) | Canonical alias — redirects to index.html |
| [omission-platform.html](https://github.com/sbouel72/omission-platform/blob/main/omission-platform.html) | Core assessment tool — 7-stage flow, Quick Assessment, Deep Scan AI |
| [world-report.html](https://github.com/sbouel72/omission-platform/blob/main/world-report.html) | World Report 2026 — compare your score against 28 frameworks across 13 jurisdictions (recalculated on v2.3; three insufficient documents not scored) |
| [nexus-observatory.html](https://github.com/sbouel72/omission-platform/blob/main/nexus-observatory.html) | Pattern Observatory — systemic domain-level omission rankings across the same 28 scored frameworks |

---

## The OMISSION Standard

The **OMISSION Standard** is the theoretical and operational backbone of this Platform. It provides the epistemological framework, domain definitions, proxy indicators, scoring methodology, and evidentiary weighting rules that underpin the Platform's H×W scoring model.

| Version | Status | Document |
| :--- | :--- | :--- |
| **v2.3.1** | ✅ **Current active standard** (consolidated edition) | [OMISSION_Standard_v2.3.pdf](./OMISSION_Standard_v2.3.pdf) · amendment text: [OMISSION_Standard_v2.3_Amendments.md](./OMISSION_Standard_v2.3_Amendments.md) |
| v2.2.1 | Superseded in §2.3–2.5 and §4.4 by v2.3 | [OMISSION_Standard_v2.2.1.pdf](./OMISSION_Standard_v2.2.1.pdf) |
| v2.2 | Superseded | [OMISSION_Standard_v2.2.pdf](./OMISSION_Standard_v2.2.pdf) |
| v2.1 | Superseded | [OMISSION_Standard_v2.1.pdf](./OMISSION_Standard_v2.1.pdf) |

**v2.3:** the Platform is renamed 2.3 to match the Standard; its scoring code is unchanged from 2.2.1. The Standard v2.3 aligns the Standard's scoring text with the Platform's implemented formulas. No Platform scoring code changed; the landing-page UNCRC example reproduces exactly. The World Report was recalculated on the v2.3 scale on 6 December 2026 from its June 2026 domain ratings (`tools/recalc_world_report.py`; original data in `data/`). Three entries whose scans read only a header or contents page are listed as not scored. The documents have not yet been re-scanned. See the amendments file.

**v2.2.1 patch notes:** Aggregate weighting formula made explicit for non-Platform auditors. Platform sync protocol now names the responsible maintainer and notification mechanism.

**v2.2 release notes:** Domain taxonomy shifted from institutional accountability domains to the eight survivor-centred rights domains used by the Platform. Process, Compliance, and Oversight reclassified as cross-cutting audit infrastructure. Scoring outputs (Visibility Deficit H, Disclosure Score W, Omission Risk Index H×(1−W)) fully aligned with Platform formula.

---

## What problem does this solve?

Most governance assessments ask: "Do you have a policy for X?"

OMISSION asks a harder question: "Even if the policy exists — how visible is it to the people who need it?"

A risk that exists but is not seen is an omission. This Platform measures the structural gap between documented coverage (H) and actual visibility (W) across 8 governance domains — and turns that gap into an auditable score.

---

## The two assessment modes

### Quick Assessment (10 minutes)

Rate each of the 8 domains yourself:

- **H** — Harm potential (0–1): How badly could this domain harm the people it governs if it fails?
- - **W** — Visibility weight (0.01–1): How well do decision-makers actually see this domain's risks?
 
  - ### Deep Scan — AI Analysis
 
  - Upload governance documents and an AI model reads them, returning evidence-based H and W scores per domain. For fully evidenced scores, use the OMISSION Standard v2.3 (the v2.2.1 text with the v2.3 amendments) to conduct an auditor-verified assessment — the Standard produces H and W scores per domain that import directly into the Platform.
 
  - ---

  ## Scoring

  | Output | What it means |
  | :--- | :--- |
  | **Harm potential (H)** | How badly the domain could harm the people it governs if it fails (0–1). Anchors: 0 no meaningful impact, 0.25 limited, 0.50 serious, 0.75 severe, 1.00 catastrophic and irreversible. The Standard calls this the *Visibility Deficit* score. |
  | **Visibility (W)** | How well the framework makes the domain's risks visible to decision-makers (0.01–1). Anchors: 1.00 actively measured and reported, 0.75 measured but not audited, 0.50 acknowledged but not measured, 0.25 mentioned in passing, 0.10 mentioned only incidentally, 0.01 not considered. The Standard calls this the *Disclosure Score*. |
  | **Omission Risk Index (ORI)** | Per domain: H × −log₂(W). W is floored at 0.01. ORI > 1.5 = harmful and structurally invisible; ORI > 3.0 = effectively erased. |
  | **Current Score** | 100 × (1 − mean(W×H)). The score as the framework's own visibility shows it. **Current and True both read 100 when no harm is in view.** For the same True Score, a higher Current Score means more harm is concealed. Higher is not better governance. |
  | **True Score** | 100 × (1 − mean(H)). The same score if every domain were fully visible (W = 1). |
  | **Risk Delta** | Current − True = 100 × mean(H×(1−W)). The harm the framework cannot see, and the verdict. Bands: under 10 low, 10–25 moderate, 25–40 high, 40+ critical. |
  | **ORI %** (overall) | Mean domain ORI as a share of the maximum, −log₂(0.01) ≈ 6.64. |

  **Aggregation:** unweighted mean across the eight domains. A domain with H = 0 counts as a domain with no harm; it is not excluded.

  **Reading the Current Score:** it grades the *system*, not the people it governs. On its own it is not a verdict: a framework where little harm is possible also scores near 100. Compare it with the True Score, and use the Risk Delta, the concealed harm, as the verdict.

  **Equivalent form:** with H̄ = mean(H) and R = Σ(W×H)/Σ(H), True = 100(1−H̄), Current = 100 − (100−True)×R, and Delta = (100−True)(1−R).

  Worked example (UNCRC): see [OMISSION_Standard_v2.3_Amendments.md](./OMISSION_Standard_v2.3_Amendments.md).

  **Plain-language guide:** [OMISSION-scoring-explained.pdf](./OMISSION-scoring-explained.pdf) explains the scoring in two pages.

  ---

  ## The 8 domains

  | Domain | What It Protects |
  | :--- | :--- |
  | **Identity Continuity** | The right to know and maintain one's own name, origin, and legal identity |
  | **Family Integrity** | The right to preserve family relationships and connections |
  | **Cultural Continuity** | The right to retain access to language, culture, and community |
  | **Information Rights** | The right to access records and decisions concerning oneself |
  | **Agency** | The right to participate meaningfully in decisions affecting oneself |
  | **Consent** | The right to informed, voluntary, and ongoing agreement |
  | **Self-Determination** | The right to shape the rules and policies that govern one's life |
  | **Memory Preservation** | The right to an accurate, accessible, and complete historical record |

  ---

  ## AI providers (Deep Scan)

  | Provider | Model | Key |
  | :--- | :--- | :--- |
  | Claude (Anthropic) | claude-opus-4-6 (recommended) · claude-sonnet-4-6 (fast) | console.anthropic.com |
  | GPT (OpenAI) | gpt-4.1 (recommended) · gpt-4.1-mini · gpt-4o · gpt-4o-mini | platform.openai.com |
  | Gemini (Google) | gemini-2.5-flash (recommended) · gemini-2.5-flash-lite · gemini-2.5-pro · gemini-3.5-flash | aistudio.google.com |

  ---

  ## Running it

  **GitHub Pages (recommended):** Use the live demo link above.

  **Local server:**
  ```
  python3 -m http.server 8080
  ```
  Then open: http://localhost:8080/omission-platform.html

  ---

  ## Privacy

  No account required. No data sent to this site. API keys held in browser memory only.

  ---

  MIT Licence
