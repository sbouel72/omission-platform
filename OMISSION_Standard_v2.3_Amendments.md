# OMISSION Standard v2.3: Platform-Alignment Amendments

**Status:** Current. Replaces §2.1 (scoring outputs table), §2.4 (Omission Risk Index definition), §2.5 (aggregate scoring) and adds a §4.4 changelog entry to v2.2.1. All other sections of v2.2.1 are unchanged. The consolidated edition is [OMISSION_Standard_v2.3.pdf](./OMISSION_Standard_v2.3.pdf), which carries these amendments in place within the full text.
**Release type:** Minor (scoring formula change, per §4.3).
**Platform:** no scoring code changed. v2.3 brings the Standard's text into line with the Platform as implemented (`omission-platform.html`, `perDomain` and `aggregate`).

## Why this release

A review of the Standard against the Platform found the two diverged on formula architecture, which §4.1 treats as a governance failure of the Standard. v2.3 is the documented review and correction. The divergences:

1. **Direction of the score.** v2.2.1 defined Domain Score as health ("higher = better governance"). The Platform's Current Score rises as more harm is concealed, for the same True Score.
2. **Omission Risk Index.** v2.2.1 stated H×(1−W) and called it identical to the Platform. The Platform uses H × −log₂(W).
3. **Aggregation.** v2.2.1 specified an H-weighted mean of Domain Scores. The Platform uses unweighted means of W×H and of H.
4. **Zero-harm domains.** v2.2.1 excluded H = 0 domains. The Platform includes them.

Resolution: **the Platform's implementation is the reference.** The UNCRC sample on the landing page (62 / 26 / +36) reproduces exactly from it.

**Caveat on the World Report 2026 data.** The World Report's Current and True columns follow a different convention from the Platform code: True is approximately 100 × mean(H) and Current is approximately 100 × mean(W×H), so both read as harm quantities and the Delta shows as negative. They are not on the v2.3 scale. True reproduces from the listed domain values; Current does so for only 6 of 31 frameworks (deviations up to 11 points). The Risk Delta and the per-domain ORI values are the comparable quantities. Until the World Report is recomputed, treat its Current and True columns as v2.2.1-era figures, not v2.3 scores. See the validation findings in the project notes.

## §2.1 Scoring outputs (replacement)

| Output | Definition |
|---|---|
| **Visibility Deficit (H)** | Per domain, 0 to 1. Harm potential of institutional opacity in the domain. Maps to H in the Platform. |
| **Disclosure Score (W)** | Per domain, 0.01 to 1. How well the institution makes the domain's risks visible. Maps to W in the Platform. Anchors: 1.00 actively measured and reported; 0.75 measured, not audited; 0.50 acknowledged, not measured; 0.25 mentioned in passing; 0.10 mentioned only incidentally; 0.01 not considered. |
| **Omission Risk Index (ORI)** | Per domain: H × −log₂(W). Bands: ORI > 1.5 harmful and structurally invisible; ORI > 3.0 effectively erased. |
| **Omission Exposure** | Per domain: H × (1 − W). The share of the domain's harm potential that is not visible. The Risk Delta aggregates this quantity. (This is the quantity v2.2.1 called the Omission Risk Index.) |
| **Current Score** | `100 × (1 − mean(W×H))`. The score as the framework's own visibility shows it. Current and True both read 100 when no harm is in view, so neither is a verdict on its own. For the same True Score, a higher Current Score means more harm is concealed. It grades the system, not the people it governs. |
| **True Score** | `100 × (1 − mean(H))`. The score if every domain were fully visible. |
| **Risk Delta** | Current Score − True Score = `100 × mean(H×(1−W))`. The harm that is concealed: the higher the Delta, the more is hidden. The primary verdict. |

The v2.2.1 definition "Domain Score = 100 − (Omission Risk Index × 100), higher = better governance" is **withdrawn**.

## §2.4 Omission Risk Index and Inversion Curve (amendment)

Replace the first sentence with: "The Omission Risk Index is calculated per domain as H × −log₂(W). The four-tier Inversion Curve below is an auditor guide keyed to the H and W bands shown; it is not a restatement of the formula."

