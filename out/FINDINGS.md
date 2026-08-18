# Rebuilt meta-analysis — results

11 studies, 48 effect sizes, coded under `mapping_rules.md`, pooled with random-effects REML on Fisher's
*z* with Knapp–Hartung inference. **Two independent implementations agree to three decimal places** on
*r*, CI and τ² (`run_meta.py` vs `run_meta.R`/metafor 5.0-1); metafor's I² and prediction intervals are
canonical where the two differ slightly (different typical-variance formula).

## Pooled estimates

| Relationship | k | N | r | 95% CI | τ² | I² | 95% PI |
|---|---|---|---|---|---|---|---|
| Resources–Satisfaction | 5 | 1,058 | **+0.548** | [+0.414, +0.659] | 0.014 | 73.3% | **[+0.19, +0.78]** |
| Information–AcademicPerformance | 3 | 548 | +0.572 | [+0.148, +0.818] | 0.034 | 85.4% | [−0.97, +1.00] |
| Resources–Communication | 6 | 2,050 | +0.521 | [+0.309, +0.684] | 0.055 | 94.1% | [−0.13, +0.86] |
| Communication–Satisfaction | 4 | 915 | +0.507 | [+0.198, +0.725] | 0.046 | 90.7% | [−0.45, +0.92] |
| Resources–AcademicPerformance | 5 | 761 | +0.502 | [+0.289, +0.668] | 0.033 | 82.6% | [−0.10, +0.83] |
| Information–Resources | 6 | 2,438 | +0.486 | [+0.241, +0.673] | 0.071 | 96.2% | [−0.26, +0.87] |
| Communication–AcademicPerformance | 3 | 494 | +0.492 | [−0.410, +0.907] | 0.147 | 95.6% | [−1.00, +1.00] |
| Information–Communication | 3 | 1,390 | +0.451 | [−0.551, +0.921] | 0.196 | 98.4% | [−1.00, +1.00] |
| Information–Satisfaction | 2 | 398 | +0.628 | [−0.119, +0.921] | 0.004 | 40.8% | — |
| Information–Assessment | 2 | 1,590 | +0.580 | [−0.835, +0.987] | 0.042 | 96.9% | — |
| Resources–Assessment | 2 | 1,590 | +0.416 | [−1.000, +1.000] | 0.327 | 99.6% | — |

**Only one relationship has a prediction interval excluding zero: Resources–Satisfaction.** That is the
sole estimate the data license as a *cross-institutional* claim in the sense the title promises. Every
other interval admits a null or negative effect in a new setting.

## The three headline relationships do not survive

The submitted manuscript's central claim is three "stable cross-institutional relationships". Rebuilt:

| Claimed | Submitted | Rebuilt |
|---|---|---|
| Activities–Communication | r = 0.78, k = 18, N = 4,487 | **k = 1** — Fadieieva/KSPU alone, r = 0.785 |
| Resources–Activities | r = 0.49, k = 17 | **k = 1** — Fadieieva/KSPU alone, r = 0.493 |
| Information–Assessment | r = 0.45, k = 15 | k = 2, r = 0.580, CI [−0.835, +0.987] — **not significant** |

Two of the three are single-study findings from the authors' own data; the third cannot be distinguished
from zero. They are not cross-institutional results.

## Why: the literature has no "Activities" construct

Every relationship involving **Activities** rests on k = 1:

| Relationship | k | Source |
|---|---|---|
| Information–Activities | 1 | KSPU, r = +0.029 |
| Resources–Activities | 1 | KSPU, r = +0.493 |
| Activities–Communication | 1 | KSPU, r = +0.785 |
| Activities–Assessment | 1 | KSPU, r = −0.006 |
| Communication–Assessment | 1 | KSPU, r = +0.004 |
| Activities–Satisfaction | 1 | Rabaa'i 2021 (systems interactivity), r = +0.701 |
| Activities–AcademicPerformance | 1 | Aida 2023 (quiz attempts), r = +0.630 |

Survey-based LMS research overwhelmingly measures *acceptance* (perceived usefulness, intention) and
*quality* (information/system/service), not what students **do**. Activities is visible almost only in
behavioural-trace data. This is a substantive, publishable gap — and it explains why the original
synthesis could not have had 17–18 studies for these pairs.

## The measurement-modality split

| Relationship | Behavioural trace | Self-report |
|---|---|---|
| Information–Communication | −0.016 (k=1) | +0.631 (k=2) |
| Information–Resources | +0.108 (k=1) | +0.551 (k=5) |
| Resources–Assessment | +0.038 (k=1) | +0.690 (k=1) |
| Resources–Communication | +0.338 (k=1) | +0.551 (k=5) |
| Resources–AcademicPerformance | +0.380 (k=1) | +0.522 (k=4) |
| Information–Assessment | +0.475 (k=1) | +0.670 (k=1) |

