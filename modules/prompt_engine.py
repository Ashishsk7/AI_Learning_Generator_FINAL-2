"""Prompt engine: builds the three prompt strategies from the same user inputs.

All three strategies receive an identical MaterialRequest so that their
outputs can be compared fairly. Templates live in prompts/*.txt and use
<<PLACEHOLDER>> markers (not braces, because the JSON schema contains braces).
"""
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPT_DIR = ROOT / "prompts"

STRATEGIES = {
    "basic": ("Prompt 1 - Basic", "prompt_1_basic.txt"),
    "structured": ("Prompt 2 - Structured", "prompt_2_structured.txt"),
    "advanced": ("Prompt 3 - Advanced Personalised", "prompt_3_advanced.txt"),
}

LEVELS = ["Beginner", "Intermediate", "Advanced"]

LEVEL_GUIDE = {
    "Beginner": "Use simple language, explain basic concepts only, define every technical term and use relatable everyday examples. Questions test recall and basic understanding.",
    "Intermediate": "Give detailed explanations with practical applications and moderate complexity. Questions test understanding and application.",
    "Advanced": "Give technical depth, complex examples, edge cases and trade-offs. Questions test analysis and evaluation.",
}

# key -> (label, schema fragment shown to the model)
SECTIONS = {
    "introduction": ("Topic introduction", '"introduction": "string (80-150 words)"'),
    "study_notes": ("Structured study notes", '"study_notes": [{"heading": "string", "content": "string"}]  (3-6 items)'),
    "definitions": ("Important definitions", '"definitions": [{"term": "string", "definition": "string"}]  (4-8 items)'),
    "concept_explanations": ("Concept explanations", '"concept_explanations": [{"concept": "string", "explanation": "string"}]  (2-5 items)'),
    "examples": ("Practical examples", '"examples": [{"title": "string", "description": "string"}]  (2-4 items)'),
    "step_by_step": ("Step-by-step explanations", '"step_by_step": [{"title": "string", "steps": ["string"]}]  (1-3 items)'),
    "mcqs": ("MCQs with answers and explanations",
             '"mcqs": [{"question": "string", "options": ["text A", "text B", "text C", "text D"], "correct_option": "A|B|C|D", "explanation": "string"}]  (exactly <<NUM_MCQ>> items; options without letter prefixes)'),
    "descriptive_questions": ("Descriptive questions with answers",
                              '"descriptive_questions": [{"question": "string", "answer": "string"}]  (exactly <<NUM_DESC>> items)'),
    "revision_points": ("Important revision points", '"revision_points": ["string"]  (5-8 items)'),
}


@dataclass
class MaterialRequest:
    subject: str
    topic: str
    level: str = "Beginner"
    objectives: str = ""
    style: str = "Clear and simple"
    sections: list = field(default_factory=lambda: list(SECTIONS))
    num_mcq: int = 5
    num_desc: int = 3


def build_schema(req: MaterialRequest) -> str:
    parts = [SECTIONS[k][1] for k in SECTIONS if k in req.sections]
    text = "{\n  " + ",\n  ".join(parts) + "\n}"
    return text.replace("<<NUM_MCQ>>", str(req.num_mcq)).replace("<<NUM_DESC>>", str(req.num_desc))


def load_template(strategy: str) -> str:
    return (PROMPT_DIR / STRATEGIES[strategy][1]).read_text(encoding="utf-8")


def build_prompt(strategy: str, req: MaterialRequest) -> str:
    """Fill the chosen template using the shared request values."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown prompt strategy: {strategy}")
    values = {
        "SUBJECT": req.subject.strip(),
        "TOPIC": req.topic.strip(),
        "LEVEL": req.level,
        "OBJECTIVES": req.objectives.strip() or "(none given - cover the core ideas of the topic)",
        "STYLE": req.style.strip() or "Clear and simple",
        "SECTION_LIST": ", ".join(SECTIONS[k][0] for k in SECTIONS if k in req.sections),
        "LEVEL_GUIDE": LEVEL_GUIDE[req.level],
        "NUM_MCQ": str(req.num_mcq),
        "NUM_DESC": str(req.num_desc),
        "SCHEMA": build_schema(req),
    }
    text = load_template(strategy)
    for key, val in values.items():
        text = text.replace(f"<<{key}>>", val)
    return text


# ---- Demonstrations shown in the Prompt Lab (illustrative text, not results) ----
TECHNIQUE_DEMOS = [
    ("Role-based prompting", "Assign the model a role so tone and depth match the task.",
     "You are a university lecturer who prepares study material.",
     "Used in Prompt 1 (short role), Prompt 2 (ROLE) and Prompt 3 (expert educator role)."),
    ("Zero-shot prompting", "Give the task with no worked example.",
     'Write study material about "Python Loops" for Beginner students.',
     "Prompts 1 and 2 are zero-shot."),
    ("Few-shot prompting", "Include one or more worked examples so the model copies the format.",
     'Example MCQ: {"question": "...", "options": [...], "correct_option": "B", "explanation": "..."}',
     "Prompt 3 includes one worked MCQ as a format example (the example is deliberately unrelated to the topic)."),
    ("Contextual prompting", "Supply background about audience and purpose.",
     "The material will be reviewed by a human before reaching students.",
     "Prompt 2 (CONTEXT) and Prompt 3 (DETAILED CONTEXT)."),
    ("Constraint-based prompting", "State hard limits on content and format.",
     "Exactly four options per MCQ; do not invent statistics or references.",
     "Prompt 2 (CONSTRAINTS) and Prompt 3 (QUALITY and ACCURACY CONSTRAINTS)."),
    ("Prompt iteration", "Improve a prompt step by step based on observed weaknesses.",
     "Prompt 1 -> add structure (Prompt 2) -> add personalisation, accuracy rules and self-review (Prompt 3).",
     "See prompts/comparison.md. Real iteration notes should be added after running the tests."),
    ("Prompt debugging", "Find the cause of a bad output and edit the prompt to fix it.",
     "Illustrative scenario: if a model returns 3 options per MCQ, add 'exactly four options' to the constraints and use the validator to confirm.",
     "The validator reports exactly which rule failed, which guides the fix."),
    ("Task decomposition", "Split one large task into smaller ordered tasks.",
     "Step 1 explain concepts -> Step 2 give examples -> Step 3 write MCQs -> Step 4 write descriptive questions.",
     "Prompt 3 lists parts in a fixed order; the app also lets you choose which parts to generate, which shortens each request."),
]
