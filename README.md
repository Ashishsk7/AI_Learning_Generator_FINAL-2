# AI-Based Personalised Learning Material Generator

A Streamlit application developed for **Case Study 19 – AI and Prompt Engineering** at **ITM Skills University, School of FutureTech**.

The application generates structured, level-adapted learning material from a topic and learner level. It can produce study notes, examples, multiple-choice questions (MCQs), descriptive questions and revision points, validate the generated response structure, and export the material as a PDF.

> **Important:** Structural validation checks whether required sections and fields are present. It does not prove that AI-generated explanations, calculations or answers are factually correct. Review generated material before using it for learning or teaching.

---

## Features

- **Level-based generation:** Create material for beginner, intermediate and advanced learners.
- **Selectable learning sections:** Generate the requested components of the learning material.
- **Multiple AI modes:** The code includes Mock mode, Gemini API mode and an optional Ollama local mode.
- **Prompt Lab:** Compare three progressively improved prompts using the same request.
- **Structural validation:** Check generated content against the application's required structure.
- **PDF export:** Download generated learning material as a PDF.
- **Local storage:** Save generated PDFs and JSON data locally.
- **Optional Drive-folder copy:** Copy a PDF into a locally synced Google Drive for desktop folder. This is not a direct Google Drive link upload or Drive API integration.

## Technology stack

- Python
- Streamlit
- Google Gemini API (`google-genai`)
- Ollama (optional local model integration)
- ReportLab (PDF generation)
- Matplotlib
- python-dotenv

---

## Project structure

```text
AI_Learning_Generator/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── final_report.pdf
├── list_models.py
├── run_test_cases.py
├── assets/
│   └── itm_logo.png
├── modules/
│   ├── ai_engine.py
│   ├── pdf_generator.py
│   ├── prompt_engine.py
│   ├── storage_manager.py
│   └── validator.py
├── prompts/
│   ├── comparison.md
│   ├── prompt_1_basic.txt
│   ├── prompt_2_structured.txt
│   └── prompt_3_advanced.txt
├── reports/
│   ├── workflow.png
│   └── comparison_runs/
└── test_cases/
    ├── test_topics.csv
    ├── validation_results.csv
    └── outputs/
```

Generated files are stored in `generated_materials/` when the application runs; this folder is created as needed and is excluded from version control.

---

## Requirements

- Python **3.9 or newer**
- pip
- A Gemini API key for real Gemini generation
- Internet access when using the Gemini API

Mock mode can be used to explore the interface without a Gemini API key. Mock output is placeholder content, not real AI-generated study material.

## Setup (macOS)

1. Download or clone this repository.
2. Open the project folder in VS Code.
3. Open the integrated terminal and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

4. Create your local environment file:

```bash
cp .env.example .env
```

5. Open `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Use a model that is currently available to your Google AI Studio account. Model names, free-tier availability and quotas can change.

6. Start the application:

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`, which you can open in your browser.

### API key security

- Keep your real key in `.env` on your own computer.
- **Never commit `.env` or paste your API key into source code.**
- `.env` and `.venv/` are excluded by `.gitignore`.
- `.env.example` is a template and contains no real secret.

---

## Optional: Ollama local mode

The project includes an optional Ollama integration. To try it:

1. Install Ollama.
2. Download a model using `ollama pull <model-name>`.
3. Set the model name in `.env`, for example:

```env
OLLAMA_MODEL=your_local_model_name
OLLAMA_HOST=http://localhost:11434
```

4. Start Ollama and select the Ollama option in the application.

**Note:** The Ollama workflow is included in the code but was not verified in the recorded project tests.

---

## Prompt engineering comparison

The Prompt Lab compares three prompt versions with the same topic, learner level and generation requirements:

| Version | Approach | Main characteristics |
|---|---|---|
| Prompt 1 – Basic | Baseline | Short role and task instructions with a requested output structure |
| Prompt 2 – Structured | Improved | Explicit role, context, task, constraints, learner level, objectives and output format |
| Prompt 3 – Advanced Personalised | Further improved | More detailed personalisation, difficulty adaptation, quality constraints, self-review instructions and a worked MCQ format example |

### Latest recorded comparison

The saved comparison run used **Python Loops**, **Beginner** level and the Gemini API.

| Metric | Basic | Structured | Advanced Personalised |
|---|---:|---:|---:|
| Run status | OK | OK | OK |
| Structural checks | 26/26 | 26/26 | 26/26 |
| Approx. output words | 1,539 | 1,419 | 1,766 |
| Generation time | 119.7 s | 111.8 s | 74.5 s |

These figures describe one recorded run, not a general benchmark. The run measures structural completion and generation time; it does not establish factual accuracy or prove that one prompt is universally better.

For the detailed methodology and limitations, see [`prompts/comparison.md`](prompts/comparison.md).

---

## Test cases and validation

Five sample test cases and their generated outputs are included:

| Test ID | Topic | Level |
|---|---|---|
| TC01 | Python Loops | Beginner |
| TC02 | Matrices | Intermediate |
| TC03 | Data Structures | Advanced |
| TC04 | Newton's Laws of Motion | Beginner |
| TC05 | Database Normalisation | Intermediate |

In the included validation record, all five cases passed **26/26 structural checks**. Their final status is **PENDING HUMAN REVIEW**. No claim of completed factual or subject-matter verification is made.

The test inputs are in `test_cases/test_topics.csv`; recorded results are in `test_cases/validation_results.csv`; generated examples are in `test_cases/outputs/`.

To run the test cases again:

```bash
python run_test_cases.py gemini
```

This uses the configured Gemini API and may consume API quota. Review the outputs before using them as educational material.

---

## Saving and Google Drive folder behaviour

Generated PDFs and JSON sidecar files are saved locally in `generated_materials/`.

The optional Drive setting supports copying a PDF to a folder on the computer that is synchronised by Google Drive for desktop. It does **not** upload a file from a pasted Google Drive URL, and it does not use the Google Drive API. A successful local copy does not confirm that cloud synchronisation has completed.

---

## Limitations

- AI-generated content may contain factual, mathematical or answer-key errors.
- Structural validation checks format and required fields, not correctness.
- Human review is required before relying on generated educational content.
- Some mathematical or non-Latin symbols may not render perfectly in PDF output.
- Gemini model availability, quotas and pricing can change.
- Ollama integration and cloud synchronisation through Google Drive for desktop were not verified in the recorded tests.

## Future scope

- Add stronger subject-specific factual and answer validation.
- Improve mathematical and multilingual PDF font support.
- Add direct Google Drive API integration with secure user authentication.
- Expand testing across more topics, subjects and AI models.
- Add a documented human-review workflow for generated material.

## Project report

The submitted project report is available in [`final_report.pdf`](final_report.pdf). It describes the problem, design, workflow, prompt comparison, recorded tests, limitations and future scope.

---

## Author

**Ashish Gupta**  
Roll no.- 150096725084
B.Tech Computer Science and Engineering  
ITM Skills University — School of FutureTech  
Cohort: Jeff Bezos  
Subject: AI and Prompt Engineering  
Case Study 19

---

## Disclaimer

This project is an academic prototype. Generated material is intended to support study and revision, not to replace textbooks, instructor guidance or independent verification.
