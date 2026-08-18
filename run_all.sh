#!/usr/bin/env bash
# Reproduce every analysis output from the files in this repository.
#
# Offline only: the retrieval steps (fetch_sources.py, search_topup.py,
# screen_candidates.py) and the synthetic coder panel (synthetic_coders.py) call the
# network, and their results are committed, so they are not run here. See the README.
#
# The committed contents of out/ are what the manuscript was built from, so an empty
# `git status --short out/` after this script is the reproduction check.
set -euo pipefail
cd "$(dirname "$0")"

step() { printf '\n== %s\n' "$1"; }

step "primary study: ADANCO output -> out/adanco_primary.json"
python3 extract_adanco.py

step "beta->r imputation scored against the observed correlations"
python3 calibrate_conversion.py

step "coding sheet and study table from the extracted correlation blocks"
python3 build_coding_sheet.py

step "random-effects models, Python"
python3 run_meta.py

if command -v Rscript >/dev/null 2>&1; then
    step "random-effects models, R/metafor (independent cross-check)"
    Rscript run_meta.R
else
    echo "!! Rscript not found: skipping the cross-check. Install R and metafor to run it." >&2
fi

step "manuscript tables and the forest plot"
python3 make_tables.py

if [ -f out/agreement.json ]; then
    step "synthetic coder panel: agreement and sensitivity"
    python3 analyse_agreement.py
    python3 panel_sensitivity.py
else
    echo "-- no out/synthetic_coding.json: skipping the panel analysis"
fi

printf '\n== done. `git status --short out/` should be empty.\n'
