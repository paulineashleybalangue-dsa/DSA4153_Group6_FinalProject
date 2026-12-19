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
| Reproduced by | **[FILL IN]** |
| Date and time | **[FILL IN]** |
| Computer / OS | **[FILL IN: e.g. Windows 11, 64-bit]** |
| Python version (`python --version`) | **[FILL IN]** |
| Commit (`git rev-parse HEAD`) | **[FILL IN]** |
| `pip install` succeeded? | **[FILL IN]** |
| `main.py` exit code and last log line | **[FILL IN]** |
| pytest result (e.g. "65 passed") | **[FILL IN]** |
| CSV outputs identical (step 6)? | **[FILL IN]** |
| Problems met and how they were solved | **[FILL IN]** |

## Pre-submission check (not a substitute for the member record)

During the revision the workflow was also run in a brand-new virtual environment created from
`requirements.txt` only, on Linux with Python 3.13; see `outputs/test_results/fresh_env_check.log`.
