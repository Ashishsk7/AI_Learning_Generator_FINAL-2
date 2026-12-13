# AI-Based Personalised Learning Material Generator (Case Study 19)

A Streamlit application that turns a syllabus topic into level-adapted study material (notes, examples, MCQs, descriptive questions and revision points), checks the generated structure, and exports a PDF. Subject: AI and Prompt Engineering, ITM Skills University, B.Tech CSE 2025–29.

## Requirements

- Python 3.9 or newer
- A Gemini API key for real AI generation (Mock mode can be used without a key)

## Setup on macOS

```bash
unzip AI_Learning_Generator_GitHub_Ready.zip
cd AI_Learning_Generator_FINAL
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Add your own `GEMINI_API_KEY` to `.env`. Never commit `.env` or share your API key.

## Run the app

```bash
streamlit run app.py
```

Choose **Mock (no API)** in the sidebar to test the interface without an API key. Mock content is placeholder content and is labelled as such. For real generation, choose **Gemini API** and configure `GEMINI_API_KEY` and `GEMINI_MODEL` in `.env`.

The app does not silently switch to mock output when a real provider fails; it displays an error instead. Model names, availability and API limits can change, so check the current Google AI Studio / Gemini API documentation before choosing a model.

## Optional: Ollama

Install Ollama, pull a model with `ollama pull <model>`, set `OLLAMA_MODEL=<model>` in `.env`, start Ollama, and choose **Ollama (local)**. This option is included in the code but was not verified for this submission.

## Saving PDFs and Google Drive folders

Generated PDFs and JSON sidecars are saved locally in `generated_materials/` (created automatically). The app can also copy a PDF into a folder on the computer that is managed by Google Drive for desktop. This is a folder-copy workflow, **not** a direct Google Drive link or Drive API upload. The app can confirm the local copy, but it cannot confirm that Google Drive has finished syncing the file.

## Prompt comparison

The Prompt Lab compares three prompt versions using the same request inputs. The latest recorded run is stored in `reports/comparison_runs/20261213-214824.json`; the results and limitations are summarised in `prompts/comparison.md`.

## Test cases

Five Gemini test-case outputs are included in `test_cases/outputs/`, with inputs in `test_cases/test_topics.csv` and structural results in `test_cases/validation_results.csv`. In the included results, all five cases passed 26/26 structural checks. Their final status remains **PENDING HUMAN REVIEW**. Structural checks do not verify factual accuracy, mathematical correctness or MCQ answer correctness.

To run the cases again:

```bash
python run_test_cases.py gemini
```

Review the generated PDFs and update the human-review fields in the CSV before treating the material as ready for educational use.

## Final report

`final_report.pdf` is the submitted project report. It is included in the repository. The report-generation script is intentionally not included because it contained older placeholders and could overwrite this final report with outdated content.

## Main files

- `app.py` — Streamlit interface
- `modules/ai_engine.py` — Mock, Gemini and Ollama provider handling
- `modules/prompt_engine.py` — prompt templates and request construction
- `modules/validator.py` — structural validation
- `modules/pdf_generator.py` — PDF export
- `modules/storage_manager.py` — local saving and Google Drive desktop-folder copy
- `prompts/` — three prompt templates and comparison notes
- `test_cases/` — test inputs, results and generated outputs
- `reports/` — workflow diagram and saved prompt-comparison run
- `VIVA_PREPARATION.md` — project viva questions and explanations

## Important limitations

Validation checks structure, not truth. AI-generated educational content can contain errors and requires human review. PDF font coverage is limited for some mathematical and non-Latin symbols. Gemini model availability and API quotas may change. Ollama and Google Drive desktop syncing were not verified as part of the recorded submission tests.
