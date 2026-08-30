# What survives cross-institutional synthesis?

**Resources, satisfaction and the measurement-modality problem in research on Moodle course design**

Reproduction package for a meta-analysis of Moodle components and student outcomes, submitted to
*Educational Research for Policy and Practice* (Springer), MS ERPP-D-25-00123.

Semerikov, S. O., Nechypurenko, P. P., Vakaliuk, T. A., Mintii, I. S., & Fadieieva, L. O.

Everything here runs offline. The scripts, the coding sheet, the analysis output and the primary study's
ADANCO project files are all in this repository; no step reads anything outside it.

## The finding, and its condition

Of the relationships the five-component framework predicts, **one survives a prediction-interval test**.
Every relationship pooled from at least four samples (`out/results_R.json`):

| Relationship | *k* | *N* | *r* | 95% CI | 95% PI |
|---|---|---|---|---|---|
| **Resources–Satisfaction** | 5 | 1,058 | **0.55** | [0.41, 0.66] | **[0.19, 0.78]** |
| Resources–Communication | 6 | 2,050 | 0.52 | [0.31, 0.68] | [−0.13, 0.86] |
| Communication–Satisfaction | 4 | 915 | 0.51 | [0.20, 0.72] | [−0.45, 0.92] |
| Resources–Academic performance | 5 | 761 | 0.50 | [0.29, 0.67] | [−0.10, 0.83] |
| Information–Resources | 6 | 2,438 | 0.49 | [0.24, 0.67] | [−0.26, 0.87] |

A confidence interval says where the *average* lies; a prediction interval says what the *next institution*
should expect. Only Resources–Satisfaction has one that excludes zero. Three further relationships rest on
three samples each — Information–Academic performance (0.57), Communication–Academic performance (0.49),
Information–Communication (0.45) — and each has a prediction interval spanning almost the whole range of
*r*, which is the point rather than a footnote to it. Every relationship involving
**Activities rests on a single sample**, because the survey literature measures acceptance of a system
rather than what students do in it.

**The estimate is conditional and the paper says so.** `panel_sensitivity.py` re-pools the data under a
rival coding: the point estimate holds (0.55–0.62 under every recoding tried, including one that moves 13
of 42 construct assignments), but the prediction interval does not. Reclassifying self-reported use of
course material as engagement drops *k* to 3 and widens the interval to [−0.30, 0.94]. Do not quote the
headline unconditionally.

## Quick start

```bash
pip install -r requirements.txt          # numpy, pandas, scipy, requests, xlrd
Rscript -e 'install.packages("metafor")' # plus jsonlite, for the cross-check
./run_all.sh                             # the whole offline chain, ~30 s
```

`run_all.sh` regenerates every file in `out/` from `coding_sheet.csv` and `data/adanco/`. The committed
outputs are the ones the manuscript was built from, so `git diff` after a run is the reproduction check:
it should be empty.

## The pipeline

| Script | Reads | Writes | Network |
|---|---|---|---|
| `extract_adanco.py` | `data/adanco/result.xls` | `out/adanco_primary.json` | no |
| `calibrate_conversion.py` | `out/adanco_primary.json` | `out/conversion_calibration.json` | no |
| `fetch_sources.py` | DOI list in the script | `sources/`, `out/retrieval_log.json` | **yes** |
| `search_topup.py` | OpenAlex | `out/search_candidates.json` | **yes** |
| `screen_candidates.py` | `out/search_candidates.json` | `sources_topup/`, `out/topup_screen.json` | **yes** |
| `extract_matrices.py` | `txt/`, `txt_topup/` | `out/matrix_blocks.txt` | no |
| `build_coding_sheet.py` | `out/matrix_blocks.txt` | `coding_sheet.csv`, `out/studies.json` | no |
| `run_meta.py` | `coding_sheet.csv` | `out/results.json` | no |
| `run_meta.R` | `coding_sheet.csv` | `out/results_R.json` | no |
| `synthetic_coders.py` | `out/coding_items.json` | `out/synthetic_coding.json` | **yes** (Ollama Cloud) |
| `analyse_agreement.py` | `out/synthetic_coding.json` | `out/agreement.json`, `agreement_table.tex` | no |
| `panel_sensitivity.py` | `coding_sheet.csv`, `out/agreement.json` | `out/panel_sensitivity*.{json,tex}` | no |
| `make_tables.py` | `out/results*.json` | `out/tables.tex` | no |
| `make_supplement.py` | all of `out/` | the article's online supplement | no |
| `check_numbers.py` | the manuscript, `out/` | verification report | no |
| `make_anon_bib.py` | the manuscript's `references.bib` | its blinded counterpart | no |

