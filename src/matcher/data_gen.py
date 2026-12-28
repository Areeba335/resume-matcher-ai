"""Seeded synthetic data: candidates, jobs and application outcomes.

Standard library only. The same seed always gives byte-identical files.
"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

N_CANDIDATES, N_JOBS, N_APPLICATIONS = 300, 60, 1200
# Fixed window (never datetime.now(), which would break reproducibility)
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 7, 1, tzinfo=timezone.utc)

CITIES = ["Lahore", "Karachi", "Islamabad", "Peshawar", "Multan"]

# canonical skill -> spellings seen in real resumes
ALIASES = {
    "Python": ["Python", "Python3"],
    "SQL": ["SQL", "MySQL"],
    "JavaScript": ["JavaScript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "Node"],
    "React": ["React", "React.js", "ReactJS"],
    "Machine Learning": ["Machine Learning", "ML"],
    "Docker": ["Docker"],
    "AWS": ["AWS", "Amazon Web Services"],
    "FastAPI": ["FastAPI", "Fast API"],
    "Git": ["Git", "GitHub"],
    "PostgreSQL": ["PostgreSQL", "Postgres"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "Java": ["Java"],
    "Excel": ["Excel", "MS Excel"],
    "Vue.js": ["Vue.js", "Vue", "Vue3"],
    "C++": ["C++", "CPP"],
}

ROLES = {
    "Data Analyst": ["SQL", "Excel", "Python", "PostgreSQL", "Git"],
    "ML Engineer": ["Python", "Machine Learning", "scikit-learn", "Docker", "AWS", "SQL", "C++"],
    "Backend Developer": ["Python", "FastAPI", "PostgreSQL", "Docker", "Git", "Node.js"],
    "Frontend Developer": ["JavaScript", "React", "Vue.js", "Git", "Node.js"],
    "Full Stack Developer": ["JavaScript", "React", "Node.js", "SQL", "Docker", "Git"],
    "Java Developer": ["Java", "SQL", "Git", "Docker", "AWS"],
}


def messy(rng, skill):
    """Return a skill with a random alias, casing and stray spaces."""
    text = rng.choice(ALIASES[skill])
    text = rng.choices([text, text.lower(), text.upper()], weights=[70, 20, 10])[0]
    if rng.random() < 0.10:
        text += " "
    if rng.random() < 0.05:
        text = " " + text
    return text


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def make_candidates(rng):
    rows, truth = [], {}
    for i in range(1, N_CANDIDATES + 1):
        cid = f"C{i:04d}"
        role = rng.choice(list(ROLES))
        fresh = rng.random() < 0.20
        sparse = rng.random() < 0.10
        years = 0 if fresh else rng.randint(1, 6)
        if sparse:
            count = rng.randint(0, 2)
        else:
            count = rng.randint(2, 3) if fresh else rng.randint(3, len(ROLES[role]))
        skills = rng.sample(ROLES[role], min(count, len(ROLES[role])))
        if not sparse and rng.random() < 0.30:
            extra = rng.choice(list(ALIASES))
            if extra not in skills:
                skills.append(extra)
        raw = [messy(rng, s) for s in skills]

        if sparse:
            resume = "Looking for opportunities." if rng.random() < 0.5 else ""
        elif fresh:
            resume = f"Fresh graduate interested in {role} roles. Coursework and projects: {', '.join(raw)}."
        else:
            resume = f"{role} with {years} years of experience. Skills: {', '.join(raw)}."

        rows.append({"candidate_id": cid, "city": rng.choice(CITIES), "years_exp": years,
                     "raw_skills": raw, "resume_text": resume})
        truth[cid] = set(skills)  # clean skills, used only to score outcomes
    return rows, truth


def make_jobs(rng):
    rows, truth = [], {}
    for i in range(1, N_JOBS + 1):
        jid = f"J{i:03d}"
        role = rng.choice(list(ROLES))
        pool = ROLES[role]
        required = rng.sample(pool, rng.randint(2, 3))
        rest = [s for s in pool if s not in required]
        preferred = rng.sample(rest, rng.randint(1, min(2, len(rest))))
        # first job opens on day 0 so the data covers the whole window
        offset = 0 if i == 1 else rng.randint(0, 150)
        created = START + timedelta(days=offset, seconds=rng.randrange(86400))
        rows.append({"job_id": jid, "title": role,
                     "required_skills": [messy(rng, s) for s in required],
                     "preferred_skills": [messy(rng, s) for s in preferred],
                     "created_at": iso(created)})
        truth[jid] = (set(required), set(preferred), created)
    return rows, truth


def make_applications(rng, candidates, cand_truth, job_truth):
    years = {c["candidate_id"]: c["years_exp"] for c in candidates}
    pairs = [(c, j) for c in cand_truth for j in job_truth]
    rows = []
    for cid, jid in rng.sample(pairs, N_APPLICATIONS):  # no duplicate applications
        required, preferred, created = job_truth[jid]
        skills = cand_truth[cid]
        # better skill overlap -> higher chance of shortlist, plus randomness
        chance = (0.05
                  + 0.55 * len(skills & required) / len(required)
                  + 0.20 * len(skills & preferred) / len(preferred)
                  + 0.01 * min(years[cid], 10))
        window = min(int((END - created).total_seconds()), 30 * 86400)
        applied = created + timedelta(seconds=rng.randrange(window))
        rows.append({"candidate_id": cid, "job_id": jid, "applied_at": iso(applied),
                     "shortlisted": int(rng.random() < chance)})
    rows.sort(key=lambda r: (r["applied_at"], r["candidate_id"], r["job_id"]))
    return rows


def generate(seed=42):
    rng = random.Random(seed)
    candidates, cand_truth = make_candidates(rng)
    jobs, job_truth = make_jobs(rng)
    applications = make_applications(rng, candidates, cand_truth, job_truth)
    return {"candidates": candidates, "jobs": jobs, "outcomes": applications}


def write_jsonl(data, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in data.items():
        # newline="\n" keeps Windows and Linux output identical
        with open(out / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/synthetic")
    args = parser.parse_args()
    data = generate(args.seed)
    write_jsonl(data, args.out)
    for name, rows in data.items():
        print(f"{name}: {len(rows)} rows -> {args.out}/{name}.jsonl")


if __name__ == "__main__":
    main()
