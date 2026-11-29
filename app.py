"""AI Career Coach - Streamlit app.  Run:  streamlit run app.py"""
import pandas as pd
import streamlit as st

from core import storage
from core.career_matcher import match_careers, skill_gap
from core.interview import evaluate_answer, get_questions
from core.llm import ask_claude, llm_available, rule_based_reply
from core.resume_parser import parse_resume
from core.resume_score import score_resume
from core.skill_extractor import extract_skills, load_careers

st.set_page_config(page_title="AI Career Coach", page_icon="🎯", layout="wide")

CAREER_TITLES = [c["title"] for c in load_careers()]
ss = st.session_state
ss.setdefault("resume_text", "")
ss.setdefault("skills", [])
ss.setdefault("chat", [])
ss.setdefault("iv_questions", [])
ss.setdefault("iv_results", {})


def profile_context() -> str:
    return (f"Name: {ss.get('name','')}\nEducation: {ss.get('education','')}\nLevel: {ss.get('level','')}\n"
            f"Target role: {ss.get('target','')}\nSkills: {', '.join(ss.skills)}")


# ---------------- Sidebar: profile ----------------
with st.sidebar:
    st.title("🎯 AI Career Coach")
    st.caption("Claude-powered" if llm_available() else "Offline mode (add ANTHROPIC_API_KEY for AI chat)")
    ss.name = st.text_input("Your name", value=ss.get("name", ""), placeholder="e.g. Priya")
    ss.education = st.text_input("Education", value=ss.get("education", ""), placeholder="B.Sc Data Science, 3rd year")
    ss.level = st.selectbox("Experience level", ["Student", "Fresher", "1-3 years", "3-6 years", "6+ years"],
                            index=["Student", "Fresher", "1-3 years", "3-6 years", "6+ years"].index(ss.get("level", "Student")))
    ss.target = st.selectbox("Target role", CAREER_TITLES,
                             index=CAREER_TITLES.index(ss.get("target", CAREER_TITLES[0])))
    manual = st.text_area("Add skills manually (comma separated)", value=ss.get("manual", ""))
    ss.manual = manual
    manual_list = [s.strip().lower() for s in manual.split(",") if s.strip()]
    ss.skills = sorted(set(extract_skills(ss.resume_text)) | set(manual_list))
    st.markdown(f"**Skills detected:** {len(ss.skills)}")
    if ss.skills:
        st.write(", ".join(ss.skills))
    if ss.name and st.button("💾 Save profile"):
        storage.save_profile(ss.name, {"education": ss.education, "level": ss.level, "target": ss.target,
                                       "manual": ss.manual, "resume_text": ss.resume_text})
        st.success("Profile saved.")
    if ss.name and st.button("📂 Load profile"):
        data = storage.load_profile(ss.name)
        if data:
            ss.update(data)
            st.rerun()
        else:
            st.warning("No saved profile for that name.")

tab_resume, tab_match, tab_gap, tab_iv, tab_chat, tab_goals = st.tabs(
    ["📄 Resume Analyzer", "🧭 Career Matches", "🛠 Skill Gap & Roadmap", "🎤 Mock Interview", "💬 AI Coach", "✅ Goals & Progress"])

# ---------------- Resume ----------------
with tab_resume:
    st.header("Resume Analyzer")
    up = st.file_uploader("Upload resume (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"])
    pasted = st.text_area("...or paste your resume text", height=160, value="")
    if st.button("Analyze resume", type="primary"):
        try:
            if up is not None:
                ss.resume_text = parse_resume(up.getvalue(), up.name)
            elif pasted.strip():
                ss.resume_text = pasted.strip()
            else:
                st.warning("Upload a file or paste text first.")
            st.rerun() if ss.resume_text else None
        except Exception as exc:
            st.error(f"Could not read the file: {exc}")
    if ss.resume_text:
        res = score_resume(ss.resume_text)
        c1, c2, c3 = st.columns(3)
        c1.metric("ATS score", f"{res['score']}/100", res["grade"])
        c2.metric("Words", res["word_count"])
        c3.metric("Skills found", len(res["skills_found"]))
        st.progress(res["score"] / 100)
        left, right = st.columns(2)
        with left:
            st.subheader("Score breakdown")
            st.bar_chart(pd.Series(res["breakdown"]))
        with right:
            st.subheader("Improvement tips")
            for tip in res["tips"] or ["Great job! Your resume covers the key ATS checks."]:
                st.write("• " + tip)
        with st.expander("Extracted resume text"):
            st.text(ss.resume_text[:6000])
    else:
        st.info("Upload or paste a resume to get an ATS score and tips.")

# ---------------- Matches ----------------
with tab_match:
    st.header("Career Matches")
    if not ss.skills and not ss.resume_text:
        st.info("Analyze a resume or add skills in the sidebar to see matches.")
    else:
        matches = match_careers(ss.resume_text, ss.skills, top_n=6)
        st.bar_chart(pd.DataFrame({"Match %": [m["score"] for m in matches]}, index=[m["title"] for m in matches]))
        for m in matches:
            with st.expander(f"{m['title']} - {m['score']}% match (skill coverage {m['coverage']}%)"):
                st.write(m["description"])
                s = m["salary_lpa"]
                st.write(f"**Typical salary (India, LPA):** Entry {s['entry']} | Mid {s['mid']} | Senior {s['senior']}  *(indicative)*")
                st.write("**You have:** " + (", ".join(m["have"]) or "-"))
                st.write("**To learn:** " + (", ".join(m["missing"]) or "-"))
                st.write("**Certifications:** " + ", ".join(m["certifications"]))

