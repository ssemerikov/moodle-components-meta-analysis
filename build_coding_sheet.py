#!/usr/bin/env python3
"""Build coding_sheet.csv from the extracted full texts.

Every row records the reported construct names, the mapping rule applied
(see mapping_rules.md), the source table, and the resulting r. Nothing here is
hand-averaged silently: where a study reports several indicators of one pair,
the components are listed in `source_values` and averaged under rule I1.

Run: python3 build_coding_sheet.py  ->  coding_sheet.csv + out/coding_summary.txt
"""
import csv
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# study-level metadata
STUDIES = {
    "Fadieieva2024418": dict(n=985, unit="course", modality="behavioural_trace", platform="Moodle",
                             tier=1, country="Ukraine", year=2024, level="higher",
                             source="ADANCO result.xls, Inter-Construct Correlations"),
    "Damnjanovic2015496": dict(n=255, unit="student", modality="self_report", platform="Moodle",
                               tier=1, country="Serbia/Multiple", year=2015, level="higher",
                               source="Table 3, Fornell-Larcker"),
    "Rabaa'i2021397": dict(n=387, unit="student", modality="self_report", platform="Moodle",
                           tier=1, country="Kuwait", year=2021, level="higher",
                           source="Table 4, Fornell-Larcker"),
    "Aida2023": dict(n=124, unit="student", modality="behavioural_trace", platform="Moodle",
                     tier=1, country="Japan", year=2023, level="higher",
                     source="Section 3.1, Pearson correlations"),
    "Nagy2018": dict(n=89, unit="student", modality="self_report", platform="Moodle",
                     tier=1, country="Hungary", year=2018, level="higher",
                     source="Table 4, correlation matrix", doi="10.19173/irrodl.v19i1.2886"),
    "Al-Azawei2019Moodle": dict(n=143, unit="student", modality="self_report", platform="Moodle",
                              tier=1, country="Iraq", year=2019, level="higher",
                              source="Moodle survey block, Fornell-Larcker", doi="10.28945/4360"),
    "Yilmaz2023": dict(n=212, unit="student", modality="self_report", platform="LMS-generic",
                       tier=2, country="Turkey", year=2023, level="higher",
                       source="Table 1, correlation matrix"),
    "Muibi2024": dict(n=150, unit="student", modality="self_report", platform="LMS-mixed",
                      tier=2, country="Nigeria", year=2024, level="higher",
                      source="Table 2, Pearson correlation matrix"),
    "Alshehri2020": dict(n=605, unit="student", modality="self_report", platform="Blackboard",
                           tier=2, country="Saudi Arabia", year=2020, level="higher",
                           source="Table 4, Fornell-Larcker", doi="10.28945/4659"),
    "Wibowo2020": dict(n=359, unit="student", modality="self_report", platform="LMS-generic",
                       tier=2, country="Indonesia", year=2020, level="higher",
                       source="Table 4, Fornell-Larcker", doi="10.28945/4489"),
    "Alshurideh2019": dict(n=300, unit="student", modality="self_report", platform="LMS-mobile",
                        tier=2, country="Jordan", year=2019, level="higher",
                        source="Table 6, Fornell-Larcker", doi="10.3991/ijim.v13i11.10300"),
}

