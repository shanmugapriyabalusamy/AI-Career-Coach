"""Match a profile (resume text + skills) to careers using TF-IDF + skill coverage."""
from __future__ import annotations
from typing import Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core.skill_extractor import extract_skills, load_careers


def match_careers(text: str, extra_skills: List[str] | None = None, top_n: int = 5) -> List[Dict]:
    careers = load_careers()
    user_skills = {s.lower() for s in extract_skills(text)}
    if extra_skills:
        user_skills.update(s.strip().lower() for s in extra_skills if s.strip())

    profile_doc = (text or "") + " " + " ".join(user_skills)
    career_docs = [f"{c['title']} {c['description']} {' '.join(c['skills'])}" for c in careers]

    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vec.fit_transform(career_docs + [profile_doc])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()

    results: List[Dict] = []
    for career, sim in zip(careers, sims):
        required = [s.lower() for s in career["skills"]]
        have = [s for s in required if s in user_skills]
        missing = [s for s in required if s not in user_skills]
        coverage = len(have) / len(required)
        score = 0.65 * coverage + 0.35 * min(1.0, float(sim) * 3)
        results.append({
            "title": career["title"], "score": round(score * 100, 1),
            "coverage": round(coverage * 100, 1), "have": have, "missing": missing,
            "description": career["description"], "salary_lpa": career["salary_lpa"],
            "roadmap": career["roadmap"], "certifications": career["certifications"],
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]


def get_career(title: str) -> Dict | None:
    for c in load_careers():
        if c["title"] == title:
            return c
    return None


def skill_gap(user_skills: List[str], title: str) -> Dict:
    career = get_career(title)
    if not career:
        raise KeyError(title)
    have_set = {s.lower() for s in user_skills}
    required = [s.lower() for s in career["skills"]]
    have = [s for s in required if s in have_set]
    missing = [s for s in required if s not in have_set]
    return {"career": career, "have": have, "missing": missing,
            "readiness": round(100 * len(have) / len(required), 1)}
