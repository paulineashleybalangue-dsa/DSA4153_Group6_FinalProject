# Peer reproduction record

The brief requires **another member** to reproduce the results from a fresh setup and record the outcome.
This must be done by a member who did not write `main.py`, on their own computer, after the final tag is pushed.

## Steps (copy exactly from README section 5)

1. Fresh clone into a new folder (not your working copy).
2. `git checkout final-submission`
3. New virtual environment with Python 3.13; `python -m pip install -r requirements.txt`
4. `python main.py`
5. `python -m pytest`
6. `git status --short outputs/processed outputs/integrated outputs/reports` (should list nothing)
7. Open `notebooks/analysis.html` and compare two numbers with `outputs/reports` (e.g. 2023 total
   practitioners 47,741; 68 matched rows).

## Record

| Item | Value |
|---|---|
| Reproduced by | Meghan Isabelle Espiritu |
| Date and time | 10:52PM , December 19, 2026 |
| Computer / OS | Windows 11 | 64-bit
| Python version (`python --version`) | 3.14.6 |
| Commit (`git rev-parse HEAD`) | 89d58a68dc1c86697fb5e8d08740383665929c6f |
| `pip install` succeeded? | yes |
| `main.py` exit code and last log line | 0 |
| pytest result | 65 passed in 25.89s |
| CSV outputs identical (step 6)? | yes |
| Problems met and how they were solved | none, all steps completed successfully |

## Pre-submission check (not a substitute for the member record)

During the revision the workflow was also run in a brand-new virtual environment created from
`requirements.txt` only, on Linux with Python 3.13; see `outputs/test_results/fresh_env_check.log`.
