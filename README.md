# Resume Matcher AI

## Project Overview

Resume Matcher AI is a project designed to help match job candidates with suitable job opportunities based on their skills and experience.

This project uses synthetic data to prepare and test the resume matching system without using real personal information.

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       └── data_gen.py
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── requirements.txt
├── .env.example
└── README.md
```

## Requirements

- Python 3.10 or higher
- pip

## Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/Areeba335/resume-matcher-ai.git
cd resume-matcher-ai
```

### Step 2: Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

## Generate Synthetic Data

Run the following command:

```bash
python -m src.matcher.data_gen --seed 42
```

The generator creates three JSONL files:

- candidates.jsonl – 300 synthetic candidates
- jobs.jsonl – 60 job postings
- outcomes.jsonl – 1,200 application outcomes

Generated files are saved in:

```text
data/synthetic/
```

## Run Tests

Execute:

```bash
pytest -q
```

The tests check that:

- Two runs with the same seed produce identical files.
- The generated datasets contain the expected number of records.

## Reproducibility

The project uses a fixed random seed (42) to ensure that the same synthetic datasets can be generated again.

## License

For educational and internship project purposes.
