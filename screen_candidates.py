#!/usr/bin/env python3
"""Retrieve and screen the top-up candidates for extractable bivariate statistics.

Downloads each OA candidate, converts to text, then scores it on the criterion the
original search never applied: does the paper actually print a correlation matrix
(or Fornell-Larcker table) among constructs we can map onto the five-component
framework? Also flags education level so K-12 studies are caught at screening
rather than after inclusion.

Writes out/topup_screen.json and prints a ranked shortlist.
"""
import json
import os
import re
import subprocess
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SRC = os.path.join(HERE, "sources_topup")
TXT = os.path.join(HERE, "txt_topup")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

MATRIX_RE = re.compile(r"fornell|discriminant validity|correlation matrix|"
                       r"inter-?construct correlation|htmt", re.I)
# a lower-triangular numeric block: >=3 lines each with 2+ decimals
TRIROW_RE = re.compile(r"^.{0,42}?(?:[01]?[.,]\d{2,3}\s+){2,}", re.M)
N_RE = re.compile(r"\b(?:n|N)\s*=\s*([1-9]\d{1,4})\b")
K12_RE = re.compile(r"\bk-?12\b|primary school|elementary school|secondary school students|"
                    r"high school students|pupils", re.I)
HE_RE = re.compile(r"universit|higher education|undergraduate|postgraduate|college students", re.I)
COMPONENT_RE = re.compile(
    r"information quality|system quality|service quality|content quality|instructor quality|"
    r"course content|learning resources|interactiv|communicat|forum|collaborat|"
    r"assessment|feedback|quiz|assignment|engagement|satisfaction|academic performance|"
    r"perceived usefulness|learning outcome", re.I)


def slug(rec):
    doi = (rec.get("doi") or "").replace("/", "_").replace(".", "-")
    return doi or (rec.get("openalex") or "").rsplit("/", 1)[-1]


def main():
    for d in (SRC, TXT, OUT):
        os.makedirs(d, exist_ok=True)
    cands = json.load(open(os.path.join(OUT, "search_candidates.json")))
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept": "application/pdf,*/*"})

    out = []
    for i, c in enumerate(cands, 1):
        if not c.get("pdf_url"):
            c.update(status="no_pdf")
            out.append(c)
            continue
        key = slug(c)
        pdf = os.path.join(SRC, key + ".pdf")
        txt = os.path.join(TXT, key + ".txt")
        if not os.path.exists(txt):
            if not os.path.exists(pdf):
                try:
                    r = session.get(c["pdf_url"], timeout=45, allow_redirects=True)
                    if r.status_code == 200 and r.content[:4] == b"%PDF":
                        open(pdf, "wb").write(r.content)
                    else:
                        c.update(status=f"dl_fail_{r.status_code}")
                        out.append(c)
                        time.sleep(0.4)
                        continue
                except Exception as e:  # noqa: BLE001
                    c.update(status=f"dl_err_{type(e).__name__}")
                    out.append(c)
                    continue
            subprocess.run(["pdftotext", "-layout", pdf, txt],
                           capture_output=True, timeout=120)
        if not os.path.exists(txt):
            c.update(status="convert_fail")
            out.append(c)
            continue

        body = open(txt, encoding="utf-8", errors="replace").read()
        ns = [int(x) for x in N_RE.findall(body)]
        c.update(
            status="screened",
            words=len(body.split()),
            has_matrix_keyword=bool(MATRIX_RE.search(body)),
            triangular_blocks=len(TRIROW_RE.findall(body)),
            n_candidates=sorted(set(ns), reverse=True)[:5],
            k12_hits=len(K12_RE.findall(body)),
            he_hits=len(HE_RE.findall(body)),
            component_hits=len(set(m.group(0).lower() for m in COMPONENT_RE.finditer(body))),
            txt=txt,
        )
        c["usable_score"] = (
            (3 if c["has_matrix_keyword"] else 0)
            + min(c["triangular_blocks"], 6)
            + min(c["component_hits"], 8)
            + (2 if c["he_hits"] > 2 else 0)
            - (6 if c["k12_hits"] > 2 and c["he_hits"] < 3 else 0)
        )
        out.append(c)
        print(f"{i:3d}/{len(cands)} score={c['usable_score']:3d} "
              f"mtx={int(c['has_matrix_keyword'])} tri={c['triangular_blocks']:3d} "
              f"{(c['title'] or '')[:58]}")

    out.sort(key=lambda r: -(r.get("usable_score") or -99))
    json.dump(out, open(os.path.join(OUT, "topup_screen.json"), "w"), indent=2)
    good = [c for c in out if (c.get("usable_score") or 0) >= 10]
    print(f"\n{len(good)} candidates scored >= 10 (likely to carry an extractable matrix)")
    print(f"-> {OUT}/topup_screen.json")


if __name__ == "__main__":
    main()
