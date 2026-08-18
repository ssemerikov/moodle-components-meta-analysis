#!/usr/bin/env python3
"""Random-effects meta-analysis of the rebuilt coding sheet.

Fisher's z, REML between-study variance, Knapp-Hartung adjusted inference,
tau^2, 95% prediction intervals, Q and I^2, plus the measurement-modality
contrast. Results are written to out/results.json, which is the single source of
truth every number in the manuscript must match.

Independent of the R implementation in run_meta.R; the two are cross-checked.
"""
import csv
import json
import math
import os
from collections import defaultdict

from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def reml_tau2(y, v, tol=1e-10, maxit=500):
    """REML estimate of between-study variance.

    Fixed-point iteration on the REML estimating equation (Viechtbauer, 2005):

        tau^2 = sum(w_i^2 [(y_i - mu)^2 - v_i]) / sum(w_i^2)  +  1 / sum(w_i)

    with w_i = 1 / (v_i + tau^2). Cross-checked against metafor's rma(method="REML")
    in run_meta.R.
    """
    k = len(y)
    if k < 2:
        return 0.0
    t2 = max(0.0, statistics_var(y) - sum(v) / k)
    for _ in range(maxit):
        w = [1.0 / (vi + t2) for vi in v]
        sw = sum(w)
        sw2 = sum(wi ** 2 for wi in w)
        mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
        new = sum(wi ** 2 * ((yi - mu) ** 2 - vi)
                  for wi, yi, vi in zip(w, y, v)) / sw2 + 1.0 / sw
        new = max(0.0, new)
        if abs(new - t2) < tol:
            return new
        t2 = new
    return t2


def statistics_var(xs):
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def z2r(z):
    return math.tanh(z)


def meta(rows):
    """Random-effects model on Fisher z with Knapp-Hartung inference."""
    y = [r["fisher_z"] for r in rows]
    v = [r["se_z"] ** 2 for r in rows]
    k = len(y)
    t2 = reml_tau2(y, v)
    w = [1.0 / (vi + t2) for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw

    # Knapp-Hartung standard error
    if k > 1:
        q_kh = sum(wi * (yi - mu) ** 2 for wi, yi in zip(w, y)) / (k - 1)
        se = math.sqrt(max(q_kh, 1e-12) / sw)
        df = k - 1
        crit = stats.t.ppf(0.975, df)
    else:
        se = math.sqrt(1 / sw)
        crit = 1.96
        df = None

    lo, hi = mu - crit * se, mu + crit * se

    # heterogeneity on fixed weights
    wf = [1.0 / vi for vi in v]
    swf = sum(wf)
    muf = sum(wi * yi for wi, yi in zip(wf, y)) / swf
    Q = sum(wi * (yi - muf) ** 2 for wi, yi in zip(wf, y))
    dfQ = k - 1
    pQ = 1 - stats.chi2.cdf(Q, dfQ) if dfQ > 0 else float("nan")

    # I^2 as metafor defines it for a random-effects fit: tau^2 relative to
    # tau^2 plus the "typical" within-study variance (Higgins & Thompson, 2002,
    # eq. 9). The older (Q - df)/Q form is kept alongside it because the two
    # coincide only when the within-study variances are equal, and reporting one
    # while cross-checking against the other would flag a definitional
    # difference as an implementation bug.
    swf2 = sum(wi ** 2 for wi in wf)
    denom = swf ** 2 - swf2
    s2 = (k - 1) * swf / denom if denom > 0 else float("nan")
    I2 = 100 * t2 / (t2 + s2) if s2 == s2 and (t2 + s2) > 0 else 0.0
    I2_q = max(0.0, (Q - dfQ) / Q * 100) if Q > 0 and dfQ > 0 else 0.0

    # 95% prediction interval
    if k > 2:
        pi_se = math.sqrt(t2 + se ** 2)
        pcrit = stats.t.ppf(0.975, k - 2)
        pi_lo, pi_hi = mu - pcrit * pi_se, mu + pcrit * pi_se
    else:
        pi_lo = pi_hi = float("nan")

    p = 2 * (1 - stats.t.cdf(abs(mu / se), df)) if df else float("nan")
    return dict(
        k=k, n_total=sum(r["n"] for r in rows),
        r=round(z2r(mu), 4), ci_low=round(z2r(lo), 4), ci_high=round(z2r(hi), 4),
        tau2=round(t2, 4), tau=round(math.sqrt(t2), 4),
        Q=round(Q, 3), df=dfQ, p_Q=round(pQ, 5) if dfQ > 0 else None,
        I2=round(I2, 2), I2_q_based=round(I2_q, 2),
        pi_low=round(z2r(pi_lo), 4) if k > 2 else None,
        pi_high=round(z2r(pi_hi), 4) if k > 2 else None,
        p_value=round(p, 5) if df else None,
        studies=[r["study_key"] for r in rows],
    )


def main():
    rows = []
    with open(os.path.join(HERE, "coding_sheet.csv")) as fh:
        for r in csv.DictReader(fh):
            r["n"] = int(r["n"]); r["tier"] = int(r["tier"])
            r["fisher_z"] = float(r["fisher_z"]); r["se_z"] = float(r["se_z"]); r["r"] = float(r["r"])
            rows.append(r)

    by_rel = defaultdict(list)
    for r in rows:
        by_rel[r["relationship"]].append(r)

    results = {"all": {}, "tier1_only": {}, "by_modality": {}}
    for rel, rs in sorted(by_rel.items(), key=lambda kv: -len(kv[1])):
        if len(rs) >= 2:
            results["all"][rel] = meta(rs)
        t1 = [r for r in rs if r["tier"] == 1]
        if len(t1) >= 2:
            results["tier1_only"][rel] = meta(t1)
        # modality contrast
        groups = defaultdict(list)
        for r in rs:
            groups[r["measurement_modality"]].append(r)
        if len(groups) > 1 and all(len(g) >= 1 for g in groups.values()):
            results["by_modality"][rel] = {
                m: dict(k=len(g), r=round(z2r(sum(x["fisher_z"] for x in g) / len(g)), 4))
                for m, g in groups.items()
            }

    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=2)

    print(f"{'relationship':34s} {'k':>2s} {'N':>6s} {'r':>7s} {'95% CI':>18s} "
          f"{'tau2':>6s} {'I2':>6s} {'95% PI':>18s}")
    print("-" * 108)
    for rel, m in results["all"].items():
        pi = f"[{m['pi_low']:+.2f},{m['pi_high']:+.2f}]" if m["pi_low"] is not None else "        --       "
        print(f"{rel:34s} {m['k']:2d} {m['n_total']:6d} {m['r']:+7.3f} "
              f"[{m['ci_low']:+.3f},{m['ci_high']:+.3f}] {m['tau2']:6.3f} {m['I2']:5.1f}% {pi:>18s}")
    print("-" * 108)
    print("\nSingle-study relationships (k=1, cannot be pooled):")
    for rel, rs in by_rel.items():
        if len(rs) == 1:
            print(f"  {rel:34s} r={rs[0]['r']:+.3f}  ({rs[0]['study_key']}, N={rs[0]['n']})")
    print("\nModality contrast (mean r by measurement modality):")
    for rel, g in results["by_modality"].items():
        parts = "  ".join(f"{m}: k={d['k']} r={d['r']:+.3f}" for m, d in sorted(g.items()))
        print(f"  {rel:34s} {parts}")
    print(f"\n-> {OUT}/results.json")


if __name__ == "__main__":
    main()
