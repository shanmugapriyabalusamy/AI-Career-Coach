# 🎯 AI Career Coach

A complete, runnable career-coaching application built with Python and Streamlit.
It works fully **offline** (rule-based + scikit-learn) and becomes an AI chat coach when you add an Anthropic (Claude) API key.

## Features
| Tab | What it does |
|---|---|
| 📄 Resume Analyzer | Upload PDF/DOCX/TXT or paste text. ATS score (0-100), breakdown chart, improvement tips, skill extraction |
| 🧭 Career Matches | Ranks 14 careers using TF-IDF similarity + skill coverage; salary ranges (India, LPA, indicative), certifications |
| 🛠 Skill Gap & Roadmap | Readiness %, skills you have vs. need, staged learning roadmap with checkboxes, add gaps as goals |
| 🎤 Mock Interview | Role-specific technical + behavioral (STAR) questions, scored feedback, progress chart |
| 💬 AI Coach | Chat with Claude (if key set) or built-in rule-based coach |
| ✅ Goals & Progress | SQLite-backed goal tracker, saved profiles and interview history |

## Quick start
```bash
# Linux / macOS
./run.sh

# Windows
run.bat

# or manually
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501. Try `sample_resume.txt` to see it in action.

## Enable Claude AI chat (optional)
```bash
cp .env.example .env      # Windows: copy .env.example .env
# edit .env and set ANTHROPIC_API_KEY=your_key
```
`CLAUDE_MODEL` can be changed in `.env`.

## Project structure
```
ai_career_coach/
├── app.py                 # Streamlit UI
├── config.py              # settings, paths, env vars
├── core/
│   ├── resume_parser.py   # PDF / DOCX / TXT reader
│   ├── skill_extractor.py # skill vocabulary + aliases
│   ├── resume_score.py    # ATS scoring + tips
│   ├── career_matcher.py  # TF-IDF + skill-coverage matching, skill gap
│   ├── interview.py       # question bank + answer scoring
│   ├── llm.py             # Claude integration + offline fallback
│   └── storage.py         # SQLite persistence
├── data/
│   ├── careers.json       # careers, skills, roadmaps, certifications
│   └── interview_questions.json
├── tests/test_core.py     # unit tests (pytest)
├── sample_resume.txt
├── requirements.txt  .env.example  run.sh  run.bat
```

## Run tests
```bash
pytest -q
```

## Customize
- **Add a career:** append an entry to `data/careers.json` (title, description, skills, salary_lpa, roadmap, certifications).
- **Add interview questions:** edit `data/interview_questions.json` under `technical[<career title>]`.
- **Add skill aliases:** edit `ALIASES` in `core/skill_extractor.py`.

## Notes
- Salary figures are indicative only and vary by city, company and skills.
- Resume text and API calls stay on your machine except messages sent to the Claude API when a key is configured.
