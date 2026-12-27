import os
import subprocess
import sys

from matcher.data_gen import generate

FILES = ["candidates.jsonl", "jobs.jsonl", "applications.jsonl"]


def run(out, hash_seed):
    """Run the generator in a fresh Python process, as a reviewer would."""
    env = {**os.environ, "PYTHONHASHSEED": hash_seed}
    subprocess.run([sys.executable, "-m", "matcher.data_gen", "--seed", "42",
                    "--out", str(out)], check=True, env=env)


def test_two_runs_are_byte_identical(tmp_path):
    run(tmp_path / "a", "1")
    run(tmp_path / "b", "2")
    for name in FILES:
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()


def test_different_seed_changes_data():
    assert generate(42) != generate(7)


def test_row_counts_and_unique_ids():
    data = generate(42)
    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["applications"]) == 1200
    assert len({c["candidate_id"] for c in data["candidates"]}) == 300
    assert len({j["job_id"] for j in data["jobs"]}) == 60
    assert len({(a["candidate_id"], a["job_id"]) for a in data["applications"]}) == 1200


def test_outcomes_are_valid():
    data = generate(42)
    created = {j["job_id"]: j["created_at"] for j in data["jobs"]}
    ids = {c["candidate_id"] for c in data["candidates"]}
    for a in data["applications"]:
        assert a["candidate_id"] in ids
        assert a["shortlisted"] in (0, 1)
        assert a["applied_at"] >= created[a["job_id"]]
    months = {a["applied_at"][:7] for a in data["applications"]}
    assert months == {f"2026-{m:02d}" for m in range(1, 7)}


def test_data_is_messy():
    candidates = generate(42)["candidates"]
    skills = [s for c in candidates for s in c["raw_skills"]]
    assert any(s != s.strip() for s in skills)
    assert {"nodejs", "node.js"} <= {s.strip().lower() for s in skills}
    assert any(c["years_exp"] == 0 for c in candidates)
    assert any(not c["raw_skills"] for c in candidates)
