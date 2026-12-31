# JobTrust AI – Trusted Job & Internship Platform

Flask + MySQL web app combining a **College Placement Management System** with an **AI fake-job risk detector**.
Roles: **Student**, **Admin/TPO**, **Recruiter**.

> The fraud score is an **automated risk indicator (0–100)** for human review. It is *not* proof that a company
> is fraudulent and the ML output is *uncalibrated* (not a verified fraud probability). Company verification is a
> separate, admin-approved workflow.

## Quick start (Windows)
```bat
cd JobTrust_AI
py -3.13 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
**Option A – quick test without MySQL:** set `USE_SQLITE=1` in `.env`.
**Option B – MySQL:** set `DB_PASSWORD` in `.env`, then
```bat
mysql -u root -p < database\schema.sql
```
Then:
```bat
python -m ai_engine.make_sample_dataset
python -m ai_engine.train
flask --app app seed
python app.py
```
Open http://127.0.0.1:5000

Demo logins (**change before deploying**): admin `admin@jobtrust.ai / Admin@12345`, student `student@demo.com / Student@123`,
recruiter `hr@acmetech.example / Recruiter@123`.

## Real dataset (important)
`dataset/sample_fake_job_postings.csv` is **synthetic demo data** (metrics will look ~100%, which is meaningless).
For your report download **EMSCAD** (Employment Scam Aegean Dataset, `fake_job_postings.csv`, Kaggle), **check its licence**,
place it in `dataset/` and run `python -m ai_engine.train`. Report the real metrics from `models/metrics.json`.

## Structure
| Path | Purpose |
|---|---|
| `app.py`, `config.py` | entry point, configuration |
| `backend/` | Flask app factory, models, blueprints (`auth, student, recruiter, admin, api`), analytics, utils |
| `ai_engine/` | independent of Flask: `preprocess, train, predictor, company_verify, resume_analyzer` |
| `frontend/` | Jinja templates + static (Bootstrap 5, Chart.js via CDN – no npm) |
| `database/` | `schema.sql` (MySQL DDL), `seed.py`, `export_schema.py` |
| `models/` | trained model + `metrics.json` |
| `tests/` | pytest suite: `python -m pytest -q` (set `USE_SQLITE=1`) |

## Security implemented
Password hashing (Werkzeug), role-based access, CSRF (Flask-WTF), session cookie flags, input validation,
PDF magic-byte validation + random stored names + 5 MB limit, ORM (SQL-injection safe), ownership checks on resumes/jobs/applications,
CSV-injection-safe exports, security headers, admin audit log. For production set a strong `SECRET_KEY`, `COOKIE_SECURE=1`, use HTTPS and
`waitress-serve --port=8000 app:app` (Windows) or gunicorn (Linux).

## What is done vs. next phases
Done (working, tested): auth, 3 dashboards, jobs/applications, approvals, drives, interviews, notifications, fraud detector (rules + TF-IDF ML),
company verification checks + admin workflow, PDF resume analysis & skill gap, analytics + CSV reports.
Still to produce for submission: SRS, ER/DFD/architecture diagrams, project report, PPT, BERT (advanced), deployment on Render/PythonAnywhere.
Ask for these phase by phase.

## Application Screenshots

### Admin / TPO Dashboard
![Admin Dashboard](screenshots/admin-dashboard.png)
