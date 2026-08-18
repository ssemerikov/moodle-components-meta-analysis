#!/usr/bin/env python3
"""Agreement statistics for the synthetic coder panel.

Reports, per model and condition: raw agreement with the primary coding and
Cohen's kappa; then the panel majority vote against the primary coding, Fleiss'
kappa among the models, and the items where the panel disagreed with the primary
coder. Those items are the ones a reader should be told about.

Writes out/agreement.json and out/agreement_table.tex.
"""
import json
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

LABELS = ["Information", "Resources", "Activities", "Communication", "Assessment",
          "AcademicPerformance", "Engagement", "Satisfaction", "NotMappable"]
VENDOR = {"gpt-oss:120b-cloud": "OpenAI", "gemma4:cloud": "Google",
          "minimax-m3:cloud": "MiniMax", "nemotron-3-ultra:cloud": "NVIDIA"}


def cohen_kappa(a, b):
    """Unweighted Cohen's kappa for two label sequences."""
    n = len(a)
    if not n:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in set(ca) | set(cb)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def fleiss_kappa(rows):
    """Fleiss' kappa. rows = list of per-item label lists (one per rater)."""
    rows = [r for r in rows if len(r) > 1]
    if not rows:
        return float("nan")
    n = len(rows[0])
    if any(len(r) != n for r in rows):
        return float("nan")
    N = len(rows)
    cats = sorted({l for r in rows for l in r})
    P = []
    for r in rows:
        c = Counter(r)
        P.append((sum(v * v for v in c.values()) - n) / (n * (n - 1)))
    Pbar = sum(P) / N
    pj = {c: sum(r.count(c) for r in rows) / (N * n) for c in cats}
    Pe = sum(v * v for v in pj.values())
    return (Pbar - Pe) / (1 - Pe) if Pe < 1 else 1.0


def rule_named_items():
    """Split items by whether the rules name the construct verbatim.

    Most constructs are listed explicitly in the mapping rules, so for those the
    'rules' condition is closer to a lookup than an inference. Agreement on the
    remainder is the informative quantity, and reporting the two together would
    overstate what the panel demonstrates.
    """
    src = open(os.path.join(HERE, "synthetic_coders.py")).read()
    rules = re.search(r'RULES = """(.*?)"""', src, re.S).group(1).lower()
    expand = {(m.group(1), m.group(2)): m.group(3) for m in
              re.finditer(r'\("([^"]+)",\s*"([^"]+)"\):\s*"([^"]+)"', src)}
    items = json.load(open(os.path.join(OUT, "coding_items.json")))
    named = set()
    for it in items:
        disp = expand.get((it["study"], it["label"]), it["label"])
        core = re.sub(r"\s*\(.*?\)", "", disp).strip().lower()
        if core in rules:
            named.add(f"{it['study']}|{it['label']}")
    return named


