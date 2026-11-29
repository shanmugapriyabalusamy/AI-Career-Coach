"""Optional Claude integration. Falls back to rule-based coaching when no API key is set."""
from __future__ import annotations
from typing import Dict, List, Optional

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL

SYSTEM_PROMPT = (
    "You are an expert, encouraging AI career coach for students and early-career professionals, "
    "especially in India. Give practical, specific, honest advice: skills to learn, projects to build, "
    "resume improvements, interview prep and realistic timelines. Keep answers concise and use short "
    "bullet points when helpful. Never invent salary guarantees; give ranges and note they vary."
)


def llm_available() -> bool:
    return bool(ANTHROPIC_API_KEY)


def ask_claude(messages: List[Dict], profile_context: str = "", max_tokens: int = 700) -> Optional[str]:
    """Return Claude's reply or None if unavailable / failed."""
    if not llm_available():
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        system = SYSTEM_PROMPT + ("\n\nUser profile:\n" + profile_context if profile_context else "")
        resp = client.messages.create(model=CLAUDE_MODEL, max_tokens=max_tokens, system=system, messages=messages)
        return "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
    except Exception as exc:  # network, auth, etc.
        return f"(AI service error: {exc}) Falling back to built-in coach."


def rule_based_reply(question: str, target_role: str = "", skills: List[str] | None = None,
                     missing: List[str] | None = None) -> str:
    q = question.lower()
    skills = skills or []
    missing = missing or []
    role = target_role or "your target role"
    if any(k in q for k in ("resume", "cv")):
        return ("**Resume tips**\n- Use a one-page, ATS-friendly layout with Education, Skills, Projects, Experience.\n"
                "- Start bullets with action verbs and add numbers (e.g., 'improved accuracy by 12%').\n"
                "- Mirror keywords from the job description.\n- Link GitHub and LinkedIn.")
    if any(k in q for k in ("interview", "question", "prepare")):
        return ("**Interview prep**\n- Practice 5 technical + 5 behavioral questions daily in the Mock Interview tab.\n"
                "- Use STAR for behavioral answers.\n- Prepare a 90-second self-introduction and 2 project deep-dives.")
    if any(k in q for k in ("skill", "learn", "roadmap", "gap")):
        if missing:
            return f"**Skills to learn for {role}**\n" + "\n".join(f"- {m}" for m in missing[:8]) + \
                   "\n\nPick 2 at a time and build one small project for each."
        return f"Open the Skill Gap tab and choose {role} to see a personalised list and roadmap."
    if any(k in q for k in ("project", "portfolio")):
        return (f"**Project ideas for {role}**\n- One end-to-end project with deployment (Streamlit/Flask/React).\n"
                "- One project solving a local/real problem with real data.\n- Write a clear README with screenshots and results.")
    if any(k in q for k in ("salary", "pay", "package", "lpa")):
        return "Check the Career Matches tab for typical LPA ranges. They vary by city, company type and skills; negotiate using market data."
    if any(k in q for k in ("switch", "change career", "transition")):
        return "Map your transferable skills first, close 2-3 key gaps with projects, then target adjacent roles before a full switch."
    if any(k in q for k in ("internship", "fresher", "job", "placement")):
        return ("**Getting your first role**\n- Apply to 10 roles a week with a tailored resume.\n- Use LinkedIn referrals and campus drives.\n"
                "- Keep 2-3 strong projects live on GitHub.")
    have = f" You already have: {', '.join(skills[:6])}." if skills else ""
    return f"Great question. For {role}, focus on skills, 2-3 solid projects and consistent interview practice.{have} Ask me about resume, skills, projects, interviews or salary."
