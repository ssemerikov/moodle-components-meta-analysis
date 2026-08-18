#!/usr/bin/env python3
"""Calibrate the beta -> r imputation formula against ground truth.

Reviewer comment 1 asks us to state the conversion formulas and to treat the
conversion of partial coefficients into bivariate correlations as a limitation.
The primary study lets us do better than concede the point: ADANCO reports both
the PLS path coefficients AND the observed inter-construct correlations for the
same 985 cases, so the imputation can be scored against the truth it is meant to
approximate.

Formula under test -- Peterson & Brown (2005), J. Appl. Psychol. 90(1), 175-181:
    r_hat = .98 * beta + .05 * lambda,   lambda = 1 if beta >= 0 else 0
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def peterson_brown(beta):
    return 0.98 * beta + 0.05 * (1.0 if beta >= 0 else 0.0)


def main():
    with open(os.path.join(OUT, "adanco_primary.json")) as fh:
        d = json.load(fh)

    corr = {frozenset(k.split("|")): v for k, v in d["correlations"].items()}
    rows = []
    for path, beta in sorted(d["path_coefficients"].items()):
        iv, dv = path.split("->")
        key = frozenset((iv, dv))
        if key not in corr:
            continue
        r_true = corr[key]
        r_hat = peterson_brown(beta)
        rows.append(
            {
                "path": path,
                "beta": beta,
                "r_true": r_true,
                "r_imputed": r_hat,
                "error": r_hat - r_true,
                "abs_error": abs(r_hat - r_true),
                "sign_flip": (r_hat > 0) != (r_true > 0),
            }
        )

    err = np.array([r["error"] for r in rows])
    abserr = np.array([r["abs_error"] for r in rows])
    flips = sum(r["sign_flip"] for r in rows)
    rt = np.array([r["r_true"] for r in rows])
    rh = np.array([r["r_imputed"] for r in rows])

    summary = {
        "k_paths": len(rows),
        "mean_error": float(err.mean()),
        "mean_absolute_error": float(abserr.mean()),
        "max_absolute_error": float(abserr.max()),
        "sign_reversals": int(flips),
        "correlation_true_vs_imputed": float(np.corrcoef(rt, rh)[0, 1]),
        "rows": rows,
    }
    with open(os.path.join(OUT, "conversion_calibration.json"), "w") as fh:
        json.dump(summary, fh, indent=2)

    print(f"{'path':34s} {'beta':>8s} {'r_true':>8s} {'r_imput':>8s} {'error':>8s}  flip")
    print("-" * 76)
    for r in rows:
        print(
            f"{r['path']:34s} {r['beta']:8.4f} {r['r_true']:8.4f} "
            f"{r['r_imputed']:8.4f} {r['error']:+8.4f}  {'YES' if r['sign_flip'] else ''}"
        )
    print("-" * 76)
    print(f"k = {len(rows)} paths with a known bivariate counterpart")
    print(f"mean error            {err.mean():+.4f}")
    print(f"mean absolute error   {abserr.mean():.4f}")
    print(f"max absolute error    {abserr.max():.4f}  ({max(rows, key=lambda x: x['abs_error'])['path']})")
    print(f"sign reversals        {flips} of {len(rows)}")
    print(f"corr(true, imputed)   {np.corrcoef(rt, rh)[0, 1]:.4f}")
    print(f"\nwrote {OUT}/conversion_calibration.json")


if __name__ == "__main__":
    main()
