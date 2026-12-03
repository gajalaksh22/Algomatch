import re
import io
import pdfplumber
import spacy
from spacy.matcher import PhraseMatcher
from skills import SKILLS

# A lightweight English tokenizer is sufficient for phrase matching.
# No separately downloaded spaCy language model is required.
_NLP = spacy.blank("en")
_MATCHER = PhraseMatcher(_NLP.vocab, attr="LOWER")
_PATTERNS = [_NLP.make_doc(skill) for skill in SKILLS]
_MATCHER.add("SKILLS", _PATTERNS)

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,5}\)?[\s.-]?)?\d{5,10}(?!\w)")


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract selectable text from all pages of a PDF."""
    pages = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()


def extract_skills(text: str) -> list[str]:
    doc = _NLP(text)
    matches = _MATCHER(doc)
    found = {doc[start:end].text.lower() for _, start, end in matches}
    # Return canonical names from the dictionary, not casing from the PDF.
    normalized = []
    lower_text = text.lower()
    for skill in SKILLS:
        if skill.lower() in found or re.search(r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)", lower_text):
            normalized.append(skill)
    return sorted(set(normalized), key=str.lower)


def extract_resume_data(pdf_bytes: bytes, filename: str) -> dict:
    text = extract_pdf_text(pdf_bytes)
    email_match = EMAIL_RE.search(text)
    phone_match = PHONE_RE.search(text)

    # Prefer the first non-empty line as a practical name guess.
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    name = lines[0][:80] if lines else filename.rsplit(".", 1)[0]
    # Avoid displaying common headings as the candidate's name.
    if name.lower() in {"resume", "curriculum vitae", "cv"}:
        name = filename.rsplit(".", 1)[0].replace("_", " ")

    return {
        "filename": filename,
        "name": name,
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0).strip() if phone_match else "",
        "skills": extract_skills(text),
        "text": text,
    }
