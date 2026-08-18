# Full-text screening of the 23 claimed included studies

Basis: full texts retrieved into `sources/`, converted with `pdftotext` into `txt/`, then read.
A study can contribute to this meta-analysis only if it reports a **bivariate association** (correlation
matrix, Fornell–Larcker table, or reported *r*) between constructs mappable to the five-component
framework. Group-difference designs (pre/post, experimental, cluster, predictive) estimate a different
quantity and cannot enter a correlation synthesis.

Status as of 2026-08-17.

## A. Usable — real, mappable coefficients in hand (6)

| Study | N | Unit | Modality | What it reports | Pairs available |
|---|---|---|---|---|---|
| **Fadieieva2024418** (KSPU) | 985 | courses | behavioural trace | Complete 5×5 inter-construct correlation matrix + path coefficients + bootstrap SEs (ADANCO) | all 10 |
| **Damnjanovic2015496** | 255 | students | self-report | 8×8 Fornell–Larcker matrix (BEHINT, COMM, FORMAT, INFQUAL, PEROUTC, PERUSEF, SATISF, SYSQUAL) + structural *t*-values | ~9 |
| **Rabaa'i2021397** | 387 | students | self-report | 11×11 Fornell–Larcker matrix (ATT, CAX, CON, CI, EE, FC, PE, SAT, SEF, SN, SIN) + path coefficients | ~6 |
| **Yilmaz2023** | 212 | students | self-report | 12-variable correlation matrix + SEM paths (e-learning readiness, interaction sub-scales, satisfaction) | ~5 |
| **Muibi2024** | 150 | students | self-report | 7×7 Pearson matrix (Moodle, Blackboard, online library, course module/study guide, tutor–learner interaction, access times, achievement) | ~6 |
| **Aida2023** | 124 | students | behavioural trace | Pearson *r* between Moodle log measures (videos viewed, quiz attempts, interactions) and final exam score | ~3 |

## B. Retrieved, but the design cannot yield a component correlation (9)

| Study | Design found in full text |
|---|---|
| Althunibat2023 | Qualitative interview study (22 mentions of "interview"); Table 1 itself codes it "Qualitative analysis" |
| Costa2023 | Survey + thematic analysis of PBL experience; no correlation matrix |
| Poondej201956 | Gamification pre/post comparison |
| Bradley2023 | Survey + thematic; satisfaction reported descriptively |
| Somabut2024 | ICT-readiness case study, survey + qualitative |
| Guinez-Molinos2024 | Qualitative — interviews and focus groups |
| Yurtkan2023 | Neural-network prediction study |
| Eltahir2024 | Quasi-experimental, experimental vs control |
| Zainil2023 | Pre/post development study — **and primary-school pupils** (violates criterion 5) |

## C. Excluded on screening — should not be in the pool at all (5)

| Study | Reason |
|---|---|
| **Alshahrani2022** | Not a Moodle study: *Implementation of a Blockchain System Using Improved Elliptic Curve Cryptography…*. Table 1 codes it "Saudi Arabia, 178, Engineering, SEM" |
| **Li2024** | K-12 (its own abstract); violates criterion 5. Table 1 codes it "Secondary" |
| **Wang2024** | K-12 after-school, longitudinal cluster analysis |
| **Rizwan2025** | MOOC deep-learning prediction study; Table 1 mis-describes it as "Meta-analysis" |
| **Kalaitzopoulou2023** | Single-module formative-feedback study, n = 45; does not measure the five components |

## D. Not yet retrieved (3)

| Study | Prospects |
|---|---|
| **Shah2024** | SEM, N = 832; information/system/service/instructor quality → satisfaction/performance. **Most promising outstanding study** |
| **Nguyen20243638** | LMS assessment → motivation/achievement; may be correlational |
| **Dahlke2024** | Cross-sectional nursing survey; likely descriptive |

## Tally

- Usable now: **6**
- Best case if all three outstanding studies deliver: **9**
- Cannot support the manuscript's claim of *k* = 11–18 per relationship and *N* = 4,487.

## The finding that emerged from screening

Across every relationship where both modalities are represented, **self-report estimates exceed
behavioural-trace estimates**, systematically:

| Relationship | Behavioural trace | Self-report | Gap |
|---|---|---|---|
| Information–Communication | −0.016 (KSPU) | +0.588 (Damnjanović), +0.671 (Muibi) | +0.646 |
| Information–Resources | +0.108 (KSPU) | +0.655 (Damnjanović), +0.355 (Muibi) | +0.397 |
| Resources–Communication | +0.338 (KSPU) | +0.555 (Damnjanović), +0.494 (Muibi) | +0.186 |

This is a real, defensible result and the substantive answer to reviewer comment 2: the *I*² values are
extreme because the pool mixes two literatures that measure different things under the same names.
Note also that the manuscript's Table 2 values for these three relationships (−0.03, +0.11, +0.31) track
the **behavioural-trace column**, not any average of the two.
