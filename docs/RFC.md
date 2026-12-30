# RFC: Smart Resume-to-Job Matching Assistant

Areeba · Week 1, Task 2 · Status: proposed

## Goal and scope

Match 50,000 candidates against 5,000 active jobs on a CPU, with no paid APIs, and explain every score. Scoring all 250 million candidate–job pairs in detail is wasteful, so matching runs in two stages. A score measures fit to the job’s stated needs. It is not a probability of being hired.

## 1. Two-stage architecture

```mermaid
flowchart LR
  A[Candidate profile] --> B[Normalise skills]
  B --> C[Stage 1: recall top 100 jobs]
  C --> D[Stage 2: re-rank and explain]
  D --> E[FastAPI JSON response]
```

|  | Stage 1: recall | Stage 2: re-ranker |
| --- | --- | --- |
| Job | Find 100 likely jobs out of 5,000 | Score those 100 from 0 to 100 |
| Method | Skill inverted index (skill → job IDs), weighting rare skills higher; vector similarity fills any remaining places | Transparent weighted rules, listing matched and missing skills |
| Latency target | under 25 ms | under 125 ms |

Job vectors are computed when a job is posted, and candidate vectors when a profile changes, so no model runs during a normal request. The index is updated when jobs open or close. A small local embedding model (all-MiniLM-L6-v2) provides the vectors, and 5,000 of them can be searched by brute force. The latency figures are targets to be measured in Week 3.

**Score weights (starting values, tuned on validation data):**

| Component | Points | Calculation |
| --- | --- | --- |
| Required skills | 60 | share of required skills matched |
| Preferred skills | 15 | share of preferred skills matched |
| Semantic similarity | 15 | similarity clipped to 0–1 |
| Experience fit | 10 | years against the job’s minimum, capped at 1 |

Current job data has no minimum experience field. Until one is added, every job is treated as open to fresh graduates and gets the full 10 points.

## 2. Canonical skill taxonomy

Skills are lowercased, trimmed and have repeated spaces collapsed, then looked up in a versioned alias file. Unknown skills are kept as written and logged for review.

| Raw spellings | Canonical skill |
| --- | --- |
| Python, Python3 | `python` |
| Vue3, Vue.js, Vue | `vue` |
| Node.js, NodeJS, Node | `nodejs` |
| React, React.js, ReactJS | `react` |
| JavaScript, JS | `javascript` |
| scikit-learn, sklearn | `scikit-learn` |
| Postgres, PostgreSQL | `postgresql` |
| Machine Learning, ML | `machine-learning` |
| AWS, Amazon Web Services | `aws` |
| FastAPI, Fast API | `fastapi` |
| C++, CPP | `c++` |
| Excel, MS Excel | `excel` |

**Mandatory and nice-to-have:** the job posting’s `required_skills` are mandatory and `preferred_skills` are nice-to-have. A skill listed in both counts as required only. A missing mandatory skill lowers the score and is shown to the user, but does not hide the job. MySQL → `sql` and GitHub → `git` are also mapped, as deliberate simplifications that match the synthetic data.

## 3. Explainable API contract

`GET /v1/candidates/{candidate_id}/matches?limit=1`

```json
{
  "candidate_id": "C0001",
  "model_version": "hybrid-v1.0.0",
  "taxonomy_version": "skills-v1",
  "fallback_used": "none",
  "matches": [
    {
      "job_id": "J001",
      "title": "Backend Developer",
      "score": 68,
      "matched_required": ["python", "postgresql"],
      "missing_required": ["docker"],
      "matched_preferred": ["git"],
      "missing_preferred": ["fastapi"],
      "score_breakdown": {
        "required_skills": 40.0,
        "preferred_skills": 7.5,
        "semantic_similarity": 10.8,
        "experience_fit": 10.0
      },
      "upskilling_tip": "Learn Docker: it is the only required skill you are missing for this role."
    }
  ]
}
```

The breakdown adds to 68.3 and `score` is rounded to the nearest whole number. The tip is built from a template, so it cannot invent skills. An unknown candidate returns 404. A profile with no recognised skills returns an empty `matches` list, and the interface asks the user to add skills.

## 4. Anti-leakage, fairness and fallback

**Chronological split** by `applied_at`: January–April for training, May for validation, June for testing. A random split would let the system learn from later applications and then be tested on earlier ones, which makes results look better than real use. Skill weights and any fitted model use January–April only. The main metrics are Recall@100 for Stage 1 and NDCG@10 for Stage 2. The outcomes are synthetic, so these results check the pipeline and do not prove real hiring accuracy.

**Excluded from scoring:** city and city stereotypes, gender, age and date of birth, university name, candidate name and photo. Raw resume text can reveal these, so embeddings are built only from canonical skills and job titles. Years of experience can act as a proxy for age, so it has a small weight and extra years above the minimum earn nothing. City is used only in an offline audit that compares match scores and top-10 results across groups.

**Fallback:** if the embedding model fails to load, the service logs an error and uses TF-IDF similarity from scikit-learn. If that also fails, it scores with skills and experience only, rescaled from 85 points to 100. `fallback_used` reports `tfidf` or `skills_only`, so a degraded result is never hidden.

## Risks and open questions

- Keyword lists miss skills described only in sentences, and sparse profiles will score low.
- The weights are judgement calls until tested, and real use would need consented data and a human review of fairness.
