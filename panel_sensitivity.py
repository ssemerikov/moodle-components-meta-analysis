#!/usr/bin/env python3
"""Re-run the pooled estimates under the synthetic panel's dissenting codings.

A coder panel that only reports agreement is decorative. The useful question is
what the disagreements would do to the results if the panel were right, so each
substantive dissent is applied to the coding sheet and the affected relationship
is re-pooled. Where an alternative coding gives a study two effect sizes for one
relationship, they are averaged on Fisher's z (independence rule I2) rather than
entered twice.

Writes out/panel_sensitivity.json and out/panel_sensitivity_table.tex.
"""
import csv
import json
import math
import os
from collections import defaultdict

from run_meta import meta, z2r

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# Every dissent the blind panel raised, expressed as a re-mapping of one reported
# construct, and grouped into the families the votes actually fall into. The
# families matter more than the individual items: the panel does not disagree at
# random, it disagrees systematically, and a systematic alternative reading is a
# rival coding scheme rather than noise.
#
# `verdict` records our position, but every dissent is recomputed regardless: one
# we reject still has to be *shown* to be inconsequential rather than asserted to
# be, and one we accept has to have its cost measured.
FAMILIES = {
    "F1": "Information quality read as content (Information -> Resources)",
    "F2": "Usage counts read as engagement (component -> Engagement)",
    "F3": "System-level constructs read as out of scope (-> NotMappable)",
    "F4": "Outcome read as component (AcademicPerformance -> Assessment)",
}

# "->" is fine on a console but LaTeX renders a bare ">" in text mode as an
# inverted question mark, so anything bound for the .tex file goes through this.
def tex(s):
    return s.replace("->", r"$\rightarrow$")


def tex_stat(s):
    """Italicise k and r the way the journal sets statistics."""
    return (s.replace("k=", r"\textit{k}~=~")
             .replace("r=", r"\textit{r}~=~")
             .replace("CI [", "CI~[").replace("PI [", "PI~["))

DISSENTS = [
    # F1 - the panel reads DeLone-McLean "information quality" as the quality of
    # the content the system delivers, not as the course's orienting material.
    {"id": "D1", "family": "F1", "study": "Al-Azawei2019Moodle", "construct": "IQ",
     "primary": "Information", "panel": "Resources", "votes": "4-0",
     "verdict": "contested"},
    {"id": "D2", "family": "F1", "study": "Alshurideh2019", "construct": "Information Quality",
     "primary": "Information", "panel": "Resources", "votes": "3-1",
     "verdict": "contested"},
    {"id": "D3", "family": "F1", "study": "Alshehri2020", "construct": "Information Quality",
     "primary": "Information", "panel": "Resources", "votes": "3-1",
     "verdict": "contested"},
    {"id": "D4", "family": "F1", "study": "Damnjanovic2015496", "construct": "INFQUAL",
     "primary": "Information", "panel": "Resources", "votes": "4-0",
     "verdict": "contested"},
    {"id": "D5", "family": "F1", "study": "Muibi2024", "construct": "OCMSG",
     "primary": "Information", "panel": "Resources", "votes": "3-1",
     "verdict": "contested"},
    # F2 - the panel reads a count of what students did as engagement rather than
    # as a measure of the component they did it with. This is the manuscript's own
    # measurement-modality argument arriving from the outside.
    {"id": "D6", "family": "F2", "study": "Aida2023", "construct": "lecture videos viewed",
     "primary": "Resources", "panel": "Engagement", "votes": "4-0",
     "verdict": "substantive"},
    {"id": "D7", "family": "F2", "study": "Aida2023", "construct": "quiz attempts",
     "primary": "Activities", "panel": "Engagement", "votes": "4-0",
     "verdict": "substantive"},
    {"id": "D8", "family": "F2", "study": "Nagy2018", "construct": "U",
     "primary": "Resources", "panel": "Engagement", "votes": "3-1",
     "verdict": "substantive"},
    {"id": "D9", "family": "F2", "study": "Nagy2018", "construct": "video usage",
     "primary": "Resources", "panel": "Engagement", "votes": "4-0",
     "verdict": "substantive"},
    {"id": "D10", "family": "F2", "study": "Yilmaz2023", "construct": "student-content",
     "primary": "Resources", "panel": "Engagement", "votes": "3-1",
     "verdict": "substantive"},
    # F3 - the panel treats whole-system quality constructs as outside a
    # component framework. Defensible, and one of the three votes was tied.
    {"id": "D11", "family": "F3", "study": "Alshehri2020", "construct": "E-learning System",
     "primary": "Resources", "panel": "NotMappable", "votes": "4-0",
     "verdict": "contested"},
    {"id": "D12", "family": "F3", "study": "Damnjanovic2015496", "construct": "SYSQUAL",
     "primary": "Resources", "panel": "NotMappable", "votes": "2-2 (tied)",
     "verdict": "contested"},
    {"id": "D13", "family": "F3", "study": "Rabaa'i2021397", "construct": "SIN",
     "primary": "Activities", "panel": "NotMappable", "votes": "3-1",
     "verdict": "contested"},
    # F4 - a plain category error, kept in the table so the reader can see that
    # not every model dissent is worth acting on.
    {"id": "D14", "family": "F4", "study": "Aida2023", "construct": "final exam",
     "primary": "AcademicPerformance", "panel": "Assessment", "votes": "3-1",
     "verdict": "rejected"},
]