The four network steps are retrieval, not analysis. Their results are committed, so the chain reproduces
without them — `run_all.sh` skips them.

The last two read the manuscript, which is not part of this repository; in a standalone clone they
explain that and exit 0 rather than fail. Neither is in `run_all.sh`.

## Data

`data/adanco/` holds the ADANCO 2.0.1 output for the primary study (Fadieieva & Semerikov, 2024): the KSPU
Moodle activities-and-marks dataset, **985 courses**, 2020–2022. `data/adanco/PROVENANCE.md` documents each
file, and `data/CHECKSUMS.sha256` fixes their contents. The dataset is also deposited at
<https://doi.org/10.5281/zenodo.10938019>.

That file matters twice. It carries both the PLS path coefficients and the observed correlations for the
same 985 cases, which makes it the calibration set for the β→*r* imputation the previous version of this
review relied on. Scored against the correlations it approximates, the imputation has a mean absolute error
of 0.091, a maximum of 0.397, and **reverses the sign of 3 of 10 paths**. That is why this synthesis admits
only directly reported bivariate statistics.

`coding_sheet.csv` is the evidence base: 48 effect sizes from 11 independent samples, each row carrying the
construct names as the source printed them, the mapping rule applied, the source values and the source
table. The rules are in `mapping_rules.md` and were **written before coding**, so they could not be fitted
to the results.

## Two conventions, pinned deliberately

1. **Prediction intervals use *t* with k−2 degrees of freedom** (Higgins et al. 2009; IntHout et al. 2016).
   `metafor`'s `predict()` defaults to k−1, which is narrower; `run_meta.R` overrides it. The difference
   moves the headline interval from [0.19, 0.78] to [0.24, 0.76].
2. ***I*² uses the τ²/(τ²+s²) form** in both implementations. The older (Q−df)/Q value is kept alongside as
   `I2_q_based`; the two differ by up to 3 points, and mixing them makes a definitional difference look like
   an implementation bug.

`run_meta.py` and `run_meta.R` are deliberately independent implementations of the same models. They agree
to three decimals (largest discrepancy 4.9e−05) on every pooled estimate, confidence limit, τ² and
prediction limit. That agreement is the check on both, and `out/results_R.json` is canonical.

## Single coder, and what was done about it

Coding was carried out by one coder. Rather than claim a dual-coding process that did not happen,
`synthetic_coders.py` tests whether the published rules are *reproducible*: four language models from four
developers re-code every construct twice — once with the mapping rules in the prompt, once with only the
category definitions.

With the rules supplied, agreement is 0.95–1.00 (Fleiss' κ = 0.96) — but the rules name 36 of 42 constructs
verbatim, so that condition is mostly lookup, and `analyse_agreement.py` reports the 6 inferential cases
separately. Blind, agreement with the primary coding falls to 0.69–0.71 while agreement *among the models*
stays high (Fleiss' κ = 0.84): the panel converged on a coherent rival reading rather than dissenting at
random. That rival reading is what `panel_sensitivity.py` then re-pools.

## What is not here

**Full texts of the reviewed studies.** Their licences differ and they are not ours to redistribute.
`fetch_sources.py` and `screen_candidates.py` carry every DOI and download URL and
`out/retrieval_log.json` records what each attempt returned, so the corpus can be rebuilt:

```bash
python3 fetch_sources.py && python3 search_topup.py && python3 screen_candidates.py
```

`out/matrix_blocks.txt` keeps the correlation-table extracts the coding sheet was built from, so every coded
value can be checked against its source table without the PDFs.

**The manuscript.** This repository is the analysis, not the paper.

## Licence

Code MIT (`LICENSE`). Data and analysis output — `coding_sheet.csv`, `out/`, `data/` — CC BY 4.0,
consistent with the Zenodo deposit. If you use either, cite the paper (`CITATION.cff`).
