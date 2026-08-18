# Construct mapping rules

Written **before** coding, so that mappings cannot be fitted to results. Every row in
`coding_sheet.csv` carries the `mapping_rule_id` applied and the page/table it came from.

## The target framework

Five components (Fadieieva & Semerikov, 2024): **Information, Resources, Activities, Communication,
Assessment**. Four outcomes: **Academic performance, Engagement, Satisfaction, Skills development**.

## Admissibility

A study contributes an effect size only if it reports a **bivariate association** (Pearson *r*, a
correlation matrix, or a Fornell–Larcker off-diagonal) between two constructs that map to the framework
under the rules below. Excluded by design:

- group-difference designs (pre/post, experimental, quasi-experimental) — they estimate a different
  quantity;
- prediction/classification studies (neural networks, deep learning) reporting only accuracy;
- purely qualitative studies;
- studies reporting only partial coefficients with no bivariate table (a β alone is *not* admissible
  after the calibration in `out/conversion_calibration.json`, which found 3 sign reversals in 10 paths).

## Mapping rules

| id | Reported construct | Maps to | Rationale |
|---|---|---|---|
| **M1** | Information quality; course information; course module / study guide; announcements | Information | Descriptive/orienting course material |
| **M2** | Content quality; learning content; learning resources; course materials; online library; educational video usage; system quality; e-learning system quality | Resources | Materials and the platform surface that delivers them |
| **M3** | System interactivity; interactive activities; quiz attempts; assignment submissions; activity completion | Activities | Tasks the learner performs |
| **M4** | Communicativeness; interaction (generic); student–instructor interaction; learner–teacher interaction; tutor–learner and learner–learner interaction; forums; teaching quality where operationalised as instructor responsiveness | Communication | Interpersonal exchange |
| **M5** | Instructional assessment; feedback; grading; assessment quality | Assessment | Evaluation of learning |
| **M6** | Satisfaction; user satisfaction; learning satisfaction | Satisfaction (outcome) | — |
| **M7** | Academic performance; achievement; final exam score; learning performance; performance outcome; net benefits where operationalised as learning gains | Academic performance (outcome) | — |
| **M8** | Engagement; participation; actual use where operationalised as behavioural engagement | Engagement (outcome) | — |

## Constructs that are NOT mappable (do not code)

Perceived usefulness · perceived ease of use · behavioural intention · continuance intention ·
attitude · effort/performance expectancy · facilitating conditions · social influence · subjective
norms · self-efficacy · computer anxiety · habit · hedonic motivation · autonomy/relatedness/competence.

These are **acceptance and disposition** constructs, not properties of the course environment. The
submitted manuscript's high heterogeneity is partly attributable to treating such constructs as
components; repeating that would defeat the purpose of the rebuild.

## Ambiguity rules

- **A1 — student–content interaction** maps to Resources (M2), not Activities: the referent is material,
  not task. Recorded as a judgement call; a sensitivity analysis reassigns it to Activities.
- **A2 — "interaction" unqualified** maps to Communication (M4).
- **A3 — usability facets** (learnability, navigation, visual design) map to Resources (M2) only when the
  study frames them as properties of the delivered environment; otherwise not coded.
- **A4 — teaching quality** maps to Communication (M4) only where items concern instructor
  responsiveness/interaction; where items concern material design it maps to Information (M1).
- **A5 — actual use / usage frequency** maps to Engagement (M8) only where the study frames it as
  behavioural engagement; never to a component.

## Independence rules

- **I1** — one effect size per study per construct pair. Multiple indicators of the same pair are
  averaged within study before pooling.
- **I2** — samples from the same institution, instrument and period count as **one** study. Applies to:
  (a) the KSPU family — Fadieieva & Semerikov (2024), *Smart Learning Environments* (2025, 3,684
  courses) and *Discover Education* (2026, 985 courses) all draw on the same university's Moodle data
  and enter **once**, via the ADANCO matrix, with the other two cited as corroboration;
  (b) the Saudi twelve-construct family — `10.28945/4659`, `10.34105/j.kmel.2020.12.003` and
  `10.3991/ijet.v14i03.9732` report an identical instrument and enter **once** (`10.28945/4659`).
- **I3** — where a study reports subgroup matrices only (e.g. by gender), subgroup correlations are
  pooled to a study-level estimate via Fisher's *z* weighted by subgroup *n*.

## Platform tiers (author decision, 2026-08-17)

- **Tier 1 (Moodle core)** — the platform studied is Moodle. Carries the headline analysis.
- **Tier 2 (LMS sensitivity)** — Blackboard, Google Classroom, mobile LMS, or LMS-generic. Reported as a
  pre-specified sensitivity analysis testing whether Tier-1 estimates hold.

Window: **2015–2025**, widened from the submitted 2018–2024 and disclosed in Methods and in the response
letter.

## Coding provenance — state this accurately in the manuscript

Coding for this revision was performed by **one coder** (an AI assistant working under author
supervision), with every value traceable to a named table in a named paper via `coding_sheet.csv`, and
an automated re-extraction check. The submitted manuscript's claim of "two independent researchers …
89% initial agreement, 100% after discussion" describes a process for which no record exists and
**must not be repeated**. Either the authors independently re-code a sample and report the real
agreement, or the Methods state the single-coder procedure and list it as a limitation.
