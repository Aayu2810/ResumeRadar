# ResumeRadar

Multi-pattern skill extraction and candidate ranking using the Aho-Corasick automaton,
with a comparison of the Naive, Rabin-Karp, finite-automaton and KMP string matching algorithms.
Course: Advanced Algorithms (CS355TBB), RVCE.

## Setup
    pip install -r requirements.txt

## Run the website
    python app.py
Open http://127.0.0.1:5000 and click "Load demo".

## Run the tests (14 cases)
    python -m pytest -q tests

## Run all experiments of the report
    python evaluate.py            # full run, takes a few minutes
    python evaluate.py --quick    # small sizes, about 20 seconds
This writes results.json and the figures/ folder. Copy the numbers into the report tables from results.json.

## Figures and Table 7
    python make_figures.py        # Figure 1, Figure 2 (needs Graphviz) and the Table 7 trace
evaluate.py draws Figures 4 to 7, 9 and 10 into figures/.

## Files
| File | Purpose |
| --- | --- |
| algos.py | naive, Rabin-Karp, KMP, finite automaton, Aho-Corasick, normaliser |
| skills.py | 328 skills, 404 patterns in 12 categories |
| matcher.py | engine registry, longest-match filter, scoring, analysis |
| app.py | Flask REST API (/api/analyze, /api/compare, /api/skills) |
| templates/index.html | recruiter web page |
| make_figures.py | Graphviz Figures 1 and 2, Table 7 trace |
| gen.py | synthetic resumes and job descriptions with ground truth |
| evaluate.py | experiments, writes results.json |
| tests/test_resumeradar.py | pytest suite |
