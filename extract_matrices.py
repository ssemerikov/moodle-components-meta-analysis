#!/usr/bin/env python3
"""Pull candidate correlation / Fornell-Larcker table blocks out of screened texts.

Automated parsing of PDF-derived tables is unreliable, so this does not try to be
clever: it locates blocks that look like a lower-triangular numeric matrix, keeps
the row labels attached, and writes them to out/matrix_blocks.txt for a human (or
the coding pass) to read and transcribe into the coding sheet. Every extracted
value therefore ends up traceable to a specific block in a specific paper.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# a line that looks like: <label> .123 0,456 -0.789 ...
# values may omit the leading zero, use a comma, carry a sign or significance stars,
# and the row may continue with other content after the numbers.
NUM = r"[-–−]?(?:[01])?[.,]\d{2,3}(?:\s*\*{1,3})?"
ROW_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9 ,\.\-_/&'()]{1,54}?)\s+"
                    rf"((?:{NUM}\s+){{1,}}{NUM})")
HDR_RE = re.compile(r"fornell|discriminant|correlation|htmt|inter-?construct", re.I)


def blocks_from(text, ctx=12, max_gap=2):
    """Group matrix-like rows into blocks, tolerating short gaps between rows.

    Journal tables routinely put a blank line between each row, so requiring
    consecutive matches loses most real matrices.
    """
    lines = text.splitlines()
    hits, cur, gap = [], [], 0
    for i, ln in enumerate(lines):
        if ROW_RE.match(ln):
            cur.append((i, ln.rstrip()))
            gap = 0
        elif cur:
            gap += 1
            if gap > max_gap:
                if len(cur) >= 3:
                    hits.append(cur)
                cur, gap = [], 0
    if len(cur) >= 3:
        hits.append(cur)

    out = []
    for blk in hits:
        start = blk[0][0]
        head = "\n".join(lines[max(0, start - ctx):start]).strip()
        rowtext = "\n".join(l for _, l in blk)
        # a keyword nearby, or simply a big square-ish block, both qualify
        labelled = bool(HDR_RE.search(head) or HDR_RE.search(rowtext)) or len(blk) >= 5
        out.append({
            "start_line": start,
            "n_rows": len(blk),
            "header_context": head[-300:],
            "looks_like_correlation": labelled,
            "rows": [l for _, l in blk],
        })
    return out


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "topup_mappable.json")
    recs = json.load(open(src))
    fh = open(os.path.join(OUT, "matrix_blocks.txt"), "w", encoding="utf-8")
    total = 0
    for r in recs:
        path = r.get("txt")
        if not path or not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        blks = [b for b in blocks_from(text) if b["looks_like_correlation"] and b["n_rows"] >= 3]
        if not blks:
            continue
        total += 1
        fh.write("\n" + "=" * 100 + "\n")
        fh.write(f"DOI: {r.get('doi')}\nTITLE: {r.get('title')}\n")
        fh.write(f"YEAR: {r.get('year')}  VENUE: {r.get('venue')}\nFAMILIES: {r.get('families')}\n")
        fh.write(f"TXT: {path}\n")
        for b in blks[:3]:
            fh.write("-" * 100 + "\n")
            fh.write(f"[block @line {b['start_line']}, {b['n_rows']} rows]\n")
            fh.write(f"context: {b['header_context'][-200:]}\n")
            fh.write("\n".join(b["rows"][:14]) + "\n")
        print(f"{r.get('doi') or '?':40s} {len(blks):2d} blocks  {(r.get('title') or '')[:44]}")
    fh.close()
    print(f"\n{total} papers with correlation-like blocks -> {OUT}/matrix_blocks.txt")


if __name__ == "__main__":
    main()