Self-report exceeds behavioural trace in **every** relationship where both exist. Log data and
questionnaires are not measuring the same thing under the same names — the substantive answer to
reviewer comment 2, and a better explanation of I² > 90% than any moderator list. Caveat: the trace
stratum is currently k = 1 per cell (KSPU plus Aida), so this is a hypothesis with strong support, not
an estimated moderator effect. It should be reported as a contrast with that limitation stated.

## Conversion calibration (reviewer comment 1)

Peterson & Brown (2005) *r* = .98β + .05λ scored against ground truth on the KSPU data, where both the
path coefficients and the observed correlations are available for the same 985 cases:

- mean absolute error **0.091**, max **0.397**
- **3 sign reversals in 10 paths** — Resources→Communication imputes to −0.06 where the true correlation
  is **+0.34**
- corr(true, imputed) = 0.895, which flatters the method: the average looks fine while individual
  imputations reverse direction

This is why the rebuilt sheet admits **only directly reported bivariate statistics** and no β-derived
values.

## What the paper can now claim

1. **Resources is the hub.** It is the only component with robust links to satisfaction (r = .55, PI
   excludes zero), performance (r = .50) and the other components.
2. **A cross-institutional model cannot be estimated for Activities** on current evidence.
3. **Measurement modality, not context, is the main axis of heterogeneity.**
4. Assessment is nearly unstudied outside behavioural-trace work — 2 estimates, both unstable.

That is a defensible, interesting paper. It is not the paper that was submitted.

---

## Synthetic coder panel (complete: 336/336, zero unparsed)

Four cloud models (gpt-oss:120b/OpenAI, gemma4/Google, minimax-m3/MiniMax, nemotron-3-ultra/NVIDIA)
re-coded all 42 constructs twice — once with the mapping rules in the prompt, once with only the
category definitions.

| Condition | Agreement with primary coding | Fleiss' κ among models |
|---|---|---|
| rules | 0.95 – 1.00 | 0.96 |
| blind | 0.69 – 0.71 | **0.84** |

The `rules` figure overstates the case: the rules name **36 of 42** constructs verbatim, so that
condition is mostly lookup. On the 6 they do not name, the panel matched the primary coding on 23
of 24 judgements.

**The important result is the blind row.** Agreement with our coding drops, but agreement *among the
models* stays high — they converged on a coherent rival reading rather than dissenting at random.
That is a sharper objection than noise, and a second human coder trained on our rules could not have
produced it.

### The 14 dissents fall into 4 families

| Family | Alternative reading | n | Verdict |
|---|---|---|---|
| F1 | "Information quality" is content, not orienting material (Information → Resources) | 5 | contested |
| F2 | A measure of use is engagement, not the component used | 5 | substantive |
| F3 | Whole-system quality constructs are out of scope (→ NotMappable) | 3 | contested |
| F4 | Final exam score is a component, not an outcome | 1 | rejected — category error |

### What the rival coding does to the headline

| Scenario | Resources–Satisfaction |
|---|---|
| primary coding | k=5, r=0.55, CI [0.41, 0.66], **PI [+0.19, +0.78]** |
| F2 restricted to behavioural-trace items | k=5, r=0.55, CI [0.41, 0.66], **PI [+0.19, +0.78]** |
| F2 restricted to self-report usage items | k=3, r=0.60, CI [0.44, 0.73], PI [−0.30, +0.94] |
| substantive only (5 dissents) | k=3, r=0.60, CI [0.44, 0.73], PI [−0.30, +0.94] |
| substantive + contested (13 dissents) | k=3, r=0.62, CI [0.54, 0.69], **PI [+0.34, +0.80]** |

**The point estimate is robust (0.55–0.62 everywhere). The prediction interval is not.** The panel's
strongest argument — a logged count of what a student did measures behaviour, not material — applies
to genuine trace measures, and the only two in the pool belong to a study that contributes nothing to
this relationship. Extending the same reasoning to *self-report* constructs (Nagy's video-usage items,
Yilmaz's student–content interaction) drops k to 3 and the interval crosses zero.

We keep the primary coding — modality is recorded as a separate variable precisely so a component can
be compared across how it is measured, and rule A1 was fixed before coding — but the paper now states
the finding conditionally (§4.6). That a single pre-registered coding choice decides whether the
field's most robust relationship generalises is itself a finding about the state of the evidence.
