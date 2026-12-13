"""Runs TC01-TC05 through the generator and records measured structural results.

Usage:  python run_test_cases.py gemini      (or: ollama, mock)
- Real runs update test_cases/validation_results.csv. Final_Status becomes
  'PENDING HUMAN REVIEW' or 'STRUCTURAL FAIL'; only YOU change it to PASS/FAIL
  after checking the content (see the human review checklist).
- Mock runs never touch validation_results.csv (they are not real AI output).
"""
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from modules import ai_engine, prompt_engine
from modules.pdf_generator import build_pdf
from modules.validator import validate_material

ROOT = Path(__file__).resolve().parent
MODE = {"mock": ai_engine.MODE_MOCK, "gemini": ai_engine.MODE_GEMINI, "ollama": ai_engine.MODE_OLLAMA}


def main(arg):
    mode = MODE[arg]
    rows = list(csv.DictReader(open(ROOT / "test_cases/test_topics.csv")))
    res_path = ROOT / "test_cases/validation_results.csv"
    results = list(csv.DictReader(open(res_path)))
    out_dir = ROOT / "test_cases/outputs"
    
    for row, rec in zip(rows, results):
        if rec.get("Final_Status", "").strip() != "GENERATION ERROR":
            print(row["Test_ID"], "SKIPPED - already processed")
            continue

        req = prompt_engine.MaterialRequest(
            row["Subject"], row["Topic"], row["Level"],
            row["Learning_Objectives"].replace(";", "\n")
        )
        res = ai_engine.generate(
            prompt_engine.build_prompt("advanced", req), mode, req
        )

        print(row["Test_ID"], "OK" if res.ok else f"ERROR: {res.error}")
        if mode != ai_engine.MODE_MOCK:
            rec["Date_Run"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            rec["Provider_Model"] = f"{res.source} {res.model}"
        if not res.ok:
            rec["Errors_Found"] = res.error; rec["Final_Status"] = "NOT TESTED" if mode == ai_engine.MODE_MOCK else "GENERATION ERROR"
        else:
            rep = validate_material(res.data, req.sections, req.num_mcq, req.num_desc)
            stem = f"{row['Test_ID']}_{arg}"
            (out_dir / f"{stem}.json").write_text(json.dumps(res.data, indent=2))
            build_pdf(res.data, {"subject": req.subject, "topic": req.topic, "level": req.level, "style": req.style,
                                 "objectives": req.objectives, "source": res.source, "model": res.model,
                                 "strategy": "Prompt 3 - Advanced Personalised"}, str(out_dir / f"{stem}.pdf"))
            print("   ", rep.summary)
            if mode != ai_engine.MODE_MOCK:
                rec["Actual_Output_File"] = f"test_cases/outputs/{stem}.json"
                rec["Structural_Checks"] = rep.summary
                rec["Errors_Found"] = "; ".join(rep.failures)
                rec["Final_Status"] = "PENDING HUMAN REVIEW" if rep.passed else "STRUCTURAL FAIL"
        if mode != ai_engine.MODE_MOCK and arg == "gemini":
            time.sleep(6)  # stay under free-tier per-minute limits
    if mode != ai_engine.MODE_MOCK:
        with open(res_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(results[0])); w.writeheader(); w.writerows(results)
        print("Updated", res_path)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in MODE:
        sys.exit("Usage: python run_test_cases.py [mock|gemini|ollama]")
    main(sys.argv[1])
