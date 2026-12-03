import io
import pandas as pd
import streamlit as st
from resume_parser import extract_resume_data
from matcher import rank_candidates
from roles import ROLE_DESCRIPTIONS

st.set_page_config(page_title="AlgoMatch | AI Resume Screening", page_icon="🧩", layout="wide")

st.title("🧩 AlgoMatch")
st.caption("AI-assisted resume screening and candidate matching")
st.info(
    "AlgoMatch provides an explainable screening aid based on extracted text, listed skills, "
    "and job-description similarity. Scores are not proof of candidate ability and should not "
    "be used as the sole basis for hiring decisions."
)

with st.sidebar:
    st.header("Job requirements")
    role = st.selectbox("Select a job role", list(ROLE_DESCRIPTIONS.keys()))
    use_custom_jd = st.toggle("Use a custom job description", value=False)
    if use_custom_jd:
        job_description = st.text_area(
            "Paste the job description",
            height=260,
            placeholder="Paste responsibilities, required skills, qualifications..."
        )
    else:
        job_description = ROLE_DESCRIPTIONS[role]
        st.text_area("Selected role description", value=job_description, height=260, disabled=True)

    st.divider()
    st.caption("Tip: Use clear job requirements and upload text-based PDFs for best results.")

st.subheader("1. Upload resumes")
uploaded_files = st.file_uploader(
    "Upload one or more PDF resumes",
    type=["pdf"],
    accept_multiple_files=True,
    help="Scanned/image-only PDFs may not contain extractable text."
)

if st.button("Screen resumes", type="primary", disabled=not uploaded_files or not job_description.strip()):
    candidates = []
    errors = []
    progress = st.progress(0, text="Reading resumes...")

    for index, uploaded in enumerate(uploaded_files):
        try:
            raw = uploaded.getvalue()
            candidate = extract_resume_data(raw, uploaded.name)
            if not candidate["text"].strip():
                errors.append(f"{uploaded.name}: No readable text found. It may be a scanned PDF.")
            else:
                candidates.append(candidate)
        except Exception as exc:
            errors.append(f"{uploaded.name}: {exc}")
        progress.progress((index + 1) / len(uploaded_files), text=f"Processed {index + 1}/{len(uploaded_files)}")

    progress.empty()
    if errors:
        with st.expander(f"Files that could not be processed ({len(errors)})", expanded=True):
            for error in errors:
                st.warning(error)

    if candidates:
        results = rank_candidates(candidates, job_description)
        st.session_state["results"] = results
        st.session_state["screened_role"] = role
        st.session_state["screened_jd"] = job_description
        st.success(f"Screening complete. Processed {len(results)} resume(s).")

if "results" in st.session_state:
    results = st.session_state["results"]
    st.divider()
    st.subheader("2. Candidate ranking")

    c1, c2, c3 = st.columns(3)
    c1.metric("Resumes screened", len(results))
    c2.metric("Top match", f'{results[0]["overall_score"]:.1f}%')
    c3.metric("Average match", f'{sum(x["overall_score"] for x in results) / len(results):.1f}%')

    table_rows = []
    for item in results:
        table_rows.append({
            "Rank": item["rank"],
            "Candidate": item["name"],
            "Email": item["email"] or "Not found",
            "Phone": item["phone"] or "Not found",
            "Overall match": f'{item["overall_score"]:.1f}%',
            "Skill match": f'{item["skill_score"]:.1f}%',
            "Text similarity": f'{item["similarity_score"]:.1f}%',
            "Matched skills": ", ".join(item["matched_skills"]) or "None detected",
            "Missing skills": ", ".join(item["missing_skills"]) or "None"
        })

    df = pd.DataFrame(table_rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = pd.DataFrame(results).drop(columns=["text"], errors="ignore").to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download screening results (CSV)",
        data=csv,
        file_name="algomatch_results.csv",
        mime="text/csv"
    )

    st.subheader("3. Candidate details")
    for item in results:
        with st.expander(f'#{item["rank"]} — {item["name"]} — {item["overall_score"]:.1f}%'):
            left, right = st.columns(2)
            left.metric("Overall match", f'{item["overall_score"]:.1f}%')
            right.metric("Skill match", f'{item["skill_score"]:.1f}%')
            st.write("**Email:**", item["email"] or "Not found")
            st.write("**Phone:**", item["phone"] or "Not found")
            st.write("**Matched skills:**", ", ".join(item["matched_skills"]) or "None detected")
            st.write("**Missing listed skills:**", ", ".join(item["missing_skills"]) or "None")
            st.write("**Text similarity:**", f'{item["similarity_score"]:.1f}%')
            st.caption("A missing skill means the parser did not find it in the resume text; it does not prove the candidate lacks that skill.")

st.divider()
st.caption("AlgoMatch • Built with Python, Streamlit, pdfplumber, spaCy and scikit-learn")
