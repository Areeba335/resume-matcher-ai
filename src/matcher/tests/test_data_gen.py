
from src.matcher.data_gen import generate_dataset


def test_same_seed_produces_identical_data(tmp_path):
    # Create two separate folders for generated data
    first_run = tmp_path / "first"
    second_run = tmp_path / "second"

    # Generate datasets using the same seed
    generate_dataset(seed=42, output_dir=first_run)
    generate_dataset(seed=42, output_dir=second_run)

    # Check that all generated files are identical
    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "outcomes.jsonl"
    ]

    for filename in filenames:
        first_file = (first_run / filename).read_bytes()
        second_file = (second_run / filename).read_bytes()

        assert first_file == second_file


def test_dataset_record_counts(tmp_path):
    # Generate the datasets
    generate_dataset(seed=42, output_dir=tmp_path)

    # Check the number of records in each file
    expected_counts = {
        "candidates.jsonl": 300,
        "jobs.jsonl": 60,
        "outcomes.jsonl": 1200
    }

    for filename, expected in expected_counts.items():
        file_path = tmp_path / filename

        with open(file_path, encoding="utf-8") as file:
            records = file.readlines()

        assert len(records) == expected
