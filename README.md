# resume-matcher-ai

An AI/ML project for matching resumes with suitable job opportunities.
Runs on a laptop CPU with no paid API keys. Needs Python 3.12 or newer.

## Setup (3 steps)

1. Create and activate a virtual environment
   - Windows (PowerShell): `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
2. Install: `pip install -r requirements.txt`
3. Generate data and test: `python -m matcher.data_gen` then `pytest`

## Data

Written to `data/synthetic/` (not committed; regenerate any time). Seed defaults to 42.

| File | Rows | Fields |
|---|---|---|
| candidates.jsonl | 300 | candidate_id, city, years_exp, raw_skills, resume_text |
| jobs.jsonl | 60 | job_id, title, required_skills, preferred_skills, created_at |
| applications.jsonl | 1200 | candidate_id, job_id, applied_at, shortlisted |

Timestamps cover January to June 2026. Skills are deliberately messy (aliases,
casing, stray spaces), and some profiles are fresh graduates or nearly empty.
`shortlisted` is simulated from skill overlap, experience and random noise.
