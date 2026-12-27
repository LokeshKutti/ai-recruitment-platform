# TalentDesk: AI-Powered Recruitment & Hiring Automation

A working prototype of a "Virtual AI HR Recruiter": HR describes a hire in plain English, the AI drafts
the job description, PDF resumes are screened and ranked with reasons, candidates take a text interview,
and HR reviews the AI report and makes the decision.

**Stack:** React (Vite) + Bootstrap · Python FastAPI · PostgreSQL (SQLAlchemy) · Google Gemini API
(Claude API also supported) · pypdf for resume parsing.

**Design:** a mid-century cartoon look (warm paper, ink outlines, numbered medallions), inspired by the
"Mid-century Cartoon" style guide in [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar). All shapes are
drawn in our own CSS; no artwork from that project is used. A button in the bottom-right corner switches between light and dark themes. Fonts: Jost, Alfa Slab One and Oleo Script.

## Setup

Requirements: Python 3.11+, Node.js 20+, PostgreSQL 14+.

### 1. Backend

```powershell
cd backend
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`:

- `DATABASE_URL`: put your PostgreSQL password in place of the second `postgres`
  (write `@` as `%40` if your password contains it).
- `GEMINI_API_KEY`: a key from Google AI Studio (https://aistudio.google.com/apikey).

```powershell
python create_database.py
python -m uvicorn app.main:app --reload
```

Tables are created on first start. API docs: http://localhost:8000/docs

### 2. Frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and sign in with `HR_USERNAME` / `HR_PASSWORD` from `backend/.env`.

### 3. Try it

1. **AI Assistant**: send the example request, check the draft, save the job.
2. **Jobs**: open the job and upload the PDFs in `sample_resumes/` (all people are fictional).
3. **Candidates**: open one, read "Why this score?", change status or add a note.
4. Schedule an interview, open the private link, answer and submit.
5. Return to the candidate page, read the report, approve or reject the recommendation.

### Tests

```powershell
cd backend
python -m pytest
```

The test runs the whole hiring flow with a temporary database and no AI key.

## Deployment (Render)

The React app is built and served by FastAPI, so there is one service and one address.
`render.yaml` creates that service and a PostgreSQL database. In Render choose **New > Blueprint**, pick this
repository, and enter `HR_PASSWORD` and `GEMINI_API_KEY`. The server refuses to start on Render with the
demo password.

## Folder structure

```
backend/
  app/
    main.py          app setup, login, health
    config.py        settings from .env
    models.py        database tables
    schemas.py       request validation and JSON output
    security.py      HR login token
    resume.py        PDF to text
    scoring.py       the matching score
    routers/         jobs.py, candidates.py, public.py (interview link)
    ai/              service.py + prompts.py + one file per provider
  tests/test_app.py
frontend/src/        api.js, ui.jsx, Layout.jsx, pages/
sample_resumes/
```

## Architecture

```
React app  --HTTP/JSON-->  FastAPI  --SQLAlchemy-->  PostgreSQL
                              |
                              +--> ai/service.py --> Gemini (or Claude, or offline rules)
```

### AI integration

| Task | What the AI does | What the code does |
|---|---|---|
| Job description | Turns plain English into structured fields; applies follow-up changes | HR edits and saves |
| Resume screening | Reads facts: education, experience, skills | Calculates the score and result |
| Scanned resumes | Gemini reads the PDF (OCR) when it has no text layer | |
| Interview questions | Writes 5 questions with expected points | Creates the private link |
| Evaluation | Scores each answer with feedback, suggests a next step | HR approves or rejects |

Every AI call asks for **JSON matching a schema**, so replies can be used directly. If a call fails or no
key is set, simple offline rules take over and the screen says so.

### Matching score (explainable)

| Part | Points |
|---|---|
| Required skills found | 50 |
| Preferred skills found | 10 |
| Experience against the minimum | 25 |
| Education against the minimum | 15 |

70+ with the required degree: **shortlisted**. 45+: **under review**. Below: **not shortlisted**.

### Fairness and control

- Only job-related facts are scored; prompts tell the AI to ignore name, gender, age and similar.
- Nothing is recorded by camera or microphone; no face, accent or emotion analysis.
- The candidate must give consent before answers are saved.
- The AI only recommends. HR makes every decision and can override the screening result.
- Resume and answer text is marked as data, so instructions hidden in it should not be followed.

## Data model

```
jobs (id, title, department, openings, min_degree, min_experience, required_skills,
      preferred_skills, responsibilities, summary, status, created_at)
  1 ── * candidates (id, job_id, name, email, phone, education, highest_degree, experience_years,
                     experience, skills, resume_filename, resume_text, score, score_breakdown,
                     screening_result, status, hr_note, analysed_by, created_at)
           1 ── 0..1 interviews (id, candidate_id, token, scheduled_at, status, questions, answers,
                                 report, consent_at, completed_at, hr_decision, created_at)
```

List fields are stored as JSON columns.

## Assumptions, limitations and incomplete features

- One HR account set in `.env`; no user management.
- Interview answers are text only. Voice input is not implemented.
- Scheduling stores a date and time and gives a link; no email or calendar invite is sent, and the link
  is not locked to that time.
- Anyone who has an interview link can use it once, so it must be shared only with the candidate.
- The resume PDF itself is not kept, only its text.
- Offline mode is a keyword check for demos without a key, not a real assessment.
- No database migrations: tables are created at start-up, so a changed model needs a fresh database.
- Candidate text is sent to the AI provider. A real deployment needs a privacy notice and data
  retention rules.
