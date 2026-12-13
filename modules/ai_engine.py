"""AI engine with one interface for three providers: Mock, Gemini and Ollama.

generate(prompt, mode, request) always returns a GenerationResult. It never
falls back to mock output when a real provider fails: the error is returned.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from modules.prompt_engine import MaterialRequest, SECTIONS
from modules.validator import normalise_material

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODE_MOCK, MODE_GEMINI, MODE_OLLAMA = "Mock (no API)", "Gemini API", "Ollama (local)"
MODES = [MODE_MOCK, MODE_GEMINI, MODE_OLLAMA]
MAX_OUTPUT_TOKENS = 16384


@dataclass
class GenerationResult:
    ok: bool
    data: dict = None
    source: str = ""      # MOCK, GEMINI or OLLAMA
    model: str = ""
    error: str = ""
    raw_text: str = ""
    seconds: float = 0.0


def parse_json_response(text: str) -> dict:
    """Parse model text as JSON; tolerate markdown fences or surrounding text."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        obj = json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start == -1 or end <= start:
            raise ValueError("The response did not contain a JSON object.")
        obj = json.loads(cleaned[start:end + 1])
    if not isinstance(obj, dict):
        raise ValueError("The response JSON is not an object.")
    return obj


def _fail(source, model, msg, raw="", t0=None):
    return GenerationResult(False, None, source, model, msg, raw, time.time() - t0 if t0 else 0.0)


def _finish(source, model, text, t0):
    if not text or not text.strip():
        return _fail(source, model, "The model returned an empty response (it may have been blocked or cut off). Try again or request fewer sections.", t0=t0)
    try:
        data = normalise_material(parse_json_response(text))
    except (ValueError, json.JSONDecodeError) as exc:
        return _fail(source, model, f"The response was not valid JSON ({exc}). It may have been truncated; try fewer sections or fewer questions.", text, t0)
    return GenerationResult(True, data, source, model, "", text, time.time() - t0)


# ------------------------------------------------------------------ Mock
def _mock(req: MaterialRequest) -> GenerationResult:
    t0 = time.time()
    t, lvl = req.topic, req.level
    tag = "[MOCK SAMPLE - not AI generated] "
    depth = {"Beginner": "in simple words", "Intermediate": "with practical detail",
             "Advanced": "with technical depth"}[lvl]
    mcqs = [{
        "question": f"{tag}Sample question {i + 1} about {t} ({lvl} level). Which option is marked correct?",
        "options": [f"Sample option A{i + 1}", f"Sample option B{i + 1}", f"Sample option C{i + 1}", f"Sample option D{i + 1}"],
        "correct_option": "ABCD"[i % 4],
        "explanation": f"{tag}Placeholder explanation for question {i + 1}. Real explanations come only from a real AI model."}
        for i in range(req.num_mcq)]
    desc = [{"question": f"{tag}Sample descriptive question {i + 1} on {t}.",
             "answer": f"{tag}This placeholder answer exists only to test the interface, the PDF layout and the storage code. It says nothing true about {t}."}
            for i in range(req.num_desc)]
    data = {
        "introduction": f"{tag}This is placeholder text for an introduction to {t} in {req.subject}, written {depth}. It is used to test the application without an API key and must not be used as study material.",
        "study_notes": [{"heading": f"{tag}Sample heading {i + 1}", "content": f"Placeholder notes about {t} {depth}. No factual content."} for i in range(3)],
        "definitions": [{"term": f"{tag}Term {i + 1}", "definition": f"Placeholder definition related to {t}."} for i in range(4)],
        "concept_explanations": [{"concept": f"{tag}Concept {i + 1}", "explanation": f"Placeholder explanation of a concept in {t} {depth}."} for i in range(2)],
        "examples": [{"title": f"{tag}Example {i + 1}", "description": f"Placeholder example for {t}."} for i in range(2)],
        "step_by_step": [{"title": f"{tag}Sample procedure", "steps": ["Placeholder step one.", "Placeholder step two.", "Placeholder step three."]}],
        "mcqs": mcqs, "descriptive_questions": desc,
        "revision_points": [f"{tag}Revision point {i + 1} for {t}." for i in range(5)],
    }
    data = {k: v for k, v in data.items() if k in req.sections}
    return GenerationResult(True, data, "MOCK", "mock-generator", "", json.dumps(data), time.time() - t0)


# ---------------------------------------------------------------- Gemini

def _gemini(prompt: str) -> GenerationResult:
    t0 = time.time()
    model = os.getenv("GEMINI_MODEL", "").strip()
    key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key or key.startswith("your_"):
        return _fail("GEMINI", model, "No Gemini API key found. Check .env.")

    if not model:
        return _fail("GEMINI", model, "GEMINI_MODEL is not set in .env.")

    try:
        from google import genai
        from google.genai import errors, types
    except ImportError:
        return _fail("GEMINI", model, "google-genai package is not installed.")

    try:
        client = genai.Client(api_key=key)

        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.4,
                max_output_tokens=MAX_OUTPUT_TOKENS
            )
        )

        candidate = resp.candidates[0] if resp.candidates else None

        print("DEBUG finish reason:", getattr(candidate, "finish_reason", None))
        print("DEBUG usage:", resp.usage_metadata)
        print("DEBUG response length:", len(resp.text or ""))
        print("DEBUG response ending:", repr((resp.text or "")[-300:]))

        return _finish("GEMINI", model, resp.text or "", t0)

    except errors.APIError as exc:
        code = getattr(exc, "code", None)
        msg = str(getattr(exc, "message", "") or exc)

        if code == 429:
            text = "Rate limit or free-tier quota reached."
        elif code in (401, 403) or "api key" in msg.lower():
            text = "Gemini API key was rejected. Check .env."
        elif code == 404:
            text = f"Model '{model}' was not found. Check GEMINI_MODEL."
        elif code and code >= 500:
            text = "Gemini service reported a server error. Try again shortly."
        else:
            text = f"Gemini API error (code {code}): {msg[:300]}"

        return _fail("GEMINI", model, text, t0=t0)

    except Exception as exc:
        return _fail(
            "GEMINI",
            model,
            f"Could not complete request: {type(exc).__name__}: {str(exc)[:200]}",
            t0=t0
        )

# ---------------------------------------------------------------- Ollama
def _ollama(prompt: str) -> GenerationResult:
    t0 = time.time()
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "").strip()
    if not model:
        return _fail("OLLAMA", model, "OLLAMA_MODEL is not set in .env (for example a model you pulled with 'ollama pull').")
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json"}).encode()
    request = urllib.request.Request(f"{host}/api/generate", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as resp:
            text = json.loads(resp.read().decode()).get("response", "")
        return _finish("OLLAMA", model, text, t0)
    except urllib.error.HTTPError as exc:
        return _fail("OLLAMA", model, f"Ollama returned HTTP {exc.code}. Is the model '{model}' pulled?", t0=t0)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return _fail("OLLAMA", model, f"Could not reach Ollama at {host}. Start it with 'ollama serve'.", t0=t0)
    except Exception as exc:
        return _fail("OLLAMA", model, f"Unexpected Ollama error: {type(exc).__name__}: {str(exc)[:200]}", t0=t0)


def generate(prompt: str, mode: str, request: MaterialRequest) -> GenerationResult:
    """Single entry point used by the Streamlit app and the test runner."""
    if mode == MODE_MOCK:
        return _mock(request)
    if mode == MODE_GEMINI:
        return _gemini(prompt)
    if mode == MODE_OLLAMA:
        return _ollama(prompt)
    return _fail("", "", f"Unknown mode: {mode}")
