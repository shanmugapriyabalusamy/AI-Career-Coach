from pathlib import Path

from core.career_matcher import match_careers, skill_gap
from core.interview import evaluate_answer, get_questions
from core.llm import rule_based_reply
from core.resume_parser import parse_resume
from core.resume_score import score_resume
from core.skill_extractor import extract_skills

SAMPLE = (Path(__file__).resolve().parent.parent / "sample_resume.txt").read_text(encoding="utf-8")


def test_extract_skills():
    s = extract_skills("I know Python, SQL, sklearn and ReactJS. Also k8s and CI/CD.")
    for k in ("python", "sql", "scikit-learn", "react", "kubernetes", "ci/cd"):
        assert k in s


def test_resume_score_range():
    r = score_resume(SAMPLE)
    assert 0 <= r["score"] <= 100 and r["score"] >= 60
    assert "skills" in r["sections_found"]


def test_empty_resume():
    assert score_resume("")["score"] < 30


def test_match_prefers_data_roles():
    top = [m["title"] for m in match_careers(SAMPLE, top_n=3)]
    assert any("Data" in t or "Machine" in t for t in top)


def test_skill_gap():
    g = skill_gap(["python", "sql"], "Data Scientist")
    assert "python" in g["have"] and "statistics" in g["missing"]
    assert 0 < g["readiness"] < 100


def test_interview_flow():
    qs = get_questions("Data Scientist", seed=1)
    assert len(qs) == 5
    good = evaluate_answer(qs[0], "For example in my project I used regularization to manage bias and variance, "
                                  "reducing overfitting and underfitting by controlling model complexity. It improved accuracy by 8%. " * 2)
    bad = evaluate_answer(qs[0], "idk")
    assert good["score"] > bad["score"]


def test_parse_txt():
    assert "Priya" in parse_resume(SAMPLE.encode(), "r.txt")


def test_rule_reply():
    assert "Resume" in rule_based_reply("improve my resume")
