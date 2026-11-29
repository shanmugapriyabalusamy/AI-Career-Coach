"""Rule-based ATS-style resume scoring with actionable tips."""
from __future__ import annotations
import re
from typing import Dict, List

ACTION_VERBS = {
    "developed", "built", "designed", "implemented", "led", "created", "improved", "optimized",
    "analyzed", "automated", "deployed", "managed", "launched", "reduced", "increased", "engineered",
    "collaborated", "delivered", "trained", "architected", "integrated", "organized", "achieved",
}
SECTIONS = {
    "education": r"\beducation\b|\bacademic",
    "experience": r"\bexperience\b|\binternship|\bemployment",
    "projects": r"\bprojects?\b",
    "skills": r"\bskills?\b|\btechnologies\b",
    "summary": r"\bsummary\b|\bobjective\b|\bprofile\b",
    "certifications": r"\bcertif|\bachievements?\b|\bawards?\b",
}


def score_resume(text: str) -> Dict:
    t = text or ""
    low = t.lower()
    words = re.findall(r"\w+", t)
    tips: List[str] = []
    breakdown: Dict[str, float] = {}

    # 1. Contact info (15)
    contact = 0
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", t): contact += 6
    else: tips.append("Add a professional email address.")
    if re.search(r"(\+?\d[\d\s-]{8,}\d)", t): contact += 4
    else: tips.append("Add a phone number.")
    if "linkedin.com" in low: contact += 3
    else: tips.append("Add your LinkedIn profile URL.")
    if "github.com" in low or "portfolio" in low: contact += 2
    else: tips.append("Link your GitHub or portfolio.")
    breakdown["Contact info"] = contact

    # 2. Sections (25)
    present = [name for name, pat in SECTIONS.items() if re.search(pat, low)]
    sec_score = 0
    weights = {"education": 6, "experience": 6, "projects": 5, "skills": 5, "summary": 2, "certifications": 1}
    for name in present:
        sec_score += weights[name]
    for name in ("education", "skills", "projects", "experience"):
        if name not in present:
            tips.append(f"Add a clear '{name.title()}' section.")
    breakdown["Sections"] = sec_score

    # 3. Length (15)
    n = len(words)
    if 350 <= n <= 900: length = 15
    elif 200 <= n < 350 or 900 < n <= 1200: length = 9
    else: length = 4
    if n < 350: tips.append(f"Resume is short ({n} words). Add detail on projects and impact.")
    elif n > 900: tips.append(f"Resume is long ({n} words). Aim for 1-2 pages.")
    breakdown["Length"] = length

    # 4. Action verbs (15)
    verbs = {w for w in re.findall(r"[a-z]+", low) if w in ACTION_VERBS}
    verb_score = min(15, len(verbs) * 2.5)
    if len(verbs) < 5: tips.append("Start bullet points with strong action verbs (built, deployed, optimized).")
    breakdown["Action verbs"] = round(verb_score, 1)

    # 5. Quantified impact (20)
    numbers = re.findall(r"\b\d+(?:\.\d+)?\s?(?:%|x|k|\+|users|students|projects|records|hours|lpa)", low)
    quant_score = min(20, len(numbers) * 5)
    if len(numbers) < 3: tips.append("Quantify results (e.g., 'improved accuracy by 12%', 'served 500+ users').")
    breakdown["Quantified impact"] = quant_score

    # 6. Skills richness (10)
    from core.skill_extractor import extract_skills
    skills = extract_skills(t)
    skill_score = min(10, len(skills) * 1.0)
    if len(skills) < 8: tips.append("List more relevant technical skills (tools, languages, frameworks).")
    breakdown["Skills richness"] = skill_score

    total = round(min(100, sum(breakdown.values())))
    grade = "Excellent" if total >= 80 else "Good" if total >= 65 else "Fair" if total >= 45 else "Needs work"
    return {"score": total, "grade": grade, "breakdown": breakdown, "tips": tips,
            "word_count": n, "skills_found": skills, "sections_found": present}
