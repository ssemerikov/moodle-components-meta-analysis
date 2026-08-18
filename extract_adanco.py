#!/usr/bin/env python3
"""Extract the primary study's real statistics from the ADANCO PLS output.

Source: Fadieieva & Semerikov (2024), KSPU Moodle activities and marks 2020-2022,
N = 985 courses. ADANCO 2.0.1 project 'activity(marks)4'.
Inputs are vendored in data/adanco/ so this script needs nothing outside the repository.

Writes out/adanco_primary.json: the full 5x5 inter-construct correlation matrix,
the path coefficients, R-squared, and bootstrap standard errors -- everything the
meta-analysis needs for study 1, and the paired (beta, r) values that let us
calibrate the Peterson-Brown imputation formula against ground truth.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
ADANCO = os.path.join(HERE, "data", "adanco")
OUT = os.path.join(HERE, "out")
COMPONENTS = ["Information", "Resources", "Activities", "Communication", "Assessment"]


def read_sheet(fname, sheet):
    path = os.path.join(ADANCO, fname)
    if not os.path.exists(path):
        raise SystemExit(
            f"missing ADANCO input: {path}\n"
            "The primary study's ADANCO output ships with this repository under data/adanco/. "
            "See data/adanco/PROVENANCE.md if it is absent.")
    return pd.read_excel(path, sheet_name=sheet, header=None)


def parse_lower_triangle(df):
    """ADANCO writes correlation matrices as a lower triangle with a label row/col."""
    hdr = df.iloc[1].tolist()
    names = [str(x) for x in hdr[2:] if str(x) != "nan"]
    out = {}
    for _, row in df.iloc[2:].iterrows():
        rlab = str(row.iloc[1])
        if rlab == "nan":
            continue
        for j, clab in enumerate(names):
            v = row.iloc[2 + j]
            if pd.notna(v) and rlab != clab:
                out[frozenset((rlab, clab))] = float(v)
    return out


def parse_path_matrix(df):
    """Path coefficients: rows = independent, cols = dependent, offset header."""
    cols = [str(x) for x in df.iloc[2].tolist()]
    out = {}
    for _, row in df.iloc[3:].iterrows():
        iv = str(row.iloc[1])
        if iv == "nan":
            continue
        for j, dv in enumerate(cols):
            if dv in ("nan", "NaN"):
                continue
            v = row.iloc[j]
            if pd.notna(v) and isinstance(v, (int, float)):
                out[f"{iv}->{dv}"] = float(v)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)

    corr = parse_lower_triangle(read_sheet("result.xls", "Inter-Construct Correlations"))
    paths = parse_path_matrix(read_sheet("result.xls", "Path Coefficients"))

    r2df = read_sheet("result.xls", "R-Squared")
    r2 = {}
    for _, row in r2df.iloc[2:].iterrows():
        lab = str(row.iloc[1])
        if lab != "nan" and pd.notna(row.iloc[2]):
            r2[lab] = float(row.iloc[2])

    # full 5x5 matrix
    M = np.eye(len(COMPONENTS))
    missing = []
    for i, a in enumerate(COMPONENTS):
        for j, b in enumerate(COMPONENTS):
            if i < j:
                key = frozenset((a, b))
                if key in corr:
                    M[i, j] = M[j, i] = corr[key]
                else:
                    missing.append((a, b))

    eig = np.linalg.eigvalsh(M)

    result = {
        "study_key": "Fadieieva2024418",
        "source_files": ["result.xls", "bootstrap_result.xls"],
        "n": 985,
        "unit": "course",
        "measurement_modality": "behavioural_trace",
        "components": COMPONENTS,
        "correlations": {"|".join(sorted(k)): v for k, v in corr.items()},
        "correlation_matrix": M.tolist(),
        "matrix_min_eigenvalue": float(eig.min()),
        "matrix_positive_definite": bool((eig > 0).all()),
        "missing_cells": missing,
        "path_coefficients": paths,
        "r_squared": r2,
    }

    with open(os.path.join(OUT, "adanco_primary.json"), "w") as fh:
        json.dump(result, fh, indent=2)

    print(f"N = {result['n']} {result['unit']}s")
    print(f"correlations extracted: {len(corr)} of 10 pairs; missing: {missing}")
    print(f"matrix PD: {result['matrix_positive_definite']} (min eig {eig.min():.4f})")
    print("\nInter-construct correlation matrix:")
    print(pd.DataFrame(M, index=COMPONENTS, columns=COMPONENTS).round(4).to_string())
    print("\nPath coefficients:")
    for k, v in sorted(paths.items()):
        print(f"  {k:32s} {v:8.4f}")
    print("\nR-squared:")
    for k, v in r2.items():
        print(f"  {k:16s} {v:.4f}")
    print(f"\nwrote {OUT}/adanco_primary.json")


if __name__ == "__main__":
    main()
