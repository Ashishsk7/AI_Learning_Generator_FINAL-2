"""Structural validation of generated material.

IMPORTANT: these checks verify structure and completeness only. They cannot
confirm that facts, MCQ answers or explanations are correct. A human must do
that using HUMAN_REVIEW_CHECKLIST.
"""
import re
from dataclasses import dataclass, field

HUMAN_REVIEW_CHECKLIST = [
    "Concepts and definitions are technically correct for the topic.",
    "Each MCQ's marked answer is truly correct and the other three options are wrong.",
    "Each MCQ explanation agrees with the marked answer.",
    "Descriptive answers are correct and complete.",
    "All content is relevant to the selected topic and syllabus.",
    "Language and difficulty suit the selected student level.",
    "No invented references, statistics or quotations.",
]

LIST_KEYS = ["study_notes", "definitions", "concept_explanations", "examples",
             "step_by_step", "mcqs", "descriptive_questions", "revision_points"]
ITEM_FIELDS = {
    "study_notes": ["heading", "content"], "definitions": ["term", "definition"],
    "concept_explanations": ["concept", "explanation"], "examples": ["title", "description"],
    "step_by_step": ["title", "steps"], "descriptive_questions": ["question", "answer"],
}
PLACEHOLDER_RE = re.compile(r"lorem ipsum|\bTODO\b|\[insert|\bTBD\b", re.I)


@dataclass
class ValidationReport:
    checks: list = field(default_factory=list)  # (name, passed, detail)

    def add(self, name, passed, detail=""):
        self.checks.append({"check": name, "passed": bool(passed), "detail": detail})

    @property
    def passed(self):
        return bool(self.checks) and all(c["passed"] for c in self.checks)

    @property
    def summary(self):
        ok = sum(c["passed"] for c in self.checks)
        return f"{ok}/{len(self.checks)} structural checks passed"

    @property
    def failures(self):
        return [f'{c["check"]}: {c["detail"]}' for c in self.checks if not c["passed"]]


def _text(v):
    return isinstance(v, str) and len(v.strip()) >= 5


def normalise_material(data):
    """Light clean-up: MCQ answer letters such as 'b' or 'B)' become 'B'."""
    if isinstance(data, dict):
        for q in data.get("mcqs") or []:
            if isinstance(q, dict) and isinstance(q.get("correct_option"), str):
                m = re.match(r"\s*([A-Da-d])\b", q["correct_option"])
                if m:
                    q["correct_option"] = m.group(1).upper()
    return data


def validate_material(data, sections, num_mcq=5, num_desc=3) -> ValidationReport:
    rep = ValidationReport()
    if not isinstance(data, dict) or not data:
        rep.add("Response is a non-empty JSON object", False, "Empty or malformed response")
        return rep
    rep.add("Response is a non-empty JSON object", True)

    for key in sections:
        val = data.get(key)
        present = bool(val)
        rep.add(f"Section present: {key}", present, "" if present else "missing or empty")
        if not present:
            continue
        if key == "introduction":
            rep.add("introduction is text of useful length", isinstance(val, str) and len(val.split()) >= 20,
                    f"{len(val.split()) if isinstance(val, str) else 0} words")
        elif key == "revision_points":
            rep.add("revision_points are non-empty strings", isinstance(val, list) and all(_text(x) for x in val))
        elif key in ITEM_FIELDS:
            ok = isinstance(val, list) and all(
                isinstance(i, dict) and all(i.get(f) for f in ITEM_FIELDS[key]) for i in val)
            rep.add(f"{key}: every item has {', '.join(ITEM_FIELDS[key])}", ok)

    if "mcqs" in sections and data.get("mcqs"):
        mcqs = data["mcqs"] if isinstance(data["mcqs"], list) else []
        rep.add("MCQ count matches request", len(mcqs) == num_mcq, f"expected {num_mcq}, got {len(mcqs)}")
        bad4 = bad_ans = bad_exp = dup = 0
        for q in mcqs:
            opts = q.get("options") if isinstance(q, dict) else None
            if not (isinstance(opts, list) and len(opts) == 4 and all(_text(o) or (isinstance(o, str) and o.strip()) for o in opts)):
                bad4 += 1
            elif len({o.strip().lower() for o in opts}) < 4:
                dup += 1
            if not (isinstance(q, dict) and q.get("correct_option") in ("A", "B", "C", "D")):
                bad_ans += 1
            if not (isinstance(q, dict) and _text(q.get("explanation"))):
                bad_exp += 1
        rep.add("Every MCQ has exactly 4 non-empty options", bad4 == 0, f"{bad4} MCQ(s) failed")
        rep.add("MCQ options are distinct", dup == 0, f"{dup} MCQ(s) with duplicate options")
        rep.add("Every MCQ has an answer key (A-D)", bad_ans == 0, f"{bad_ans} MCQ(s) failed")
        rep.add("Every MCQ has an explanation", bad_exp == 0, f"{bad_exp} MCQ(s) failed")

    if "descriptive_questions" in sections and data.get("descriptive_questions"):
        dq = data["descriptive_questions"] if isinstance(data["descriptive_questions"], list) else []
        rep.add("Descriptive question count matches request", len(dq) == num_desc,
                f"expected {num_desc}, got {len(dq)}")
        short = sum(1 for d in dq if not (isinstance(d, dict) and len(str(d.get("answer", "")).split()) >= 10))
        rep.add("Every descriptive answer has at least 10 words", short == 0, f"{short} too short")

    blob = str(data)
    rep.add("No obvious placeholder text", not PLACEHOLDER_RE.search(blob))
    return rep
