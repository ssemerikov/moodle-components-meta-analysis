#!/usr/bin/env python3
"""Targeted top-up search for studies that can actually enter a correlation synthesis.

The original search screened on topic only, which is why 9 of the 23 retrieved
studies turned out to use designs that cannot yield a bivariate association. This
search adds that criterion up front: we look for LMS/Moodle studies in higher
education that report a correlation matrix, a Fornell-Larcker table, or bivariate
r values -- which in practice means the PLS-SEM / SEM / correlational literature.

Source: OpenAlex (no key required, gives abstracts and OA locations).
Writes out/search_candidates.json. Screening happens in screen_candidates.py.
"""
import json
import os
import re
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
MAILTO = "semerikov@gmail.com"
BASE = "https://api.openalex.org/works"

# Each query pairs the platform/topic with a design marker that implies a
# reported association matrix.
QUERIES = [
    "Moodle structural equation model student satisfaction",
    "Moodle PLS-SEM higher education",
    "learning management system PLS-SEM student satisfaction higher education",
    "learning management system structural equation modeling academic performance university",
    "Moodle correlation student engagement academic performance university",
    "LMS acceptance partial least squares university students",
    "learning management system e-learning quality satisfaction SEM university",
    "Moodle log data student performance correlation learning analytics",
    "virtual learning environment student satisfaction structural equation higher education",
    "online learning platform interaction satisfaction correlation university students",
]

YEAR_FROM, YEAR_TO = 2015, 2026

TOPIC_RE = re.compile(
    r"moodle|learning management system|\blms\b|virtual learning environment|"
    r"e-?learning platform|online learning platform|blackboard|canvas lms",
    re.I,
)
DESIGN_RE = re.compile(
    r"structural equation|pls-?sem|partial least squares|correlation|"
    r"path (analysis|coefficient)|regression|factor analysis",
    re.I,
)
HE_RE = re.compile(r"universit|higher education|undergraduate|postgraduate|college|tertiary", re.I)
EXCLUDE_RE = re.compile(r"\bk-?12\b|primary school|elementary school|secondary school|high school pupils", re.I)


def inverted_to_text(inv):
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def search(query, session):
    params = {
        "search": query,
        "filter": f"from_publication_date:{YEAR_FROM}-01-01,to_publication_date:{YEAR_TO}-12-31,type:article",
        "per-page": 50,
        "mailto": MAILTO,
    }
    try:
        r = session.get(BASE, params=params, timeout=45)
        if r.status_code != 200:
            return [], f"HTTP {r.status_code}"
        return r.json().get("results", []), "ok"
    except Exception as e:  # noqa: BLE001
        return [], f"{type(e).__name__}: {str(e)[:50]}"


def main():
    os.makedirs(OUT, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": f"meta-analysis-rebuild ({MAILTO})"})

    seen, cands = {}, []
    for q in QUERIES:
        results, status = search(q, session)
        kept = 0
        for w in results:
            doi = (w.get("doi") or "").replace("https://doi.org/", "")
            key = doi or w.get("id", "")
            if not key or key in seen:
                continue
            title = w.get("title") or ""
            abstract = inverted_to_text(w.get("abstract_inverted_index"))
            blob = f"{title} {abstract}"
            if not TOPIC_RE.search(blob):
                continue
            if not DESIGN_RE.search(blob):
                continue
            oa = w.get("best_oa_location") or w.get("primary_location") or {}
            rec = {
                "doi": doi,
                "openalex": w.get("id"),
                "title": title,
                "year": w.get("publication_year"),
                "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                "cited_by": w.get("cited_by_count"),
                "is_oa": bool(w.get("open_access", {}).get("is_oa")),
                "pdf_url": oa.get("pdf_url"),
                "landing": oa.get("landing_page_url"),
                "abstract": abstract[:1500],
                "flag_higher_ed": bool(HE_RE.search(blob)),
                "flag_exclude_level": bool(EXCLUDE_RE.search(blob)),
                "found_by": q,
            }
            seen[key] = True
            cands.append(rec)
            kept += 1
        print(f"{status:>6}  +{kept:3d}  {q[:64]}")
        time.sleep(0.5)

    cands.sort(key=lambda r: (-(r["flag_higher_ed"]), r["flag_exclude_level"], -(r["cited_by"] or 0)))
    with open(os.path.join(OUT, "search_candidates.json"), "w") as fh:
        json.dump(cands, fh, indent=2)

    he = sum(1 for c in cands if c["flag_higher_ed"] and not c["flag_exclude_level"])
    oa = sum(1 for c in cands if c["is_oa"] and c["pdf_url"])
    print(f"\n{len(cands)} unique candidates; {he} flagged higher-ed; {oa} with a retrievable OA PDF")
    print(f"-> {OUT}/search_candidates.json")


if __name__ == "__main__":
    main()
