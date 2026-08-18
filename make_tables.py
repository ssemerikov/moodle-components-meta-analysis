#!/usr/bin/env python3
"""Generate the manuscript's LaTeX tables and the forest plot from results.

Emits out/tables.tex. Every numeric value in the manuscript is produced here from
results_R.json / coding_sheet.csv / conversion_calibration.json, so check_numbers.py
can verify the .tex against the analysis output.
"""
import csv
import json
import os
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

LABEL = {
    "Information-Resources": "Information--Resources",
    "Information-Communication": "Information--Communication",
    "Information-Assessment": "Information--Assessment",
    "Information-Satisfaction": "Information--Satisfaction",
    "Information-AcademicPerformance": "Information--Academic performance",
    "Resources-Communication": "Resources--Communication",
    "Resources-Assessment": "Resources--Assessment",
    "Resources-Satisfaction": "Resources--Satisfaction",
    "Resources-AcademicPerformance": "Resources--Academic performance",
    "Communication-Satisfaction": "Communication--Satisfaction",
    "Communication-AcademicPerformance": "Communication--Academic performance",
    "Information-Activities": "Information--Activities",
    "Resources-Activities": "Resources--Activities",
    "Activities-Communication": "Activities--Communication",
    "Activities-Assessment": "Activities--Assessment",
    "Communication-Assessment": "Communication--Assessment",
    "Activities-Satisfaction": "Activities--Satisfaction",
    "Activities-AcademicPerformance": "Activities--Academic performance",
}


def f(x, d=3, plus=True):
    if x is None:
        return "--"
    s = f"{x:+.{d}f}" if plus else f"{x:.{d}f}"
    return s.replace("-", "$-$")


