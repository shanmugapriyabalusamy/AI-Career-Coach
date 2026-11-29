"""Extract known skills from free text using a vocabulary + aliases."""
from __future__ import annotations
import json
import re
from functools import lru_cache
from typing import Dict, List, Set

from config import CAREERS_FILE

# alias -> canonical skill
ALIASES: Dict[str, str] = {
    "ml": "machine learning", "sklearn": "scikit-learn", "scikit learn": "scikit-learn",
    "js": "javascript", "reactjs": "react", "react.js": "react", "node": "node.js", "nodejs": "node.js",
    "k8s": "kubernetes", "powerbi": "power bi", "ms excel": "excel", "microsoft excel": "excel",
    "postgres": "postgresql", "mongo": "mongodb", "restful": "rest api", "rest apis": "rest api",
    "restful api": "rest api", "tf": "tensorflow", "dl": "deep learning", "natural language processing": "nlp",
    "amazon web services": "aws", "google cloud": "gcp", "ci cd": "ci/cd", "cicd": "ci/cd",
    "data viz": "data visualization", "visualisation": "data visualization", "visualization": "data visualization",
    "matplotlib": "data visualization", "seaborn": "data visualization", "plotly": "data visualization",
    "tailwindcss": "tailwind", "ui/ux": "ui design", "user interface": "ui design",
    "test case": "test cases", "unit testing": "manual testing", "scrum": "agile", "kanban": "agile",
    "wireshark": "networking", "tcp/ip": "networking", "owasp top 10": "owasp", "pen testing": "penetration testing",
    "pentesting": "penetration testing", "xgboost": "machine learning", "bert": "nlp", "streamlit": "python",
    "django": "django", "flask": "flask", "fastapi": "fastapi",
}


@lru_cache(maxsize=1)
def load_careers() -> List[dict]:
    with open(CAREERS_FILE, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def skill_vocabulary() -> Set[str]:
    vocab: Set[str] = set()
    for career in load_careers():
        vocab.update(s.lower() for s in career["skills"])
    vocab.update(ALIASES.values())
    return vocab


def _pattern(term: str) -> re.Pattern:
    # word-ish boundaries that also work for terms like "c++", "node.js", "ci/cd"
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.IGNORECASE)


def extract_skills(text: str) -> List[str]:
    """Return sorted list of canonical skills found in text."""
    if not text:
        return []
    found: Set[str] = set()
    for skill in skill_vocabulary():
        if _pattern(skill).search(text):
            found.add(skill)
    for alias, canonical in ALIASES.items():
        if _pattern(alias).search(text):
            found.add(canonical)
    return sorted(found)