def load():
    rows = []
    with open(os.path.join(HERE, "coding_sheet.csv")) as fh:
        for r in csv.DictReader(fh):
            r["n"] = int(r["n"])
            r["tier"] = int(r["tier"])
            r["r"] = float(r["r"])
            r["fisher_z"] = float(r["fisher_z"])
            r["se_z"] = float(r["se_z"])
            rows.append(r)
    return rows


def side_of(row, construct):
    """Which side of the reported pair names this construct, or None."""
    a, b = (row["reported_constructs"].split("~") + ["", ""])[:2]
    if a.strip() == construct:
        return "a"
    if b.strip() == construct:
        return "b"
    return None


def apply_dissent(rows, d):
    """Return a new row list with one construct re-mapped to the panel's category."""
    out = []
    for r in rows:
        if r["study_key"] != d["study"]:
            out.append(dict(r))
            continue
        side = side_of(r, d["construct"])
        if side is None:
            out.append(dict(r))
            continue
        r = dict(r)
        other = r["construct_b"] if side == "a" else r["construct_a"]
        if side == "a":
            r["construct_a"] = d["panel"]
        else:
            r["construct_b"] = d["panel"]
        pair = sorted([d["panel"], other])
        r["relationship"] = f"{pair[0]}-{pair[1]}"
        out.append(r)
    return out


def pool(rows, rel):
    """Pool one relationship, averaging within-study duplicates on Fisher's z."""
    sel = [r for r in rows if r["relationship"] == rel]
    if not sel:
        return None
    by_study = defaultdict(list)
    for r in sel:
        by_study[r["study_key"]].append(r)
    agg = []
    for key, group in by_study.items():
        if len(group) == 1:
            agg.append(group[0])
            continue
        zbar = sum(g["fisher_z"] for g in group) / len(group)
        merged = dict(group[0])
        merged["fisher_z"] = zbar
        merged["r"] = z2r(zbar)
        # averaging correlated estimates does not buy precision; keep the
        # most conservative standard error in the group
        merged["se_z"] = max(g["se_z"] for g in group)
        merged["_merged"] = len(group)
        agg.append(merged)
    if len(agg) < 2:
        return {"k": len(agg), "r": round(agg[0]["r"], 4), "single": True}
    return meta(agg)


def fmt(res):
    if res is None:
        return "relationship absent"
    if res.get("single"):
        return f"k=1, r={res['r']:.2f} (not poolable)"
    pi = ""
    if res.get("pi_low") is not None:
        pi = f", PI [{res['pi_low']:.2f}, {res['pi_high']:.2f}]"
    return (f"k={res['k']}, r={res['r']:.2f}, CI [{res['ci_low']:.2f}, "
            f"{res['ci_high']:.2f}]{pi}")


HEAD = "Resources-Satisfaction"


def apply_many(rows, dissents):
    for d in dissents:
        rows = apply_dissent(rows, d)
    return rows


