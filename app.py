"""
app.py
------
Streamlit entry point for the AI Resume Screening tool.

Run with:
    streamlit run app.py
"""

import streamlit as st

from config import APP_ICON, APP_LAYOUT, APP_TITLE, MAX_RESUME_FILE_SIZE_MB
from models.resume_match import match_resume_to_job
from utils.pdf_reader import clean_resume_text, extract_text_from_pdf
from utils.report_generator import generate_report

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout=APP_LAYOUT)


def load_css():
    try:
        with open("assets/style.css") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def render_skill_tags(skills, tag_class):
    if not skills:
        st.caption("None detected.")
        return
    html = "".join(f'<span class="skill-tag {tag_class}">{s}</span>' for s in skills)
    st.markdown(html, unsafe_allow_html=True)


def main():
    load_css()

    st.title(f"{APP_ICON} AI Resume Screening")
    st.caption("Upload a resume, paste a job description, and get an instant AI-powered match analysis.")

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📄 Resume")
        uploaded_file = st.file_uploader(
            f"Upload resume (PDF, max {MAX_RESUME_FILE_SIZE_MB}MB)", type=["pdf"]
        )
        candidate_name = st.text_input("Candidate name (for the report)", value="Candidate")

    with col_right:
        st.subheader("💼 Job Description")
        job_title = st.text_input("Job title", value="Target Role")
        job_description = st.text_area("Paste the job description here", height=220)

    st.divider()

    # Fingerprint the current inputs so we can detect when the resume or
    # job description has changed since the last analysis, and avoid
    # silently showing stale results from a previous run.
    current_fingerprint = None
    if uploaded_file is not None:
        current_fingerprint = (uploaded_file.file_id, hash(job_description))

    stale = (
        "last_fingerprint" in st.session_state
        and current_fingerprint is not None
        and current_fingerprint != st.session_state["last_fingerprint"]
    )
    if stale:
        st.info("New resume or job description detected — click **Analyze Match** to refresh the results below.")

    analyze_clicked = st.button("🔍 Analyze Match", type="primary", use_container_width=True)

    if analyze_clicked:
        if uploaded_file is None:
            st.error("Please upload a resume PDF first.")
            return
        if not job_description.strip():
            st.error("Please paste a job description first.")
            return

        with st.spinner("Extracting resume text..."):
            raw_text = extract_text_from_pdf(uploaded_file)
            resume_text = clean_resume_text(raw_text)

        if not resume_text:
            st.error("Couldn't extract text from this PDF. Try a text-based (not scanned) PDF.")
            return

        with st.spinner("Running AI match analysis..."):
            result = match_resume_to_job(resume_text, job_description)

        st.session_state["last_result"] = result
        st.session_state["last_candidate_name"] = candidate_name
        st.session_state["last_job_title"] = job_title
        st.session_state["last_fingerprint"] = current_fingerprint

    result = st.session_state.get("last_result")
    if result and not stale:
        st.subheader("📊 Results")

        m1, m2, m3, m4 = st.columns(4)
        for col, label, value in zip(
            (m1, m2, m3, m4),
            ("Overall Match", "Semantic Similarity", "Skill Overlap", "ATS Score (est.)"),
            (result.match_score, result.semantic_similarity, result.skill_overlap_ratio, result.ats_score),
        ):
            with col:
                st.markdown(
                    f"""<div class="score-card"><h2>{value}%</h2><p>{label}</p></div>""",
                    unsafe_allow_html=True,
                )

        st.write("")
        skill_col1, skill_col2 = st.columns(2)
        with skill_col1:
            st.markdown("**✅ Matching Skills**")
            render_skill_tags(result.matching_skills, "match")
        with skill_col2:
            st.markdown("**⚠️ Missing Skills**")
            render_skill_tags(result.missing_skills, "missing")

        if not result.matching_skills and not result.missing_skills:
            st.warning(
                "No skills from the app's keyword list were found in the job description, "
                "so Skill Overlap shows 0% regardless of the resume. This app matches against "
                "a curated list of ~100 common skill terms (see `SKILL_KEYWORDS` in `config.py`) "
                "— it doesn't detect arbitrary skills outside that list. Add relevant terms to "
                "that list to cover this job description's domain."
            )

        st.write("")
        with st.container():
            st.markdown("**💪 Strengths**")
            for s in result.strengths:
                st.markdown(f"- {s}")

            st.markdown("**🚧 Weaknesses**")
            for w in result.weaknesses:
                st.markdown(f"- {w}")

            st.markdown("**💡 Suggestions**")
            for s in result.suggestions:
                st.markdown(f"- {s}")

        st.write("")
        pdf_bytes = generate_report(
            result,
            candidate_name=st.session_state.get("last_candidate_name", "Candidate"),
            job_title=st.session_state.get("last_job_title", "Target Role"),
        )
        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name="resume_screening_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

        st.caption(
            "Note: the ATS score is a heuristic estimate of resume parseability, "
            "not the output of any specific commercial ATS."
        )


if __name__ == "__main__":
    main()
