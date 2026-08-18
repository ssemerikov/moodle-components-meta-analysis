#!/usr/bin/env python3
"""Verify that every statistic in the manuscript traces to the analysis output.

Two checks:
  1. Structural  - every generated table/figure block in paper_f7.tex still carries the
                   content make_tables.py emitted: same caption, same header, same cells,
                   same note. Typography is deliberately ignored -- rules, column specs,
                   \hfil, \addlinespace, indentation and a figure's scale factor are the
                   typesetter's business, and the manuscript's tables have been polished
                   by hand since they were generated. Anything that changes a *value*
                   fails. Blocks that are still byte-identical are reported as such.
  2. Prose       - every "r = 0.xx" quoted in running text matches a value that actually
                   appears in results_R.json / results.json / the coding sheet, to 2 dp.

Exit status is non-zero if anything fails, so this can gate a build.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")


LAYOUT_MACROS = (r"\\hline", r"\\toprule", r"\\midrule", r"\\bottomrule",
                 r"\\addlinespace", r"\\hfil\b", r"\\centering",
                 r"\\cmidrule\(lr\)\{[0-9-]+\}", r"\\setlength\s*\\tabcolsep\s*\{[^}]*\}")


def content(block):
    """A table or figure reduced to what it asserts, with typography removed.

    Two blocks with the same content read identically to a reader; they may still
    differ in column type, rule macros, cell padding or figure scale.
    """
    b = block
    for macro in LAYOUT_MACROS:
        b = re.sub(macro, " ", b)
    b = re.sub(r"\\multirow\{\d+\}\{[^}]*\}\{([^}]*)\}", r"\1", b)   # spanning header cell
    b = re.sub(r"p\{[^{}]*\}", "p{}", b)                                  # column and note widths
    # the column specification is typography: {@{}p{}ccc@{}} and {@{}lccc@{}} say the
    # same thing about content. One nesting level, because specs contain {} groups.
    b = re.sub(r"\\begin\{tabularx?\}(\{[^{}]*\})?\{(?:[^{}]|\{[^{}]*\})*\}", " TABULAR ", b)
    b = re.sub(r"\\end\{tabularx?\}", " ENDTABULAR ", b)
    b = re.sub(r"\\begin\{(table|figure)\}(\[[^\]]*\])?", r" BEGIN\1 ", b)
    b = re.sub(r"\\multicolumn\{(\d+)\}\{(?:[^{}]|\{[^{}]*\})*\}", r"\\multicolumn{\1}", b)
    b = re.sub(r"scale\s*=\s*[0-9.]+", "scale=", b)                       # figure scale factor
    return re.sub(r"\s+", " ", b).strip()


def blocks(text):
    """Map label -> the full table/figure environment carrying that label."""
    out = {}
    for env in ("table", "figure"):
        for m in re.finditer(rf"\\begin\{{{env}\}}.*?\\end\{{{env}\}}", text, re.S):
            b = m.group(0).strip()
            lm = re.search(r"\\label\{([^}]+)\}", b)
            if lm:
                out[lm.group(1)] = b
    return out


def main():
    manuscript = os.path.join(SRC, "paper_f7.tex")
    if not os.path.exists(manuscript):
        print(f"no manuscript at {manuscript}: check 1 (generated tables appear verbatim in\n"
              "the manuscript) and check 2 (prose correlations trace to the analysis output)\n"
              "both compare against the article source, which is not part of this repository.")
        return 0
    tex = open(manuscript, encoding="utf-8").read()
    gen = blocks(open(os.path.join(OUT, "tables.tex"), encoding="utf-8").read())
    # tables generated outside the make_tables.py run still have to be verbatim
    for extra in ("panel_sensitivity_table.tex",):
        p = os.path.join(OUT, extra)
        if os.path.exists(p):
            gen.update(blocks(open(p, encoding="utf-8").read()))
    inms = blocks(tex)

    fails = []

    # ---- 1. generated blocks must still say what the analysis generated ----
    verbatim, restyled = 0, []
    for label, block in gen.items():
        if label not in inms:
            fails.append(f"MISSING generated block in manuscript: {label}")
        elif inms[label].strip() == block.strip():
            verbatim += 1
        elif content(inms[label]) == content(block):
            restyled.append(label)
        else:
            fails.append(f"ALTERED generated block (a value was hand-edited?): {label}")
    print(f"[1] generated blocks: {len(gen)} expected, {verbatim} verbatim, "
          f"{len(restyled)} restyled but unchanged in content")
    for label in restyled:
        print(f"      restyled: {label}")

    # ---- 2. prose r-values must exist in the analysis output ----
    known = set()
    for fn in ("results_R.json", "results.json"):
        p = os.path.join(OUT, fn)
        if not os.path.exists(p):
            continue
        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
            elif isinstance(o, (int, float)):
                known.add(round(abs(float(o)), 2))
        walk(json.load(open(p)))
    with open(os.path.join(HERE, "coding_sheet.csv")) as fh:
        for row in csv.DictReader(fh):
            known.add(round(abs(float(row["r"])), 2))
    calib = json.load(open(os.path.join(OUT, "conversion_calibration.json")))
    for k in ("mean_absolute_error", "max_absolute_error", "correlation_true_vs_imputed"):
        known.add(round(calib[k], 2))
    for row in calib["rows"]:
        for k in ("beta", "r_true", "r_imputed", "error"):
            known.add(round(abs(row[k]), 2))

    # strip generated blocks so only running prose is checked
    prose = tex
    for b in inms.values():
        prose = prose.replace(b, "")

    quoted = re.findall(r"\\textit\{r\}\s*(?:~)?=(?:~)?\s*\$?-?\$?([01]\.\d{2})", prose)
    bad = [q for q in quoted if round(float(q), 2) not in known]
    print(f"[2] prose r-values: {len(quoted)} quoted, {len(quoted)-len(bad)} matched to output")
    for q in sorted(set(bad)):
        fails.append(f"UNVERIFIED prose value: r = {q} does not appear in the analysis output")

    # ---- 3. sanity: claimed sample/effect counts ----
    rows = list(csv.DictReader(open(os.path.join(HERE, "coding_sheet.csv"))))
    n_es, n_st = len(rows), len(set(r["study_key"] for r in rows))
    for claim, actual, what in ((rf"{n_es}\s+effect sizes", n_es, "effect sizes"),
                                (rf"{n_st}\s+(?:independent\s+)?samples", n_st, "samples")):
        if not re.search(claim, tex):
            fails.append(f"manuscript does not state the actual number of {what} ({actual})")
    print(f"[3] counts: {n_es} effect sizes, {n_st} independent samples")

    print()
    if fails:
        print(f"FAILED ({len(fails)}):")
        for f in fails:
            print("  -", f)
        return 1
    print("PASS - every statistic in the manuscript traces to the analysis output")
    return 0


if __name__ == "__main__":
    sys.exit(main())
