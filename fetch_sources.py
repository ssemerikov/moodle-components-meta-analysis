#!/usr/bin/env python3
"""Retrieve full texts of the studies claimed as included in the meta-analysis.

Tries, per study: a known direct PDF URL, then Unpaywall's best OA location, then
Semantic Scholar's openAccessPdf. Saves whatever arrives to sources/ and records
the outcome in out/retrieval_log.json so that attrition can be reported honestly.

A study we cannot obtain cannot stay in the pool.
"""
import json
import os
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
OUT = os.path.join(HERE, "out")
EMAIL = "semerikov@gmail.com"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

# study_key -> (doi, direct_pdf_url_or_None)
STUDIES = {
    "Damnjanovic2015496":   ("10.1080/10494820.2013.789062", None),
    "Althunibat2023":       ("10.1155/2023/6659245", "https://downloads.hindawi.com/journals/ahci/2023/6659245.pdf"),
    "Alshahrani2022":       ("10.3390/app12010074", "https://www.mdpi.com/2076-3417/12/1/74/pdf"),
    "Rabaa'i2021397":       ("10.28945/4842", "https://www.informingscience.org/Publications/4842?Type=DownloadArticle"),
    "Nguyen20243638":       ("10.1080/10494820.2023.2187422", None),
    "Aida2023":             ("10.3390/educsci13101005", "https://www.mdpi.com/2227-7102/13/10/1005/pdf"),
    "Poondej201956":        ("10.1108/ITSE-06-2019-0030", None),
    "Bradley2023":          ("10.1002/ase.2276", None),
    "Li2024":               ("10.3390/bs14040271", "https://www.mdpi.com/2076-328X/14/4/271/pdf"),
    "Zainil2023":           ("", "https://www.e-iji.net/dosyalar/iji_2023_4_57.pdf"),
    "Shah2024":             ("10.1504/ijlt.2024.137896", None),
    "Rizwan2025":           ("10.1109/ACCESS.2025.3533915", None),
    "Eltahir2024":          ("10.34190/ejel.22.9.3639", "https://academic-publishing.org/index.php/ejel/article/view/3639/2313"),
    "Yilmaz2023":           ("10.55982/openpraxis.15.3.578", None),
    "Wang2024":             ("10.1007/s10639-024-12451-2", None),
    "Somabut2024":          ("10.1007/s10639-024-13276-9", None),
    "Costa2023":            ("10.1021/acs.jchemed.2c00741", None),
    "Dahlke2024":           ("10.1080/02701960.2024.2378454", None),
    "Guinez-Molinos2024":   ("10.2196/45413", "https://mededu.jmir.org/2024/1/e45413/PDF"),
    "Yurtkan2023":          ("10.59277/ROMJIST.2023.2.01", None),
    "Kalaitzopoulou2023":   ("10.3390/info14050287", "https://www.mdpi.com/2078-2489/14/5/287/pdf"),
    "Muibi2024":            ("10.33407/itlt.v99i1.5425", "https://journal.iitta.gov.ua/index.php/itlt/article/download/5425/2181"),
}


def try_download(url, dest, session):
    try:
        r = session.get(url, timeout=45, allow_redirects=True)
        ctype = r.headers.get("content-type", "")
        if r.status_code == 200 and (
            "pdf" in ctype.lower() or r.content[:4] == b"%PDF"
        ):
            with open(dest, "wb") as fh:
                fh.write(r.content)
            return True, f"{r.status_code} {ctype} {len(r.content)}B"
        return False, f"{r.status_code} {ctype}"
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {str(e)[:60]}"


def unpaywall_pdf(doi, session):
    try:
        r = session.get(f"https://api.unpaywall.org/v2/{doi}?email={EMAIL}", timeout=30)
        loc = (r.json().get("best_oa_location") or {})
        return loc.get("url_for_pdf") or loc.get("url")
    except Exception:  # noqa: BLE001
        return None


def s2_pdf(doi, session):
    try:
        r = session.get(
            f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=openAccessPdf",
            timeout=30,
        )
        return (r.json().get("openAccessPdf") or {}).get("url")
    except Exception:  # noqa: BLE001
        return None


def main():
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept": "application/pdf,*/*"})

    only = sys.argv[1:] or None
    log = {}
    logpath = os.path.join(OUT, "retrieval_log.json")
    if os.path.exists(logpath):
        log = json.load(open(logpath))

    for key, (doi, direct) in STUDIES.items():
        if only and key not in only:
            continue
        dest = os.path.join(SRC, f"{key}.pdf")
        if os.path.exists(dest) and os.path.getsize(dest) > 20000:
            log[key] = {"status": "have", "doi": doi, "path": dest}
            print(f"{key:24s} HAVE")
            continue

        attempts = []
        got = False
        candidates = [("direct", direct)] if direct else []
        if doi:
            candidates.append(("unpaywall", unpaywall_pdf(doi, session)))
            candidates.append(("s2", s2_pdf(doi, session)))
        for label, url in candidates:
            if not url:
                attempts.append(f"{label}:none")
                continue
            ok, msg = try_download(url, dest, session)
            attempts.append(f"{label}:{msg}")
            if ok:
                got = True
                break
            time.sleep(1)

        log[key] = {
            "status": "retrieved" if got else "FAILED",
            "doi": doi,
            "attempts": attempts,
            "path": dest if got else None,
        }
        print(f"{key:24s} {'OK' if got else 'FAIL'}  {' | '.join(attempts)[:110]}")

    with open(logpath, "w") as fh:
        json.dump(log, fh, indent=2)
    ok = sum(1 for v in log.values() if v["status"] in ("retrieved", "have"))
    print(f"\nretrieved {ok} of {len(STUDIES)}; log -> {logpath}")


if __name__ == "__main__":
    main()
