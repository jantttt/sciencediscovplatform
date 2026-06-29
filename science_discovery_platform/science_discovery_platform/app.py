from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from src.artifact_manager import ArtifactManager
from src.ingestion import register_source
from src.pipeline_layers import run_full_pipeline
from src.reporting import build_final_report
from src.utils import setup_logging

setup_logging()

st.set_page_config(page_title="Scientific Discovery Platform", layout="wide")
st.title("AI-Assisted Scientific Analysis and Hypothesis Generation")
st.caption("First working version: deterministic extraction + configurable LLM placeholder + ten-layer artifacts.")

manager = ArtifactManager()

with st.sidebar:
    st.header("Run Settings")
    provider = st.text_input("LLM provider label", value="placeholder")
    st.info("Replace src/llm_client.py::call_llm to connect OpenAI, Anthropic, Gemini, local models, or another provider.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Module 1: Scientific Literature Input")
    lit_files = st.file_uploader("PDF, TXT, MD, BibTeX", type=["pdf", "txt", "md", "bib"], accept_multiple_files=True)
    lit_text = st.text_area("Copied abstracts, paper notes, or citations", height=120)

    st.subheader("Module 2: Experimental Dataset Input")
    data_files = st.file_uploader("CSV, Excel, JSON", type=["csv", "xlsx", "xls", "json"], accept_multiple_files=True)

    st.subheader("Module 3: Simulation Output Input")
    sim_files = st.file_uploader("Logs, parameter sweeps, JSON, CSV, TXT", type=["log", "out", "dat", "txt", "md", "json", "csv"], accept_multiple_files=True)

with col2:
    st.subheader("Module 4: Visual Data Input")
    visual_files = st.file_uploader("Images, plots, microscopy, diagrams", type=["png", "jpg", "jpeg", "tif", "tiff", "bmp", "webp"], accept_multiple_files=True)

    st.subheader("Module 5: Desired Output Prompt Methods")
    desired_methods = st.text_area("Preferred reasoning/output methods", value="prioritize falsifiable hypotheses\nemphasize mechanistic explanations\ninclude source provenance\ndistinguish evidence from inference", height=160)

    st.subheader("Module 6: Undesired Output Prompt Methods")
    undesired_methods = st.text_area("Methods or behaviors to avoid", value="avoid hallucinated citations\navoid unsupported causal claims\navoid unfalsifiable explanations\navoid hiding uncertainty", height=160)

user_notes = st.text_area("Global user notes / scientific context", height=80)


def save_uploaded(uploaded_file, subdir: str) -> Path:
    target = Path("data") / subdir / uploaded_file.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(uploaded_file.getbuffer())
    return target

if st.button("Run full ten-layer pipeline", type="primary"):
    sources = []
    for f in lit_files or []:
        p = save_uploaded(f, "literature")
        sources.append(register_source(p, "literature", user_notes))
    if lit_text.strip():
        p = Path(tempfile.gettempdir()) / "copied_literature_notes.txt"
        p.write_text(lit_text, encoding="utf-8")
        sources.append(register_source(p, "literature", user_notes, copy_into_data=True))
    for f in data_files or []:
        sources.append(register_source(save_uploaded(f, "datasets"), "dataset", user_notes))
    for f in sim_files or []:
        sources.append(register_source(save_uploaded(f, "simulations"), "simulation", user_notes))
    for f in visual_files or []:
        sources.append(register_source(save_uploaded(f, "visuals"), "visual", user_notes))

    if not sources:
        st.error("Add at least one source or pasted literature note.")
    else:
        with st.spinner("Running ten-layer pipeline..."):
            artifacts = run_full_pipeline(sources, desired_methods, undesired_methods, manager)
            report_path = build_final_report(artifacts, manager)
        st.success("Pipeline complete.")
        st.subheader("Artifacts")
        st.dataframe(manager.index(), use_container_width=True)
        st.subheader("Final report")
        st.code(str(report_path))
        st.markdown(Path(report_path).read_text(encoding="utf-8")[:6000])