def main():
    R = json.load(open(os.path.join(OUT, "results_R.json")))
    rows = list(csv.DictReader(open(os.path.join(HERE, "coding_sheet.csv"))))
    studies = json.load(open(os.path.join(OUT, "studies.json")))
    calib = json.load(open(os.path.join(OUT, "conversion_calibration.json")))

    for r in rows:
        r["n"] = int(r["n"]); r["tier"] = int(r["tier"]); r["r"] = float(r["r"])

    o = []
    A = o.append

    # ---------------- Table 1: included studies ----------------
    A(r"\begin{table}[htbp]")
    A(r"\centering")
    A(r"\caption{Studies contributing effect sizes to the synthesis}")
    A(r"\label{tab:studies}")
    A(r"\begin{tabular}{@{}p{2.9cm}cccccc@{}}")
    A(r"\hline")
    A(r"\textbf{Study} & \textbf{Country} & \textbf{\textit{N}} & \textbf{Platform} & "
      r"\textbf{\makecell{Measure\\type}} & \textbf{Tier} & \textbf{\makecell{Effect\\sizes}} \\")
    A(r"\hline")
    cite = {
        "Fadieieva2024418": r"\citet{Fadieieva2024418}", "Damnjanovic2015496": r"\citet{Damnjanovic2015496}",
        "Rabaa'i2021397": r"\citet{Rabaa'i2021397}", "Aida2023": r"\citet{Aida2023}",
        "Nagy2018": r"\citet{Nagy2018}", "Al-Azawei2019Moodle": r"\citet{Al-Azawei2019}",
        "Yilmaz2023": r"\citet{Yilmaz2023}", "Muibi2024": r"\citet{Muibi2024}",
        "Alshehri2020": r"\citet{Alshehri2020}", "Wibowo2020": r"\citet{Wibowo2020}",
        "Alshurideh2019": r"\citet{Alshurideh2019}",
    }
    counts = defaultdict(int)
    for r in rows:
        counts[r["study_key"]] += 1
    for key in sorted(studies, key=lambda k: (studies[k]["tier"], -counts[k])):
        m = studies[key]
        unit = "courses" if m["unit"] == "course" else ""
        mode = "trace" if m["modality"] == "behavioural_trace" else "survey"
        A(f"{cite.get(key, key)} & {m['country']} & {m['n']}{(' ' + unit) if unit else ''} & "
          f"{m['platform']} & {mode} & {m['tier']} & {counts[key]} \\\\")
    A(r"\hline")
    A(r"\multicolumn{7}{p{0.95\linewidth}}{\textit{Note.} Tier 1 = Moodle; Tier 2 = other or "
      r"generic learning management systems, used for sensitivity analysis. "
      r"``trace'' = behavioural log data; ``survey'' = student self-report.} \\")
    A(r"\end{tabular}")
    A(r"\end{table}")
    A("")

    # ---------------- Table 2: pooled estimates ----------------
    order = sorted(R.keys(), key=lambda k: -(R[k]["k"] if isinstance(R[k], dict) and "k" in R[k] else 0))
    A(r"\begin{table}[htbp]")
    A(r"\centering")
    A(r"\caption{Random-effects estimates for relationships with at least two independent samples}")
    A(r"\label{tab:effect_sizes}")
    A(r"\begin{tabular}{@{}p{3.5cm}ccccccc@{}}")
    A(r"\hline")
    A(r"\textbf{Relationship} & \textbf{\textit{k}} & \textbf{\textit{N}} & \textbf{\textit{r}} & "
      r"\textbf{95\% CI} & \textbf{$\tau^2$} & \textbf{$I^2$(\%)} & \textbf{95\% PI} \\")
    A(r"\hline")
    for rel in order:
        m = R[rel]
        if not isinstance(m, dict) or "k" not in m:
            continue
        pi = (f"[{f(m['pi_low'],2)}, {f(m['pi_high'],2)}]"
              if m.get("pi_low") is not None else "--")
        A(f"{LABEL.get(rel, rel)} & {m['k']} & {m['n_total']:,} & {f(m['r'])} & "
          f"[{f(m['ci_low'])}, {f(m['ci_high'])}] & {m['tau2']:.3f} & {m['I2']:.1f} & {pi} \\\\")
    A(r"\hline")
    A(r"\multicolumn{8}{p{0.95\linewidth}}{\textit{Note.} Random-effects models (REML) on Fisher's "
      r"\textit{z} with Knapp--Hartung adjustment, back-transformed to \textit{r}. "
      r"$\tau^2$ = between-study variance; PI = 95\% prediction interval for a new institution. "
      r"Prediction intervals require $k \geq 3$.} \\")
    A(r"\end{tabular}")
    A(r"\end{table}")
    A("")

    # ---------------- Table 3: single-sample estimates ----------------
    singles = defaultdict(list)
    for r in rows:
        singles[r["relationship"]].append(r)
    singles = {k: v for k, v in singles.items() if len(v) == 1}
    A(r"\begin{table}[htbp]")
    A(r"\centering")
    A(r"\caption{Relationships resting on a single sample: not pooled, not cross-institutional}")
    A(r"\label{tab:singles}")
    A(r"\begin{tabular}{@{}p{4.2cm}ccc@{}}")
    A(r"\hline")
    A(r"\textbf{Relationship} & \textbf{\textit{r}} & \textbf{\textit{N}} & \textbf{Source} \\")
    A(r"\hline")
    for rel, rs in sorted(singles.items(), key=lambda kv: -abs(kv[1][0]["r"])):
        r0 = rs[0]
        A(f"{LABEL.get(rel, rel)} & {f(r0['r'])} & {r0['n']:,} & {cite.get(r0['study_key'], r0['study_key'])} \\\\")
    A(r"\hline")
    A(r"\multicolumn{4}{p{0.9\linewidth}}{\textit{Note.} Every relationship involving Activities "
      r"rests on a single sample. These are primary-study findings reported for completeness, not "
      r"meta-analytic estimates.} \\")
    A(r"\end{tabular}")
    A(r"\end{table}")
    A("")

    # ---------------- Table 4: conversion calibration ----------------
    A(r"\begin{table}[htbp]")
    A(r"\centering")
    A(r"\caption{Imputing correlations from partial coefficients, scored against the observed "
      r"correlations for the same sample}")
    A(r"\label{tab:calibration}")
    A(r"\begin{tabular}{@{}lcccc@{}}")
    A(r"\hline")
    A(r"\textbf{Path} & \textbf{$\beta$} & \textbf{Observed \textit{r}} & "
      r"\textbf{Imputed $\hat{r}$} & \textbf{Error} \\")
    A(r"\hline")
    for row in sorted(calib["rows"], key=lambda x: -x["abs_error"])[:6]:
        flag = r"$^{\dagger}$" if row["sign_flip"] else ""
        p = row["path"].replace("->", r" $\rightarrow$ ")
        A(f"{p}{flag} & {f(row['beta'])} & {f(row['r_true'])} & {f(row['r_imputed'])} & "
          f"{f(row['error'])} \\\\")
    A(r"\hline")
    A(r"\multicolumn{5}{p{0.9\linewidth}}{\textit{Note.} Six largest errors of "
      f"{calib['k_paths']} paths. Mean absolute error {calib['mean_absolute_error']:.3f}; "
      f"maximum {calib['max_absolute_error']:.3f}; {calib['sign_reversals']} of {calib['k_paths']} "
      r"imputations reverse the sign of the observed correlation ($\dagger$).} \\")
    A(r"\end{tabular}")
    A(r"\end{table}")
    A("")

    # ---------------- Table 5: Tier-1 sensitivity ----------------
    P = json.load(open(os.path.join(OUT, "results.json")))
    A(r"\begin{table}[htbp]")
    A(r"\centering")
    A(r"\caption{Sensitivity analysis: all samples versus Moodle-only (Tier 1)}")
    A(r"\label{tab:sensitivity}")
    A(r"\begin{tabular}{@{}p{4.4cm}cccc@{}}")
    A(r"\hline")
    A(r"\textbf{Relationship} & \multicolumn{2}{c}{\textbf{All samples}} & "
      r"\multicolumn{2}{c}{\textbf{Moodle only}} \\")
    A(r" & \textit{k} & \textit{r} & \textit{k} & \textit{r} \\")
    A(r"\hline")
    n_t1 = 0
    for rel, m in P["all"].items():
        t = P["tier1_only"].get(rel)
        if not t:
            A(f"{LABEL.get(rel, rel)} & {m['k']} & {f(m['r'])} & -- & -- \\\\")
            continue
        n_t1 += 1
        A(f"{LABEL.get(rel, rel)} & {m['k']} & {f(m['r'])} & {t['k']} & {f(t['r'])} \\\\")
    A(r"\hline")
    A(r"\multicolumn{5}{p{0.9\linewidth}}{\textit{Note.} Tier 1 restricts the pool to studies of "
      r"Moodle. Both Assessment relationships lose all Tier-1 support, resting on one "
      r"behavioural-trace sample and one study of a different platform.} \\")
    A(r"\end{tabular}")
    A(r"\end{table}")
    A("")

    # ---------------- Forest plot from real output ----------------
    forest = [(rel, R[rel]) for rel in order
              if isinstance(R[rel], dict) and R[rel].get("k", 0) >= 3]
    A(r"\begin{figure}[h]")
    A(r"\centering")
    A(r"\begin{tikzpicture}[scale=0.95]")
    A(r"\draw[->] (0,0) -- (10,0) node[right] {\footnotesize $r$};")
    for i, x in enumerate([0, 2, 4, 6, 8, 10]):
        A(f"\\draw ({x},0.1) -- ({x},-0.1) node[below] {{\\footnotesize {-0.2 + 0.2*i:.1f}}};")
    A(r"\draw[dashed,gray] (2,0.3) -- (2,%0.1f);" % (len(forest) * 0.85 + 0.4))
    for i, (rel, m) in enumerate(forest):
        y = (len(forest) - i) * 0.85
        def X(r):
            return max(0.0, min(10.0, (r + 0.2) * 10.0))
        A(f"\\node[left] at (-0.15,{y:.2f}) {{\\footnotesize {LABEL.get(rel, rel)} ($k$={m['k']})}};")
        A(f"\\draw[thick] ({X(m['ci_low']):.2f},{y:.2f}) -- ({X(m['ci_high']):.2f},{y:.2f});")
        A(f"\\draw[gray] ({X(m['pi_low']):.2f},{y:.2f}) -- ({X(m['pi_high']):.2f},{y:.2f});"
          if m.get("pi_low") is not None else "")
        A(f"\\filldraw ({X(m['r']):.2f},{y:.2f}) circle (2.6pt);")
    A(r"\end{tikzpicture}")
    A(r"\caption{Random-effects estimates with 95\% confidence intervals (black) and 95\% prediction "
      r"intervals (grey) for relationships with at least three independent samples. The dashed line "
      r"marks $r=0$. Only Resources--Satisfaction has a prediction interval excluding zero.}")
    A(r"\label{fig:forest_plot}")
    A(r"\end{figure}")

    path = os.path.join(OUT, "tables.tex")
    open(path, "w").write("\n".join(x for x in o if x is not None) + "\n")
    print(f"wrote {path} ({len(o)} lines)")
    print(f"  Table 1: {len(studies)} studies")
    print(f"  Table 2: {sum(1 for k in order if isinstance(R[k], dict) and 'k' in R[k])} pooled relationships")
    print(f"  Table 3: {len(singles)} single-sample relationships")
    print(f"  Table 4: calibration, {calib['sign_reversals']} sign reversals")
    print(f"  Figure:  forest plot, {len(forest)} rows")


if __name__ == "__main__":
    main()