# ---------------- Skill gap ----------------
with tab_gap:
    st.header("Skill Gap & Roadmap")
    role = st.selectbox("Role to analyse", CAREER_TITLES, index=CAREER_TITLES.index(ss.target), key="gap_role")
    gap = skill_gap(ss.skills, role)
    st.metric("Readiness", f"{gap['readiness']}%")
    st.progress(gap["readiness"] / 100)
    a, b = st.columns(2)
    a.success("**Skills you have**\n\n" + ("\n".join(f"- {s}" for s in gap["have"]) or "None yet"))
    b.warning("**Skills to build**\n\n" + ("\n".join(f"- {s}" for s in gap["missing"]) or "You're all set!"))
    st.subheader("Learning roadmap")
    for stage in gap["career"]["roadmap"]:
        with st.expander(stage["stage"], expanded=True):
            for item in stage["items"]:
                st.checkbox(item, key=f"rm_{role}_{stage['stage']}_{item}")
    st.subheader("Recommended certifications")
    for cert in gap["career"]["certifications"]:
        st.write("🎓 " + cert)
    if st.button("➕ Add missing skills as goals") and ss.name:
        for s in gap["missing"][:5]:
            storage.add_goal(ss.name, f"Learn {s} for {role}")
        st.success("Goals added.")

# ---------------- Interview ----------------
with tab_iv:
    st.header("Mock Interview")
    st.caption(f"Questions for **{ss.target}**")
    n_t = st.slider("Technical questions", 1, 4, 3)
    n_b = st.slider("Behavioral questions", 1, 4, 2)
    if st.button("Start new interview", type="primary"):
        ss.iv_questions = get_questions(ss.target, n_t, n_b)
        ss.iv_results = {}
    scores = []
    for i, q in enumerate(ss.iv_questions):
        st.markdown(f"**Q{i+1} ({q['type']}).** {q['q']}")
        ans = st.text_area("Your answer", key=f"ans_{i}", height=110)
        if st.button("Get feedback", key=f"fb_{i}"):
            ss.iv_results[i] = evaluate_answer(q, ans)
            if ss.get("name"):
                storage.log_interview(ss.name, ss.target, q["q"], ss.iv_results[i]["score"])
        r = ss.iv_results.get(i)
        if r:
            scores.append(r["score"])
            st.progress(r["score"] / 100, text=f"Score {r['score']}/100")
            for line in r["feedback"]:
                st.write("• " + line)
            if llm_available() and ans.strip():
                if st.button("Ask Claude for deeper feedback", key=f"ai_{i}"):
                    reply = ask_claude([{"role": "user", "content":
                        f"Interview question: {q['q']}\nMy answer: {ans}\nGive concise feedback and an improved sample answer."}],
                        profile_context())
                    st.info(reply)
        st.divider()
    if scores:
        st.success(f"Average score so far: {round(sum(scores)/len(scores))}/100")
    if ss.get("name"):
        hist = storage.interview_history(ss.name)
        if hist:
            st.subheader("Your progress")
            df = pd.DataFrame(hist)
            st.line_chart(df["score"])

# ---------------- Chat ----------------
with tab_chat:
    st.header("AI Career Coach")
    for m in ss.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    prompt = st.chat_input("Ask about skills, resume, projects, interviews, salary...")
    if prompt:
        ss.chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        gap = skill_gap(ss.skills, ss.target)
        reply = ask_claude(ss.chat[-10:], profile_context())
        if reply is None or reply.startswith("(AI service error"):
            fallback = rule_based_reply(prompt, ss.target, ss.skills, gap["missing"])
            reply = (reply + "\n\n" if reply else "") + fallback
        ss.chat.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)

# ---------------- Goals ----------------
with tab_goals:
    st.header("Goals & Progress")
    if not ss.get("name"):
        st.info("Enter your name in the sidebar to track goals.")
    else:
        new = st.text_input("New goal", placeholder="Finish SQL course by Dec 15")
        if st.button("Add goal") and new.strip():
            storage.add_goal(ss.name, new.strip())
            st.rerun()
        goals = storage.list_goals(ss.name)
        done = sum(g["done"] for g in goals)
        if goals:
            st.progress(done / len(goals), text=f"{done}/{len(goals)} completed")
        for g in goals:
            c1, c2 = st.columns([8, 1])
            checked = c1.checkbox(g["goal"], value=bool(g["done"]), key=f"g_{g['id']}")
            if checked != bool(g["done"]):
                storage.set_goal_done(g["id"], checked)
                st.rerun()
            if c2.button("🗑", key=f"d_{g['id']}"):
                storage.delete_goal(g["id"])
                st.rerun()