def main():
    path = os.path.join(OUT, "synthetic_coding.json")
    if not os.path.exists(path):
        print("no synthetic_coding.json yet - run synthetic_coders.py first")
        return 1
    coding = json.load(open(path))
    items = json.load(open(os.path.join(OUT, "coding_items.json")))
    gold = {f"{i['study']}|{i['label']}": i["gold"] for i in items}
    named = rule_named_items()

    report = {"per_model": {}, "panel": {}, "disagreements": []}
    rows_out = []

    for cond in ("rules", "blind"):
        keys = [k for k in coding if k.startswith(cond + "|")]
        if not keys:
            continue
        # items answered validly by every model in this condition
        common = [iid for iid in gold
                  if all(coding[k].get(iid) in LABELS for k in keys)]
        novel = [i for i in common if i not in named]
        for k in sorted(keys):
            model = k.split("|", 1)[1]
            pred = [coding[k][i] for i in common]
            ref = [gold[i] for i in common]
            agree = sum(p == r for p, r in zip(pred, ref))
            nov_hit = sum(1 for i in novel if coding[k][i] == gold[i])
            report["per_model"][k] = {
                "n": len(common),
                "agreement": round(agree / len(common), 4) if common else None,
                "kappa": round(cohen_kappa(pred, ref), 4) if common else None,
                "n_not_named_in_rules": len(novel),
                "agreement_not_named": round(nov_hit / len(novel), 4) if novel else None,
            }
            rows_out.append((cond, model, len(common), agree / len(common) if common else 0,
                             cohen_kappa(pred, ref) if common else 0,
                             f"{nov_hit}/{len(novel)}" if novel else "--"))

        # panel majority vote
        maj_hit, ties = 0, 0
        per_item = []
        for iid in common:
            votes = [coding[k][iid] for k in keys]
            c = Counter(votes).most_common()
            top = c[0][1]
            winners = [lab for lab, n in c if n == top]
            if len(winners) > 1:
                ties += 1
            win = winners[0]
            per_item.append(votes)
            if win == gold[iid]:
                maj_hit += 1
            else:
                report["disagreements"].append({
                    "condition": cond, "item": iid, "primary": gold[iid],
                    "panel_majority": win, "votes": dict(Counter(votes)),
                })
        report["panel"][cond] = {
            "n_items": len(common),
            "majority_agreement": round(maj_hit / len(common), 4) if common else None,
            "ties": ties,
            "fleiss_kappa": round(fleiss_kappa(per_item), 4) if common else None,
        }

    json.dump(report, open(os.path.join(OUT, "agreement.json"), "w"), indent=2)

    # LaTeX table for the supplement
    L = [r"\begin{table}[htbp]", r"\centering",
         r"\caption{Synthetic coder panel: agreement with the primary coding}",
         r"\label{tab:agreement}",
         r"\begin{tabular}{@{}llcccc@{}}", r"\hline",
         r"\textbf{Condition} & \textbf{Model (developer)} & \textbf{\textit{n}} & "
         r"\textbf{Agreement} & \textbf{$\kappa$} & \textbf{Not named$^{b}$} \\", r"\hline"]
    for cond, model, n, ag, kp, nov in rows_out:
        L.append(f"{cond} & {model.replace(':cloud','')} ({VENDOR.get(model,'?')}) & {n} & "
                 f"{ag:.2f} & {kp:.2f} & {nov} \\\\")
    L.append(r"\hline")
    for cond, p in report["panel"].items():
        if p["majority_agreement"] is not None:
            L.append(f"{cond} & \\textit{{panel majority}} & {p['n_items']} & "
                     f"{p['majority_agreement']:.2f} & "
                     f"{p['fleiss_kappa']:.2f}$^{{a}}$ & -- \\\\")
    L += [r"\hline",
          r"\multicolumn{6}{p{0.9\linewidth}}{\textit{Note.} $\kappa$ = Cohen's kappa against the "
          r"primary coding. $^{a}$Fleiss' kappa among the four models. ``rules'' supplies the "
          r"published mapping rules in the prompt; ``blind'' supplies only the framework "
          r"definitions. $^{b}$Agreement restricted to the constructs the rules do \textit{not} "
          r"name verbatim, for which the task is inference rather than lookup.} \\",
          r"\end{tabular}", r"\end{table}"]
    open(os.path.join(OUT, "agreement_table.tex"), "w").write("\n".join(L) + "\n")

    print(f"{'condition':8s} {'model':26s} {'n':>4s} {'agree':>7s} {'kappa':>7s} {'not-named':>10s}")
    print("-" * 70)
    for cond, model, n, ag, kp, nov in rows_out:
        print(f"{cond:8s} {model:26s} {n:4d} {ag:7.3f} {kp:7.3f} {nov:>10s}")
    print("-" * 70)
    for cond, p in report["panel"].items():
        print(f"{cond:8s} {'PANEL MAJORITY':26s} {p['n_items']:4d} "
              f"{p['majority_agreement']:7.3f} {p['fleiss_kappa']:7.3f} (Fleiss)")
    print(f"\ndisagreements with primary coding: {len(report['disagreements'])}")
    for d in report["disagreements"][:12]:
        print(f"  [{d['condition']}] {d['item']:44s} primary={d['primary']:20s} "
              f"panel={d['panel_majority']}")
    print(f"\n-> {OUT}/agreement.json, {OUT}/agreement_table.tex")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