# (study, pair, mapped_a, mapped_b, rules, reported labels, values[])
ROWS = [
    # --- Fadieieva / KSPU: complete matrix from ADANCO ---
    ("Fadieieva2024418", "Information-Resources",     "M1", "M2", "Information~Resources", [0.108110]),
    ("Fadieieva2024418", "Information-Activities",    "M1", "M3", "Information~Activities", [0.028978]),
    ("Fadieieva2024418", "Information-Communication", "M1", "M4", "Information~Communication", [-0.016287]),
    ("Fadieieva2024418", "Information-Assessment",    "M1", "M5", "Information~Assessment", [0.475089]),
    ("Fadieieva2024418", "Resources-Activities",      "M2", "M3", "Resources~Activities", [0.492823]),
    ("Fadieieva2024418", "Resources-Communication",   "M2", "M4", "Resources~Communication", [0.338310]),
    ("Fadieieva2024418", "Resources-Assessment",      "M2", "M5", "Resources~Assessment", [0.038267]),
    ("Fadieieva2024418", "Activities-Communication",  "M3", "M4", "Activities~Communication", [0.784759]),
    ("Fadieieva2024418", "Activities-Assessment",     "M3", "M5", "Activities~Assessment", [-0.005711]),
    ("Fadieieva2024418", "Communication-Assessment",  "M4", "M5", "Communication~Assessment", [0.004331]),

    # --- Damnjanovic 2015 ---
    ("Damnjanovic2015496", "Information-Communication", "M1", "M4", "INFQUAL~COMM", [0.5884]),
    ("Damnjanovic2015496", "Information-Resources",     "M1", "M2", "INFQUAL~SYSQUAL", [0.6555]),
    ("Damnjanovic2015496", "Resources-Communication",   "M2", "M4", "SYSQUAL~COMM", [0.5546]),
    ("Damnjanovic2015496", "Information-Satisfaction",  "M1", "M6", "INFQUAL~SATISF", [0.5922]),
    ("Damnjanovic2015496", "Communication-Satisfaction", "M4", "M6", "COMM~SATISF", [0.6605]),
    ("Damnjanovic2015496", "Resources-Satisfaction",    "M2", "M6", "SYSQUAL~SATISF", [0.5372]),
    ("Damnjanovic2015496", "Information-AcademicPerformance", "M1", "M7", "INFQUAL~PEROUTC", [0.6215]),
    ("Damnjanovic2015496", "Communication-AcademicPerformance", "M4", "M7", "COMM~PEROUTC", [0.7394]),
    ("Damnjanovic2015496", "Resources-AcademicPerformance", "M2", "M7", "SYSQUAL~PEROUTC", [0.5511]),

    # --- Rabaa'i 2021: only SIN (systems interactivity) and SAT are mappable;
    #     CON is Confirmation (ECM), not content.
    ("Rabaa'i2021397", "Activities-Satisfaction", "M3", "M6", "SIN~SAT", [0.701]),

    # --- Aida 2023 (behavioural trace) ---
    ("Aida2023", "Resources-AcademicPerformance",  "M2", "M7", "lecture videos viewed~final exam", [0.38]),
    ("Aida2023", "Activities-AcademicPerformance", "M3", "M7", "quiz attempts~final exam", [0.63]),

    # --- Nagy 2018 (A1: student-content -> Resources; I1: LTI and LLI averaged) ---
    ("Nagy2018", "Communication-Satisfaction", "M4", "M6", "LTI~SAT; LLI~SAT", [0.69, 0.53]),
    ("Nagy2018", "Resources-Satisfaction",     "M2", "M6", "video usage~SAT", [0.44]),
    ("Nagy2018", "Resources-Communication",    "M2", "M4", "U~LTI; U~LLI", [0.25, 0.33]),
    ("Nagy2018", "Resources-AcademicPerformance", "M2", "M7", "U~LP", [0.25]),
    ("Nagy2018", "Communication-AcademicPerformance", "M4", "M7", "LTI~LP; LLI~LP", [0.12, 0.22]),

    # --- Alenezi 2019, Moodle survey block only ---
    ("Al-Azawei2019Moodle", "Information-Resources",     "M1", "M2", "IQ~SQ", [0.669]),
    ("Al-Azawei2019Moodle", "Information-Satisfaction",  "M1", "M6", "IQ~US", [0.674]),
    ("Al-Azawei2019Moodle", "Resources-Satisfaction",    "M2", "M6", "SQ~US", [0.654]),
    ("Al-Azawei2019Moodle", "Information-AcademicPerformance", "M1", "M7", "IQ~NB", [0.665]),
    ("Al-Azawei2019Moodle", "Resources-AcademicPerformance",  "M2", "M7", "SQ~NB", [0.641]),

    # --- Yilmaz 2023 (tier 2) ---
    ("Yilmaz2023", "Communication-Satisfaction", "M4", "M6", "student-instructor~SAT; student-student~SAT", [0.404, 0.213]),
    ("Yilmaz2023", "Resources-Satisfaction",     "M2", "M6", "student-content~SAT (A1)", [0.435]),
    ("Yilmaz2023", "Resources-Communication",    "M2", "M4", "student-content~student-instructor; ~student-student (A1)", [0.857, 0.659]),

    # --- Muibi 2024 (tier 2) ---
    ("Muibi2024", "Resources-AcademicPerformance",  "M2", "M7", "online library~LAA", [0.594]),
    ("Muibi2024", "Information-AcademicPerformance", "M1", "M7", "course module/study guide~LAA", [0.395]),
    ("Muibi2024", "Communication-AcademicPerformance", "M4", "M7", "tutor-learner & learner-learner~LAA", [0.442]),
    ("Muibi2024", "Information-Resources",      "M1", "M2", "OCMSG~OLOL", [0.355]),
    ("Muibi2024", "Information-Communication",  "M1", "M4", "OCMSG~OLTLLLI", [0.671]),
    ("Muibi2024", "Resources-Communication",    "M2", "M4", "OLOL~OLTLLLI", [0.494]),

    # --- Alshammari 2020 (tier 2, Blackboard) - the Assessment evidence ---
    ("Alshehri2020", "Information-Assessment", "M1", "M5", "Information Quality~Instructional Assessment", [0.67]),
    ("Alshehri2020", "Information-Resources",  "M1", "M2", "Information Quality~E-learning System", [0.58]),
    ("Alshehri2020", "Resources-Assessment",   "M2", "M5", "E-learning System~Instructional Assessment", [0.69]),

    # --- Wibowo 2020 (tier 2) ---
    ("Wibowo2020", "Resources-Satisfaction",     "M2", "M6", "Learning Content~Satisfaction", [0.621]),
    ("Wibowo2020", "Communication-Satisfaction", "M4", "M6", "Interaction~Satisfaction", [0.408]),
    ("Wibowo2020", "Resources-Communication",    "M2", "M4", "Learning Content~Interaction", [0.565]),

    # --- Almaiah 2019 (tier 2) ---
    ("Alshurideh2019", "Information-Resources", "M1", "M2", "Information Quality~Content Quality", [0.439]),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(HERE, "coding_sheet.csv")
    fields = ["study_key", "doi", "year", "country", "platform", "tier", "level", "n", "unit",
              "measurement_modality", "relationship", "construct_a", "construct_b",
              "mapping_rule_a", "mapping_rule_b", "reported_constructs", "source_values",
              "r", "fisher_z", "se_z", "source_table"]
    out = []
    for key, rel, ra, rb, labels, vals in ROWS:
        m = STUDIES[key]
        r = statistics.fmean(vals)
        r = max(min(r, 0.999), -0.999)
        z = 0.5 * math.log((1 + r) / (1 - r))
        se = 1 / math.sqrt(m["n"] - 3)
        a, b = rel.split("-", 1)
        out.append({
            "study_key": key, "doi": m.get("doi", ""), "year": m["year"], "country": m["country"],
            "platform": m["platform"], "tier": m["tier"], "level": m["level"], "n": m["n"],
            "unit": m["unit"], "measurement_modality": m["modality"], "relationship": rel,
            "construct_a": a, "construct_b": b, "mapping_rule_a": ra, "mapping_rule_b": rb,
            "reported_constructs": labels,
            "source_values": ";".join(f"{v:g}" for v in vals),
            "r": round(r, 4), "fisher_z": round(z, 4), "se_z": round(se, 4),
            "source_table": m["source"],
        })

    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(out)

    from collections import Counter
    rel_k = Counter(r["relationship"] for r in out)
    print(f"{len(out)} effect sizes from {len(set(r['study_key'] for r in out))} studies -> {path}\n")
    print(f"{'relationship':34s} {'k':>2s} {'k(tier1)':>8s}  {'N':>6s}")
    print("-" * 60)
    for rel, k in rel_k.most_common():
        rows = [r for r in out if r["relationship"] == rel]
        k1 = sum(1 for r in rows if r["tier"] == 1)
        print(f"{rel:34s} {k:2d} {k1:8d}  {sum(r['n'] for r in rows):6d}")
    print("-" * 60)
    print(f"relationships with k>=3: {sum(1 for v in rel_k.values() if v >= 3)}")
    print(f"relationships with k>=3 in tier 1 only: "
          f"{sum(1 for rel in rel_k if sum(1 for r in out if r['relationship']==rel and r['tier']==1) >= 3)}")
    json.dump(STUDIES, open(os.path.join(OUT, "studies.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