def main():
    base = load()
    baseline_head = pool(base, HEAD)
    report = {"headline": HEAD, "headline_baseline": fmt(baseline_head),
              "families": {}, "scenarios": {}}

    print("=" * 78)
    print("PANEL DISSENT SENSITIVITY")
    print("=" * 78)
    print(f"\nHeadline under the primary coding:\n  {HEAD:30s} {fmt(baseline_head)}\n")

    # which headline contributors any dissent touches
    touched = sorted({d["study"] for d in DISSENTS
                      for r in base
                      if r["study_key"] == d["study"]
                      and r["relationship"] == HEAD
                      and side_of(r, d["construct"])})
    print(f"Headline contributors touched by a dissent: {', '.join(touched) or 'none'}")
    report["headline_contributors_touched"] = touched

    print("\n" + "-" * 78)
    print("Each family applied on its own")
    print("-" * 78)
    for fam, desc in sorted(FAMILIES.items()):
        members = [d for d in DISSENTS if d["family"] == fam]
        alt = apply_many(base, members)
        rels = sorted({r["relationship"] for r in base} |
                      {r["relationship"] for r in alt})
        changes = {}
        for rel in rels:
            b, a = pool(base, rel), pool(alt, rel)
            fb, fa = fmt(b), fmt(a)
            if fb != fa:
                changes[rel] = {"baseline": fb, "under_dissent": fa}
        verdicts = sorted({d["verdict"] for d in members})
        print(f"\n{fam}  {desc}")
        print(f"     {len(members)} item(s), verdict: {'/'.join(verdicts)}")
        h = pool(alt, HEAD)
        print(f"     HEADLINE -> {fmt(h)}")
        for rel, v in sorted(changes.items()):
            if rel == HEAD:
                continue
            print(f"       {rel:32s} {v['baseline']}")
            print(f"       {'':32s} -> {v['under_dissent']}")
        report["families"][fam] = {
            "description": desc, "n_items": len(members), "verdicts": verdicts,
            "headline": fmt(h), "changes": changes,
            "items": [{k: d[k] for k in ("id", "study", "construct", "primary",
                                         "panel", "votes", "verdict")}
                      for d in members],
        }

    print("\n" + "-" * 78)
    print("Combined scenarios")
    print("-" * 78)
    # F2 is not homogeneous, and the split decides whether the headline survives.
    # The panel's strongest argument -- that a logged count of what a student did
    # is a behaviour, not a material -- applies to genuine trace measures. Those
    # are Aida's two items, and neither contributes to the headline. The three
    # items that do reach the headline are self-report survey constructs, where
    # the respondent is rating material rather than being counted using it, and
    # mapping rule A1 was written for exactly that case.
    trace = [d for d in DISSENTS
             if d["family"] == "F2" and d["study"] == "Aida2023"]
    selfrep = [d for d in DISSENTS
               if d["family"] == "F2" and d["study"] != "Aida2023"]
    scenarios = {
        "F2 restricted to behavioural-trace items": trace,
        "F2 restricted to self-report usage items": selfrep,
        "substantive only": [d for d in DISSENTS if d["verdict"] == "substantive"],
        "substantive + contested": [d for d in DISSENTS
                                    if d["verdict"] in ("substantive", "contested")],
        "every dissent, including the one we reject": list(DISSENTS),
    }
    for name, ds in scenarios.items():
        alt = apply_many(base, ds)
        h = pool(alt, HEAD)
        print(f"\n  {name} ({len(ds)} dissents)")
        print(f"    HEADLINE {HEAD}: {fmt(h)}")
        rels = sorted({r["relationship"] for r in base} | {r["relationship"] for r in alt})
        ch = {}
        for rel in rels:
            fb, fa = fmt(pool(base, rel)), fmt(pool(alt, rel))
            if fb != fa:
                ch[rel] = {"baseline": fb, "under_dissent": fa}
        report["scenarios"][name] = {"n_dissents": len(ds), "headline": fmt(h),
                                     "changes": ch}

    json.dump(report, open(os.path.join(OUT, "panel_sensitivity.json"), "w"), indent=2)

    # LaTeX: one row per family, plus the combined scenarios
    L = [r"\begin{table}[htbp]", r"\centering",
         r"\caption{Robustness of the headline estimate to the synthetic panel's "
         r"dissenting codings}",
         r"\label{tab:panel_sensitivity}",
         r"\begin{tabular}{@{}lp{0.30\linewidth}cp{0.34\linewidth}@{}}", r"\hline",
         r"\textbf{Family} & \textbf{Alternative reading} & \textbf{Items} & "
         r"\textbf{Resources--Satisfaction} \\", r"\hline",
         f"-- & \\textit{{primary coding}} & -- & {tex_stat(fmt(baseline_head))} \\\\",
         r"\hline"]
    for fam, desc in sorted(FAMILIES.items()):
        f = report["families"][fam]
        L.append(f"{fam} & {tex(desc)} & {f['n_items']} & "
                 f"{tex_stat(f['headline'])} \\\\")
    L.append(r"\hline")
    for name, s in report["scenarios"].items():
        L.append(f"\\multicolumn{{3}}{{@{{}}p{{0.56\\linewidth}}}}{{\\textit{{{tex(name)}}} "
                 f"({s['n_dissents']} dissents)}} & {tex_stat(s['headline'])} \\\\")
    L += [r"\hline",
          r"\multicolumn{4}{p{0.92\linewidth}}{\textit{Note.} Each family re-maps every "
          r"construct in it to the category the blind panel chose, and the affected "
          r"relationships are re-pooled. Where an alternative coding gives a study two "
          r"effect sizes for one relationship they are averaged on Fisher's \textit{z} "
          r"rather than entered twice. F4 is a category error we reject (a final "
          r"examination score is a student outcome, not a course component) and is "
          r"included so that the cost of acting on it can be seen.} \\",
          r"\end{tabular}", r"\end{table}"]
    open(os.path.join(OUT, "panel_sensitivity_table.tex"), "w").write("\n".join(L) + "\n")
    print(f"\n-> {OUT}/panel_sensitivity.json, {OUT}/panel_sensitivity_table.tex")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
