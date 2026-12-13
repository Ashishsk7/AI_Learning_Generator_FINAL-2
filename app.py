"""AI-Based Personalised Learning Material Generator - Streamlit app (Case Study 19)."""
import io
import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from modules import ai_engine, prompt_engine, storage_manager
from modules.pdf_generator import build_pdf
from modules.validator import HUMAN_REVIEW_CHECKLIST, validate_material

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Learning Material Generator", page_icon="📘", layout="wide")

# ---------------------------------------------------------------- sidebar
st.sidebar.title("📘 Material Generator")
page = st.sidebar.radio("Section", ["Generate Material", "Generated Material", "My Materials", "Prompt Lab and Testing"])
mode = st.sidebar.selectbox("AI mode", ai_engine.MODES)
if mode == ai_engine.MODE_MOCK:
    st.sidebar.warning("Mock mode: output is placeholder text, not AI generated.")
st.sidebar.divider()
st.sidebar.subheader("Google Drive folder")
drive_input = st.sidebar.text_input("Synchronised folder path", value=storage_manager.get_drive_folder(),
                                    help="Example: ~/Library/CloudStorage/GoogleDrive-<email>/My Drive/AI_Materials")
if st.sidebar.button("Save folder"):
    ok, msg = storage_manager.set_drive_folder(drive_input)
    (st.sidebar.success if ok else st.sidebar.error)(msg)


def read_request() -> prompt_engine.MaterialRequest:
    return st.session_state.get("request") or prompt_engine.MaterialRequest("Computer Science", "Python Loops", "Beginner")


def pdf_bytes(data, meta) -> bytes:
    buf = io.BytesIO()
    build_pdf(data, meta, buf)
    return buf.getvalue()


# ---------------------------------------------------------------- A. generate
if page == "Generate Material":
    st.header("Generate Material")
    with st.form("gen_form"):
        c1, c2 = st.columns(2)
        subject = c1.text_input("Subject name", "Computer Science")
        topic = c2.text_input("Topic name", "Python Loops")
        level = c1.selectbox("Student level", prompt_engine.LEVELS)
        style = c2.text_input("Preferred explanation style", "Clear, with simple analogies")
        objectives = st.text_area("Learning objectives (one per line)", "Understand how for and while loops work\nWrite simple loops")
        sections = st.multiselect("Output sections", list(prompt_engine.SECTIONS), default=list(prompt_engine.SECTIONS),
                                  format_func=lambda k: prompt_engine.SECTIONS[k][0])
        n1, n2, n3 = st.columns(3)
        num_mcq = n1.number_input("Number of MCQs", 1, 15, 5)
        num_desc = n2.number_input("Number of descriptive questions", 1, 10, 3)
        strategy = n3.selectbox("Prompt strategy", list(prompt_engine.STRATEGIES), index=2,
                                format_func=lambda k: prompt_engine.STRATEGIES[k][0])
        submitted = st.form_submit_button("Generate")
    if submitted:
        if not subject.strip() or not topic.strip() or not sections:
            st.error("Subject, topic and at least one output section are required.")
        else:
            req = prompt_engine.MaterialRequest(subject, topic, level, objectives, style, sections, int(num_mcq), int(num_desc))
            st.session_state["request"] = req
            prompt = prompt_engine.build_prompt(strategy, req)
            with st.spinner("Generating..."):
                result = ai_engine.generate(prompt, mode, req)
            if not result.ok:
                st.error(f"Generation failed ({result.source or mode}): {result.error}")
                if result.raw_text:
                    with st.expander("Raw model response"):
                        st.code(result.raw_text[:5000])
            else:
                report = validate_material(result.data, sections, req.num_mcq, req.num_desc)
                meta = {"subject": subject, "topic": topic, "level": level, "style": style, "objectives": objectives,
                        "source": result.source, "model": result.model,
                        "strategy": prompt_engine.STRATEGIES[strategy][0],
                        "generated_at": datetime.now().strftime("%d %b %Y %H:%M")}
                st.session_state["current"] = {"data": result.data, "meta": meta, "report": report, "seconds": result.seconds}
                st.success("Done. Open 'Generated Material' in the sidebar to review, download or save.")

