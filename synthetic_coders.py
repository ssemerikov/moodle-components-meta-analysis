#!/usr/bin/env python3
"""Synthetic coder panel: independent re-coding of the construct mapping by LLMs.

The revision is coded by a single coder, which is a real weakness. Rather than
claim a dual-coding process that did not happen, we test whether the published
mapping rules are reproducible: four large language models from four different
developers independently assign each reported construct to the framework, and we
measure their agreement with the primary coding and with each other.

Two conditions:
  rules  - the prompt contains the mapping rules from mapping_rules.md
  blind  - the prompt contains only the framework definitions

The contrast estimates how much work the published rules actually do. This is a
reproducibility check on the coding protocol, not a claim that model agreement
establishes construct validity.

Usage: python3 synthetic_coders.py [n_items]
Writes out/synthetic_coding.json
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

MODELS = [
    ("gpt-oss:120b-cloud", "OpenAI"),
    ("gemma4:cloud", "Google"),
    ("minimax-m3:cloud", "MiniMax"),
    ("nemotron-3-ultra:cloud", "NVIDIA"),
]

LABELS = ["Information", "Resources", "Activities", "Communication", "Assessment",
          "AcademicPerformance", "Engagement", "Satisfaction", "NotMappable"]

# published construct names, so a coder sees what a reader of the paper would
EXPAND = {
    ("Al-Azawei2019Moodle", "IQ"): "Information Quality",
    ("Al-Azawei2019Moodle", "SQ"): "System Quality",
    ("Al-Azawei2019Moodle", "US"): "User Satisfaction",
    ("Al-Azawei2019Moodle", "NB"): "Net Benefits (learning gains)",
    ("Damnjanovic2015496", "INFQUAL"): "Information Quality",
    ("Damnjanovic2015496", "COMM"): "Communicativeness",
    ("Damnjanovic2015496", "SYSQUAL"): "System Quality",
    ("Damnjanovic2015496", "SATISF"): "Satisfaction",
    ("Damnjanovic2015496", "PEROUTC"): "Performance Outcome",
    ("Rabaa'i2021397", "SIN"): "Systems Interactivity",
    ("Rabaa'i2021397", "SAT"): "Satisfaction",
    ("Muibi2024", "OCMSG"): "Online Course Module / Study Guide",
    ("Muibi2024", "OLOL"): "Online Library",
    ("Muibi2024", "OLTLLLI"): "Online learning for tutor-learner and learner-learner interaction",
    ("Muibi2024", "LAA"): "Learners' Academic Achievement",
    ("Nagy2018", "U"): "Educational video usage",
    ("Nagy2018", "LTI"): "Learner-teacher interaction",
    ("Nagy2018", "LLI"): "Learner-learner interaction",
    ("Nagy2018", "SAT"): "Learning satisfaction",
    ("Nagy2018", "LP"): "Learning performance",
    ("Wibowo2020", "LC"): "Learning Content",
    ("Wibowo2020", "IN"): "Interaction",
    ("Wibowo2020", "SA"): "Satisfaction",
    ("Alshurideh2019", "IQ"): "Information Quality",
    ("Alshurideh2019", "CQ"): "Content Quality",
    ("Yilmaz2023", "student-content"): "Student-content interaction",
    ("Yilmaz2023", "student-instructor"): "Student-instructor interaction",
    ("Yilmaz2023", "student-student"): "Student-student interaction",
    ("Yilmaz2023", "SAT"): "Satisfaction",
}

FRAMEWORK = """Framework categories (Moodle course components and student outcomes):
- Information: the course's descriptive and orienting material (title, staff details, level, status, navigation cues)
- Resources: content materials provided to students (files, links, pages, books, folders, multimedia, library, system/content quality)
- Activities: interactive elements students perform (quizzes, assignments, workshops, wikis, interactivity)
- Communication: tools and processes for interaction between people (forums, chat, messaging, instructor and peer interaction)
- Assessment: evaluation of student learning (graded items, rubrics, feedback)
- AcademicPerformance: achievement outcomes (grades, exam scores, achievement)
- Engagement: behavioural involvement outcomes (participation, usage as engagement)
- Satisfaction: students' subjective evaluation of the experience
- NotMappable: technology-acceptance or disposition constructs (perceived usefulness, ease of use, behavioural intention, self-efficacy, anxiety, social influence, facilitating conditions), or anything else that is not a course component or one of the listed outcomes"""

RULES = """Mapping rules to apply:
M1 Information quality, course information, course module/study guide, announcements -> Information
M2 Content quality, learning content, learning resources, course materials, online library, educational video usage, system quality, e-learning system quality -> Resources
M3 System interactivity, interactive activities, quiz attempts, assignment submissions, activity completion -> Activities
M4 Communicativeness, interaction (generic), student-instructor interaction, learner-teacher interaction, tutor-learner and learner-learner interaction, forums -> Communication
M5 Instructional assessment, feedback, grading, assessment quality -> Assessment
M6 Satisfaction, user satisfaction, learning satisfaction -> Satisfaction
M7 Academic performance, achievement, final exam score, learning performance, performance outcome, net benefits operationalised as learning gains -> AcademicPerformance
M8 Engagement, participation, actual use operationalised as behavioural engagement -> Engagement
A1 Student-content interaction -> Resources (the referent is material, not task)
A2 Unqualified "interaction" -> Communication
Acceptance and disposition constructs are NotMappable."""


class RateLimited(Exception):
    """Ollama cloud refused the request for quota reasons."""


def ask(model, prompt, tries=3):
    """Return a label, or raise RateLimited so the caller can stop cleanly.

    Errors are never silently recorded as a missing answer: a null in the output
    file would be indistinguishable from a model that genuinely refused to
    classify, which would corrupt the agreement statistics.
    """
    last = ""
    for attempt in range(tries):
        try:
            p = subprocess.run(["ollama", "run", model, prompt],
                               capture_output=True, text=True, timeout=240,
                               stdin=subprocess.DEVNULL)
            raw = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", p.stdout + p.stderr)
            if re.search(r"\b429\b|usage limit|Too Many Requests", raw):
                raise RateLimited(raw.strip()[:200])
            if re.search(r"\b(403|Forbidden|retired|Unauthorized)\b", raw):
                raise RateLimited(f"{model}: {raw.strip()[:160]}")
            lines = [l.strip() for l in raw.splitlines()
                     if l.strip() and "done thinking" not in l.lower()]
            last = lines[-1][:60] if lines else ""
            for l in reversed(lines):
                for lab in LABELS:
                    if re.search(rf"\b{lab}\b", l, re.I):
                        return lab
        except subprocess.TimeoutExpired:
            last = "timeout"
        time.sleep(2 * (attempt + 1))
    return f"UNPARSED:{last}"


def main():
    items = json.load(open(os.path.join(OUT, "coding_items.json")))
    if len(sys.argv) > 1:
        items = items[:int(sys.argv[1])]
    for it in items:
        it["display"] = EXPAND.get((it["study"], it["label"]), it["label"])

    results = {}
    path = os.path.join(OUT, "synthetic_coding.json")
    if os.path.exists(path):
        results = json.load(open(path))

    total = len(items) * len(MODELS) * 2
    done = 0
    stopped = None
    for cond in ("rules", "blind"):
        for model, vendor in MODELS:
            key = f"{cond}|{model}"
            results.setdefault(key, {})
            for it in items:
                iid = f"{it['study']}|{it['label']}"
                done += 1
                if results[key].get(iid) in LABELS:
                    continue
                body = FRAMEWORK + ("\n\n" + RULES if cond == "rules" else "")
                prompt = (
                    f"{body}\n\n"
                    f"A study of learning management systems reports a construct named:\n"
                    f"  \"{it['display']}\"\n\n"
                    f"Assign it to exactly one framework category. "
                    f"Reply with the single category name only, no explanation.")
                try:
                    results[key][iid] = ask(model, prompt)
                except RateLimited as e:
                    stopped = str(e)
                    json.dump(results, open(path, "w"), indent=2)
                    print(f"\nSTOPPED: rate limited at item {done}/{total}\n  {stopped}")
                    print(f"Partial results saved. Re-run later to resume where it left off.")
                    return 2
                if done % 20 == 0:
                    json.dump(results, open(path, "w"), indent=2)
                    print(f"  {done}/{total} ...", flush=True)
            json.dump(results, open(path, "w"), indent=2)
            ok = sum(1 for v in results[key].values() if v in LABELS)
            print(f"{cond:6s} {model:26s} ({vendor:7s}) parsed {ok}/{len(items)}", flush=True)

    json.dump(results, open(path, "w"), indent=2)
    print(f"\n-> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
