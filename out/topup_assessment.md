# Top-up search — yield assessment

Search: OpenAlex, 10 queries pairing platform/topic terms with design markers implying a reported
association matrix (`search_topup.py`), 2015–2026, type=article. 51 unique candidates → 44 flagged
higher-education → 41 with retrievable OA PDF → 25 scored ≥ 10 on the screening heuristic
(`screen_candidates.py`) → 15 with parseable correlation blocks (`extract_matrices.py`).

Then read by hand. The heuristic over-recruits: TAM/UTAUT acceptance studies print beautiful
Fornell–Larcker tables whose constructs (perceived usefulness, effort expectancy, facilitating
conditions, social influence) are **not Moodle components**. Pooling those would repeat precisely the
error that produced the original manuscript.

## Accept — mappable to the five-component framework (7)

| DOI | Study | Mappable constructs | Pairs gained |
|---|---|---|---|
| `10.28945/4659` | *UTAUT and Usability Qualities…Saudi Tertiary Education* (2020), JITE:R | Information Quality → **Information**; **Instructional Assessment → Assessment**; E-learning System → Resources; System Learnability/Navigation/Visual Design → Resources | **Information–Assessment = 0.67**, Resources–Information = 0.58, Resources–Assessment = 0.69 |
| `10.19173/irrodl.v19i1.2886` | Nagy (2018), *Online Video Usage and Learning Satisfaction*, IRRODL | Video usage → Resources; Learner–teacher & learner–learner interaction → Communication; Learning satisfaction; Learning performance | Communication–Satisfaction 0.69/0.53, Resources–Satisfaction 0.44, Resources–Performance 0.25, Communication–Performance 0.12/0.22, Resources–Communication 0.25/0.33 |
| `10.28945/4360` | *What Drives Successful Social Media in Education and E-learning? Facebook vs Moodle* (2019), JITE:R | IS-Success: Information Quality, System Quality, User Satisfaction, Net Benefits (**use the Moodle survey only**) | Information–Resources, Information–Satisfaction, Resources–Satisfaction |
| `10.3991/ijim.v13i11.10300` | *Quality Determinants…Mobile Learning Platforms* (2019), iJIM | Information Quality, Content Quality, System Quality, Service Quality | Information–Resources 0.439 / 0.776 (component–component only; no mapped outcome) |
| `10.28945/4489` | *Variables Affecting E-Learning Services Quality in Indonesian Higher Education* (2020), JITE:R | Needs abbreviation decoding (LC, IN, US, TQ, LMSQ) before coding | TBD |
| `10.1371/journal.pone.0285315` | *Student satisfaction and academic efficacy during online learning* (2023), PLoS ONE, multi-country | **Course Content → Resources**, **Interaction → Communication**, Student engagement, Academic efficacy | TBD — confirm a correlation matrix exists (the parsed block was descriptive z-scores) |
| `10.19173/irrodl.v16i3.1984` | *Mobile LMS…learning satisfaction and achievement* (2015), IRRODL | Satisfaction, Learning achievement + quality constructs; abbreviations need decoding | TBD — **outside the 2018–2024 window** |

## Reject — matrix present but constructs not mappable (5)

`10.14742/ajet.2741` (TAM only) · `10.24059/olj.v24i3.2066` (self-efficacy/self-regulation) ·
`10.14742/ajet.7178` (UTAUT2, Google Classroom) · `10.29333/iji.2022.15157a` (self-determination +
UTAUT) · `10.24310/innoeduca.2023.v9i2.15647` (UTAUT only)

## ⚠ Dependency warning — three Saudi papers share an instrument

`10.28945/4659` (2020), `10.34105/j.kmel.2020.12.003` (2020) and `10.3991/ijet.v14i03.9732` (2019) report
the **identical twelve-construct set** (AU, BI, CQ, EOA, IA, LS, PEOU, PU, SI, SL, SN, VD) from Saudi
higher education. They are very likely the same or overlapping samples reported three times. **Include at
most one** (prefer `10.28945/4659`, which reports the full pooled matrix rather than gender/age
subgroups), and record the decision. This is exactly the non-independence the original manuscript did not
check for.

## Decisions still required

1. **Platform scope.** Several accepted studies cover LMS generally, or Google Classroom / mobile LMS /
   Facebook, not Moodle specifically. Either widen the claim to "LMS with Moodle as the reference case"
   and add platform as a moderator, or restrict to Moodle and lose roughly half the top-up.
2. **Year window.** The manuscript states 2018–2024. Two useful studies fall outside it (2015, 2016).
   Either extend to 2015–2025 and disclose the change, or drop them.

## Running pool

| Source | Count |
|---|---|
| Verified from the original 23 | 6 |
| Accepted from top-up (before dependency pruning) | 7 |
| **Working total** | **~12–13** |

Enough for a defensible random-effects synthesis with prediction intervals, and — for the first time —
enough to estimate **Assessment** relationships, which the submitted manuscript never reported at all.
Still thin for two-stage MASEM; the univariate route plus a `lavaan` harmonic-*N* path model is the
realistic fallback.
