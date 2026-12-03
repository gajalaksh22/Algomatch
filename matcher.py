import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from resume_parser import extract_skills


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def rank_candidates(candidates: list[dict], job_description: str) -> list[dict]:
    """Rank resumes using a transparent weighted heuristic."""
    jd_skills = set(extract_skills(job_description))

    documents = [clean_text(job_description)] + [clean_text(c["text"]) for c in candidates]
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=12000).fit_transform(documents)
        similarities = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    except ValueError:
        similarities = [0.0] * len(candidates)

    ranked = []
    for index, candidate in enumerate(candidates):
        candidate_skills = set(candidate["skills"])
        if jd_skills:
            matched = sorted(candidate_skills & jd_skills, key=str.lower)
            missing = sorted(jd_skills - candidate_skills, key=str.lower)
            skill_score = (len(matched) / len(jd_skills)) * 100
        else:
            matched, missing, skill_score = [], [], 0.0

        similarity_score = float(similarities[index]) * 100
        # Skill evidence receives 70%; overall text similarity receives 30%.
        overall_score = (0.70 * skill_score) + (0.30 * similarity_score)

        ranked.append({
            **candidate,
            "matched_skills": matched,
            "missing_skills": missing,
            "skill_score": round(skill_score, 2),
            "similarity_score": round(similarity_score, 2),
            "overall_score": round(overall_score, 2),
        })

    ranked.sort(key=lambda item: item["overall_score"], reverse=True)
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    return ranked