*Basis for the log form.* W is an ordinal rating, not a probability. The log form is a convention that gives sharply increasing weight to domains rated near the floor. Its thresholds (1.5 and 3.0) are Platform conventions, not derived constants. A threshold review under §4.2 is open (see "Open items").

## §2.5 Aggregate Scoring (replacement)

The aggregate is the **unweighted mean across the eight domains**:

```
Current Score = 100 × (1 − (1/8) Σ W_d × H_d)
True Score    = 100 × (1 − (1/8) Σ H_d)
Risk Delta    = Current Score − True Score = 100 × (1/8) Σ H_d × (1 − W_d)
```

A domain with H = 0 is included and contributes zero harm. It is not excluded.

*Equivalent form.* With H̄ = mean(H) and R = Σ(W×H)/Σ(H): True = 100(1−H̄); Current = 100 − (100−True)×R; Delta = (100−True)(1−R). R is the share of harm potential that is visible.

*Risk Delta bands.* Under 10 low; 10 to 25 moderate; 25 to 40 high; 40 and over critical. These are absolute. The maximum attainable Delta is about 99 × H̄, so a framework with mean harm potential below about 0.4 cannot reach "critical".

Auditors without the Platform can reproduce results by hand using the formulas above.

## Worked example: UNCRC (Platform run of 17 June 2026)

| Domain | H | W | W×H | H×(1−W) | ORI = H×−log₂W |
|---|---|---|---|---|---|
| Identity Continuity | 0.90 | 1.00 | 0.900 | 0.000 | 0.00 |
| Family Integrity | 0.90 | 1.00 | 0.900 | 0.000 | 0.00 |
| Cultural Continuity | 0.70 | 0.75 | 0.525 | 0.175 | 0.29 |
| Information Rights | 0.60 | 0.40 | 0.240 | 0.360 | 0.79 |
| Agency | 0.70 | 0.25 | 0.175 | 0.525 | 1.40 |
| Consent | 0.80 | 0.10 | 0.080 | 0.720 | 2.66 |
| Self-Determination | 0.70 | 0.05 | 0.035 | 0.665 | 3.03 |
| Memory Preservation | 0.60 | 0.30 | 0.180 | 0.420 | 1.04 |
| **Mean** | **0.7375** | | **0.3794** | **0.3581** | |

- Current Score = 100 × (1 − 0.3794) = **62**
- True Score = 100 × (1 − 0.7375) = **26**
- Risk Delta = 62.06 − 26.25 = **+36** (high; reform recommended)
- Blind spots (W < 0.3): Agency, Consent, Self-Determination = 3 of 8

The H and W values are the recorded inputs of that run. Who assigned them and from what evidence is a separate evidentiary question governed by Part III; scores are only as reliable as those inputs.

## §4.4 Change log entry

| Version | Date | Summary |
|---|---|---|
| 2.3.1 | 1 Jan 2027 | Score labels corrected. Current and True Scores both read 100 when no harm is in view; concealment is measured by the Risk Delta. Withdrawn: "Higher means more harm is being concealed" as a reading of the Current Score on its own. No formula, rating or score changed. |
| 2.3 | 6 Dec 2026 | Platform-alignment amendments. Score direction clarified (Current Score higher = more concealment). ORI defined as H×−log₂(W); H×(1−W) renamed Omission Exposure. Aggregate changed to unweighted means as implemented. H = 0 domains included. Worked UNCRC example added. Withdrawn: "Domain Score … higher = better governance". Divergence found in review and corrected under §4.1/§4.2. |

## Open items (not changed in v2.3)

- Threshold review (§4.2) for the ORI bands 1.5 and 3.0 and for the Risk Delta bands.
- Inter-rater reliability and systematic-bias testing of H and W assignments. Independent random error of ±0.1 on all inputs moves the UNCRC Delta by about ±2 points; a consistent bias of 0.1 in W moves it by about 5.
- Whether domains should carry unequal weights. Equal weighting allows high visibility in some domains to offset blindness in others.
