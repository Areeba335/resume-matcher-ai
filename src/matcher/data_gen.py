
import random
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta


# Skills used to generate synthetic candidate and job data
SKILLS = [
    "Python", "python ", "Java", "C++", "JavaScript",
    "React", "Node.js", "NodeJS", "HTML", "CSS",
    "SQL", "Django", "Flask", "Machine Learning",
    "Data Analysis", "FastAPI", "Git", "AWS"
]

CITIES = [
    "Lahore", "Karachi", "Islamabad", "Faisalabad",
    "Rawalpindi", "Multan", "Peshawar"
]

START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 6, 30)


def random_date(rng, start, end):
    """Generate a random date between two dates."""
    days = (end - start).days
    return start + timedelta(days=rng.randint(0, days))


def generate_candidates(rng, total=300):
    """Generate synthetic candidate profiles."""
    candidates = []

    for i in range(1, total + 1):
        years_exp = rng.choice([0, 0, 0, 1, 2, 3, 4, 5])

        raw_skills = rng.sample(SKILLS, k=rng.randint(2, 6))

        skills_text = ", ".join(raw_skills)

        candidate = {
            "candidate_id": f"CAND-{i:03d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": (
                f"Candidate with {years_exp} years of experience. "
                f"Skills include {skills_text}."
            )
        }

        candidates.append(candidate)

    return candidates


def generate_jobs(rng, total=60):
    """Generate synthetic job postings."""

    job_titles = [
        "Python Developer",
        "Frontend Developer",
        "Backend Developer",
        "Data Analyst",
        "Machine Learning Engineer",
        "Software Engineer",
        "Full Stack Developer",
        "Java Developer"
    ]

    jobs = []

    for i in range(1, total + 1):
        required = rng.sample(SKILLS, k=rng.randint(2, 4))

        remaining = [skill for skill in SKILLS if skill not in required]
        preferred = rng.sample(remaining, k=2)

        created_at = random_date(
            rng,
            START_DATE,
            datetime(2026, 4, 30)
        )

        job = {
            "job_id": f"JOB-{i:03d}",
            "title": rng.choice(job_titles),
            "required_skills": required,
            "preferred_skills": preferred,
            "created_at": created_at.isoformat()
        }

        jobs.append(job)

    return jobs


def generate_outcomes(rng, candidates, jobs, total=1200):
    """Generate synthetic job application outcomes."""

    all_pairs = [
        (candidate, job)
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(all_pairs, total)

    outcomes = []

    for candidate, job in selected_pairs:

        candidate_skills = {
            skill.strip().lower()
            for skill in candidate["raw_skills"]
        }

        required_skills = {
            skill.strip().lower()
            for skill in job["required_skills"]
        }

        matched_skills = len(candidate_skills & required_skills)

        # Candidates with more matching skills
        # have a higher chance of being shortlisted.
        probability = 0.15 + (
            0.65 * matched_skills / len(required_skills)
        )

        if candidate["years_exp"] == 0:
            probability *= 0.8

        probability = min(probability, 0.95)

        shortlisted = int(rng.random() < probability)

        job_date = datetime.fromisoformat(job["created_at"])

        applied_at = random_date(
            rng,
            job_date,
            END_DATE
        )

        outcome = {
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied_at.isoformat(),
            "shortlisted": shortlisted
        }

        outcomes.append(outcome)

    return outcomes


def save_jsonl(data, file_path):
    """Save records in JSON Lines format."""

    with open(file_path, "w", encoding="utf-8", newline="\n") as file:
        for record in data:
            file.write(
                json.dumps(
                    record,
                    sort_keys=True,
                    ensure_ascii=False
                ) + "\n"
            )


def generate_dataset(seed=42, output_dir=None):
    """Generate and save all synthetic datasets."""

    rng = random.Random(seed)

    if output_dir is None:
        project_root = Path(__file__).resolve().parents[2]
        output_dir = project_root / "data" / "synthetic"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    outcomes = generate_outcomes(rng, candidates, jobs)

    save_jsonl(candidates, output_dir / "candidates.jsonl")
    save_jsonl(jobs, output_dir / "jobs.jsonl")
    save_jsonl(outcomes, output_dir / "outcomes.jsonl")

    print(f"Generated {len(candidates)} candidates.")
    print(f"Generated {len(jobs)} jobs.")
    print(f"Generated {len(outcomes)} application outcomes.")
    print(f"Files saved in: {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate synthetic Resume Matcher AI data."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible data."
    )

    args = parser.parse_args()

    generate_dataset(seed=args.seed)
