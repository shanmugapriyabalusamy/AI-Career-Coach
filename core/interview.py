"""Mock interview question bank and answer evaluation."""
from __future__ import annotations
import json
import random
import re
from typing import Dict, List

from config import QUESTIONS_FILE

STAR_WORDS = {"situation": ["when", "during", "project", "team"], "task": ["responsible", "goal", "needed", "task"],
              "action": ["i built", "i led", "i created", "i decided", "i implemented", "i worked", "i developed", "i organized"],
              "result": ["result", "increased", "reduced", "improved", "achieved", "%", "outcome"]}


def _load() -> Dict:
    with open(QUESTIONS_FILE, encoding="utf-8") as f:
        return json.load(f)


def get_questions(career: str, n_technical: int = 3, n_behavioral: int = 2, seed: int | None = None) -> List[Dict]:
    data = _load()
    rng = random.Random(seed)
    tech = list(data["technical"].get(career, []))
    behav = list(data["general"]["behavioral"])
    rng.shuffle(tech); rng.shuffle(behav)
    qs = [dict(q, type="technical") for q in tech[:n_technical]] + [dict(q, type="behavioral") for q in behav[:n_behavioral]]
    return qs


def evaluate_answer(question: Dict, answer: str) -> Dict:
    ans = (answer or "").strip()
    low = ans.lower()
    words = re.findall(r"\w+", ans)
    kws = [k.lower() for k in question.get("keywords", [])]
    hit = [k for k in kws if k in low]
    miss = [k for k in kws if k not in low]
    kw_score = (len(hit) / len(kws)) * 50 if kws else 25

    n = len(words)
    length_score = 20 if 60 <= n <= 220 else 12 if 30 <= n < 60 or 220 < n <= 320 else 4 if n else 0

    structure = 0
    if question.get("type") == "behavioral":
        parts = sum(any(m in low for m in marks) for marks in STAR_WORDS.values())
        structure = parts / 4 * 30
    else:
        has_example = any(w in low for w in ("for example", "e.g", "for instance", "in my project", "i used"))
        structure = 30 * (0.5 + (0.5 if has_example else 0)) if n > 25 else 5

    total = round(min(100, kw_score + length_score + structure))
    feedback: List[str] = []
    if n < 40: feedback.append("Your answer is short. Aim for 60-200 words with a concrete example.")
    if n > 320: feedback.append("Your answer is long. Tighten it to the key points.")
    if miss: feedback.append("Consider covering: " + ", ".join(miss[:5]) + ".")
    if question.get("type") == "behavioral": feedback.append("Structure with STAR: Situation, Task, Action, Result.")
    if not any(ch.isdigit() for ch in ans) and n >= 40: feedback.append("Add a number or measurable outcome.")
    feedback.append("Tip: " + question.get("tip", "Be clear and specific."))
    return {"score": total, "keywords_hit": hit, "keywords_missed": miss, "feedback": feedback, "word_count": n}
