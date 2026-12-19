# Assistance Disclosure

## External Code and Resources

| Resource | Used for | Where |
|---|---|---|
| Philippine Statistics Authority, *Philippine Statistical Yearbook*, Tables 9.14 and 9.18 (DOH data) | Input data | `data/raw/` |
| pandas, NumPy, Matplotlib, seaborn, pytest documentation | API references and understanding library functions | Throughout the project |
| Gini coefficient (sorted-values formula) — standard statistical definition | Understanding and implementing the Gini coefficient | `src/numeric.py`, `tests/test_numeric.py` |

## AI and Writing Assistance

| Item | Details |
|---|---|
| Tools used | ChatGPT (OpenAI), Claude (Anthropic), and Gemini (Google) |
| Purpose | Assistance with code development, debugging, improving code structures, understanding programming concepts, and guidance on Python commands and project workflows |
| Grammarly | Assistance with grammar, spelling, sentence structure, and proofreading of the technical report and other written documentation |
| Date(s) | During project development and revision, including December 2026 |
| Affected work | `main.py`, `src/` modules, `tests/`, `benchmarks/`, `notebooks/analysis.ipynb`, `README.md`, `docs/*.md`, and `report/Technical_Report` |
| Not AI-generated | Original PSA data downloads and the original graded code that served as the starting point for the revisions |

## Course Policy and Permission

The project brief states that it "grants no additional AI permission" and that students must understand all submitted code.

The group discloses its use of ChatGPT, Claude, Gemini, and Grammarly as supporting tools during development, revision, and documentation. No additional instructor authorization is claimed.

The group acknowledges its responsibility to understand, review, and explain the submitted code and written work in accordance with the applicable course and institutional policies.

## How the Group Verified the Work

The group used the following methods to check the revised project:

- **Code inspection:** Reviewing the source code, functions, and project structure.
- **Program execution:** Running the main program using `python main.py`.
- **Automated testing:** Running the test suite using `python -m pytest`.
- **Regression testing:** Checking corrections to the Caraga 2013 reporting issue and regional integration problem.
- **Data validation:** Comparing processed results with the original PSA datasets and checking regional and national totals.
- **Notebook verification:** Checking notebook execution and generated analysis outputs.
- **Documentation review:** Checking the README, technical report, figures, tables, and other supporting documents against the generated outputs.

Individual member-by-member verification activities were not separately recorded. Each member remains responsible for understanding and being able to explain the project components they worked on.

## Responsibility Statement

The group acknowledges responsibility for the final submitted project, including its source code, data processing, validation, analysis, visualizations, testing, and documentation.

All external tools and resources used during development and revision are disclosed above. The group remains responsible for checking the correctness and functionality of the submitted work.