# ---------------------------------------------------------------- B. generated
elif page == "Generated Material":
    st.header("Generated Material")
    cur = st.session_state.get("current")
    if not cur:
        st.info("Nothing generated yet. Use 'Generate Material' first.")
    else:
        data, meta, report = cur["data"], cur["meta"], cur["report"]
        if meta["source"] == "MOCK":
            st.error("MOCK SAMPLE: placeholder content for testing. Not AI generated.")
        else:
            st.caption(f"Source: {meta['source']} / {meta['model']} / {meta['strategy']} / {cur['seconds']:.1f}s")
        st.subheader(f"{meta['topic']} ({meta['subject']}, {meta['level']})")
        (st.success if report.passed else st.warning)(f"Structural validation: {report.summary}. This does not verify factual accuracy.")
        with st.expander("Validation details"):
            st.dataframe(report.checks)
        with st.expander("Human review checklist (required before use)"):
            for item in HUMAN_REVIEW_CHECKLIST:
                st.checkbox(item, key=f"chk_{item}")
        tabs = st.tabs(["Notes", "Examples", "MCQs", "Descriptive", "Answer key", "Revision"])
        with tabs[0]:
            if data.get("introduction"):
                st.markdown("**Introduction**\n\n" + data["introduction"])
            for n in data.get("study_notes", []):
                st.markdown(f"**{n.get('heading', '')}**\n\n{n.get('content', '')}")
            for d in data.get("definitions", []):
                st.markdown(f"- **{d.get('term', '')}**: {d.get('definition', '')}")
            for c in data.get("concept_explanations", []):
                st.markdown(f"**{c.get('concept', '')}**\n\n{c.get('explanation', '')}")
        with tabs[1]:
            for e in data.get("examples", []):
                st.markdown(f"**{e.get('title', '')}**\n\n{e.get('description', '')}")
            for b in data.get("step_by_step", []):
                st.markdown(f"**{b.get('title', '')}**")
                for i, step in enumerate(b.get("steps", []), 1):
                    st.markdown(f"{i}. {step}")
        with tabs[2]:
            for i, q in enumerate(data.get("mcqs", []), 1):
                st.markdown(f"**Q{i}. {q.get('question', '')}**")
                for j, o in enumerate(q.get("options", [])):
                    st.markdown(f"{'ABCD'[j] if j < 4 else '?'}. {o}")
        with tabs[3]:
            for i, d in enumerate(data.get("descriptive_questions", []), 1):
                st.markdown(f"**Q{i}. {d.get('question', '')}**")
        with tabs[4]:
            for i, q in enumerate(data.get("mcqs", []), 1):
                st.markdown(f"**Q{i}: {q.get('correct_option', '?')}** - {q.get('explanation', '')}")
            for i, d in enumerate(data.get("descriptive_questions", []), 1):
                st.markdown(f"**A{i}.** {d.get('answer', '')}")
        with tabs[5]:
            for p in data.get("revision_points", []):
                st.markdown(f"- {p}")
        c1, c2 = st.columns(2)
        c1.download_button("Download PDF", pdf_bytes(data, meta), file_name=storage_manager.make_filename(
            meta["subject"], meta["topic"], meta["level"]) + ".pdf", mime="application/pdf")
        if c2.button("Save material (local + Drive folder)"):
            res = storage_manager.save_material(data, meta)
            st.success(f"Saved locally: {res['local_path']}")
            (st.success if res["drive_status"] == "COPIED TO SYNC FOLDER" else st.info)(f"Drive: {res['drive_status']}. {res['message']}")

# ---------------------------------------------------------------- C. my materials
elif page == "My Materials":
    st.header("My Materials")
    items = storage_manager.list_materials()
    if not items:
        st.info("No saved materials yet.")
    for i, it in enumerate(items):
        c = st.columns([3, 2, 2, 1, 2, 1])
        c[0].write(it["file_name"]); c[1].write(it["subject"]); c[2].write(it["topic"])
        c[3].write(it["level"]); c[4].write(f"{it['generated_at']} ({it.get('source', '?')})")
        c[5].download_button("PDF", Path(it["pdf_path"]).read_bytes(), file_name=it["file_name"], mime="application/pdf", key=f"dl{i}")

# ---------------------------------------------------------------- D. prompt lab
else:
    st.header("Prompt Lab and Testing")
    t1, t2, t3, t4 = st.tabs(["Prompt templates", "Techniques", "Comparison document", "Run 3-prompt comparison"])
    req = read_request()
    with t1:
        st.caption("Rendered with the most recent inputs from 'Generate Material' (or a default example).")
        for key, (label, fname) in prompt_engine.STRATEGIES.items():
            with st.expander(f"{label}  (file: prompts/{fname})"):
                st.code(prompt_engine.build_prompt(key, req), language="text")
    with t2:
        for name, desc, example, where in prompt_engine.TECHNIQUE_DEMOS:
            st.markdown(f"**{name}**: {desc}")
            st.code(example, language="text")
            st.caption(where)
    with t3:
        st.markdown((ROOT / "prompts" / "comparison.md").read_text(encoding="utf-8"))
    with t4:
        st.write("Runs all three prompts with the same inputs and shows measured structural checks only. Each run is a separate API call (free-tier limits apply).")
        if mode == ai_engine.MODE_MOCK:
            st.warning("Mock mode returns the same placeholder content for every prompt, so this comparison is meaningless. Choose Gemini or Ollama.")
        elif st.button("Run comparison"):
            rows, outputs = [], {}
            for key, (label, _) in prompt_engine.STRATEGIES.items():
                with st.spinner(f"Running {label}..."):
                    res = ai_engine.generate(prompt_engine.build_prompt(key, req), mode, req)
                if res.ok:
                    rep = validate_material(res.data, req.sections, req.num_mcq, req.num_desc)
                    words = len(json.dumps(res.data).split())
                    rows.append({"Prompt": label, "Status": "OK", "Checks": rep.summary, "Approx words": words,
                                 "Seconds": round(res.seconds, 1), "Failures": "; ".join(rep.failures)})
                    outputs[key] = res.data
                else:
                    rows.append({"Prompt": label, "Status": "ERROR", "Checks": "-", "Approx words": 0,
                                 "Seconds": round(res.seconds, 1), "Failures": res.error})
            st.dataframe(rows)
            out = ROOT / "reports" / "comparison_runs" / f"{datetime.now():%Y%m%d-%H%M%S}.json"
            out.write_text(json.dumps({"request": req.__dict__, "mode": mode, "rows": rows, "outputs": outputs}, indent=2))
            st.caption(f"Saved to {out.relative_to(ROOT)}. Structural checks do not measure quality or accuracy; read the outputs yourself.")
            cols = st.columns(3)
            for col, (key, data) in zip(cols, outputs.items()):
                col.markdown(f"**{prompt_engine.STRATEGIES[key][0]}**")
                col.json(data, expanded=False)
