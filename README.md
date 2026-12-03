# AlgoMatch – AI-Powered HR Resume Screening

AlgoMatch is a Streamlit application that extracts text from PDF resumes, identifies skills,
compares candidates with a job description, and ranks resumes using an explainable heuristic.

## Features
- Multiple PDF resume upload
- Built-in job role descriptions and custom job descriptions
- PDF text extraction with pdfplumber
- Skill phrase matching with spaCy
- TF-IDF and cosine similarity
- Weighted candidate score and ranking
- Candidate details and CSV export

## Setup (Windows)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create a virtual environment:

   ```bash
   py -m venv venv
   ```

4. Activate it:

   ```bash
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Run the app:

   ```bash
   streamlit run app.py
   ```

The app opens in your browser, usually at `http://localhost:8501`.

## How the score works

- Skill match = (number of job-description skills detected in the resume / number of skills detected in the job description) × 100
- Text similarity = TF-IDF cosine similarity between the job description and resume text × 100
- Overall score = 70% skill match + 30% text similarity

This is a simple screening heuristic, not a validated hiring assessment. It can miss synonyms,
context, skills represented indirectly, and information in scanned PDFs. Review original resumes
and assess candidates consistently; never use the score as the sole hiring decision.

## Notes
- Scanned/image-only PDFs may need OCR; this version extracts selectable PDF text.
- Candidate name is estimated from the first non-empty line and may need manual verification.
- Update `skills.py` to expand the skills dictionary.
- Do not upload confidential candidate data unless you have permission and an appropriate data-handling basis.
