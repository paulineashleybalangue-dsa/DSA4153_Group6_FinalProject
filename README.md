# Government Medical Practitioners and Regulated Hospitals across Philippine Regions

**DSA4153 Programming for Data Science – Final Project – Study Group 6**

| Member | Main responsibility |
|---|---|
| Rolando Banjo Alano | Visualization (`src/viz.py`) and workflow runner (`main.py`) |
| Pauline Ashley Balangue | Acquisition and inspection (`src/acquisition.py`, `src/inspections.py`) |
| Mary Belle Cubol | Validation (`src/validation.py`) |
| Meghan Isabelle Espiritu | Analysis (`src/analysis.py`) and NumPy computation (`src/numeric.py`) |
| Coleen Dian Fernandez | Data cleaning (`src/cleaning.py`) |
| Mikaela Stefanie Tilo | Data integration (`src/integration.py`) |

- **Repository:** https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject.git
- **Recorded final commit:** 0db76c7af98c4e780365f063734f2cbb0c4d44b4

---

## 1. Problem and Research Questions

Government medical practitioners and regulated hospitals are not evenly distributed across the 17 regions of the Philippines. Understanding their distribution and changes over time can help provide context for regional healthcare planning and public health policy discussions.

This project uses two Philippine Statistics Authority (PSA) Philippine Statistical Yearbook tables to produce validated, reproducible summaries for **regional health planners, students, and individuals interested in Philippine healthcare resource distribution**.

The project addresses three analytical questions:

| # | Research Question |
|---|---|
| Q1 | How have government medical practitioner counts changed over time? |
| Q2 | How are government medical practitioners distributed across Philippine regions? |
| Q3 | How have regulated hospital counts changed across regions and ownership types? |

The answers, corresponding Python code, tables, and figures are presented in `notebooks/analysis.html`.

## 2. Data Sources and Integration

The project uses two related datasets from the 2025 Philippine Statistical Yearbook published by the Philippine Statistics Authority (PSA).

| Dataset | Description | Coverage | Rows after cleaning |
|---|---|---|---:|
| PSA PSY Table 9.14 | Government doctors, dentists, nurses, and midwives by region | 2013–2023 | 748 |
| PSA PSY Table 9.18 | Regulated hospitals by region and ownership type | 2020–2024 | 255 |

### Data Integration

The two datasets are integrated using the common key `(year, region_key)`.

Because the PSA tables use different regional labels, the project uses `data/reference/region_crosswalk.csv` to standardize regional names before merging.

The integration process includes:

- Checking duplicate integration keys.
- Performing an outer merge.
- Using one-to-one merge validation.
- Identifying matched and unmatched records.
- Checking row-count consistency.
- Verifying that relevant national and regional totals are preserved.

The overlapping period is 2020–2023, covering 17 regions per year, resulting in **68 matched region-year records**.

The complete merge produces 204 records, consisting of 68 matched records, 119 practitioner-only records, and 17 hospital-only records.

The datasets remain separate in their original analytical coverage. The integration provides a common regional-year basis for additional comparison during the overlapping period.

### Raw Data Preservation

The original CSV snapshots are stored in `data/raw/`:

- `T9_14_raw.csv`
- `T9_18_raw.csv`
- `MANIFEST.json`

The raw files are preserved and are not directly modified during processing. Their SHA-256 hashes are recorded in the manifest and checked during acquisition.

Additional information about the data sources, access dates, provenance, usage conditions, cleaning decisions, and quality checks is available in:

- `docs/data_documentation.md`
- `docs/data_dictionary.md`

## 3. Project Folder Structure

The following structure reflects the files included in the submitted project archive.

```text
DSA4153_Group6_FinalProject/
│
├── main.py
├── requirements.txt
├── .gitattributes
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── exceptions.py
│   ├── log_utils.py
│   ├── acquisition.py
│   ├── inspections.py
│   ├── cleaning.py
│   ├── validation.py
│   ├── integration.py
│   ├── numeric.py
│   ├── analysis.py
│   └── viz.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_acquisition.py
│   ├── test_analysis_viz.py
│   ├── test_cleaning.py
│   ├── test_integration.py
│   ├── test_numeric.py
│   ├── test_validation.py
│   └── test_workflow.py
│
├── benchmarks/
│   ├── benchmark.py
│   └── legacy.py
│
├── notebooks/
│   ├── analysis.ipynb
│   └── analysis.html
│
├── data/
│   ├── raw/
│   │   ├── T9_14_raw.csv
│   │   ├── T9_18_raw.csv
│   │   └── MANIFEST.json
│   │
│   └── reference/
│       ├── T9_14_cleaned.csv
│       ├── T9_18_cleaned.csv
│       └── region_crosswalk.csv
│
├── outputs/
│   ├── processed/
│   ├── integrated/
│   ├── reports/
│   ├── figures/
│   ├── logs/
│   ├── performance/
│   ├── test_results/
│   └── run_manifest.json
│
├── docs/
│   ├── assistance_disclosure.md
│   ├── collaboration_log.md
│   ├── data_dictionary.md
│   ├── data_documentation.md
│   ├── debugging_log.md
│   ├── evidence_map.md
│   ├── feedback_response.md
│   ├── peer_reproduction_record.md
│   └── performance_note.md
│
└── reports/
    ├── Technical_Report.pdf
    └── GROUP06_2DSA2_PRESENTATION.pdf
```

### Main Program Modules

| Module | Purpose |
|---|---|
| `main.py` | Executes the complete seven-stage workflow. |
| `acquisition.py` | Loads raw datasets and checks required fields and file hashes. |
| `inspections.py` | Inspects raw data and records initial quality issues. |
| `cleaning.py` | Parses and transforms raw PSA tables into analysis-ready datasets. |
| `validation.py` | Checks schemas, data types, missing values, duplicates, and consistency. |
| `integration.py` | Merges practitioner and hospital datasets using standardized keys. |
| `numeric.py` | Performs NumPy-based numerical computations. |
| `analysis.py` | Generates analytical tables addressing Q1–Q3. |
| `viz.py` | Generates reusable Matplotlib visualizations. |
| `log_utils.py` | Configures workflow logging. |
| `exceptions.py` | Defines project-specific exceptions. |
| `config.py` | Stores project paths and configuration constants. |

## 4. Environment and Dependencies

The project uses Python 3.13 as its documented target environment.

The pinned package dependencies are specified in `requirements.txt`.

| Package | Version |
|---|---|
| Python | 3.13.x |
| NumPy | 2.5.3 |
| pandas | 3.0.5 |
| Matplotlib | 3.11.2 |
| seaborn | 0.13.2 |
| pytest | 9.1.1 |
| nbconvert | 7.18.0 |
| nbclient | 0.11.0 |
| nbformat | 5.11.1 |
| ipykernel | 7.4.0 |

The pinned dependencies were installed and tested in a fresh Python 3.13.18 environment on Linux. The fresh-environment verification is documented in `outputs/test_results/fresh_env_check.log`.

The separate peer reproduction record documents a successful run using Python 3.14.6 on Windows 11. This is an additional reproduction result, not the project's documented target Python version.

No API keys, passwords, or external service credentials are required. The included raw data snapshots allow the workflow to run without downloading the original datasets again.

## 5. Setup, Execution, and Testing

Follow these instructions to reproduce the project from a fresh repository clone.

### A. Clone the Repository

**Windows PowerShell**

```powershell
git clone https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject.git

cd DSA4153_Group6_FinalProject

git checkout final-submission
```

**macOS / Linux**

```bash
git clone https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject.git

cd DSA4153_Group6_FinalProject

git checkout final-submission
```

### B. Create a Virtual Environment

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv

.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3.13 -m venv .venv

source .venv/bin/activate
```

### C. Install Dependencies

```bash
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

### D. Execute the Complete Workflow

```bash
python main.py
```

The program automatically executes the following stages:

1. Data acquisition.
2. Raw data inspection.
3. Data cleaning and transformation.
4. Data validation.
5. Dataset integration.
6. Numerical analysis and summary generation.
7. Data visualization.

**Expected successful completion:**

```text
Validation status: PASS

WORKFLOW COMPLETED SUCCESSFULLY - 10 tables, 7 figures
```

The program should exit with code `0`.

### E. Run Automated Tests

```bash
python -m pytest -v
```

For a saved test summary and JUnit XML report:

```bash
python -m pytest -v --junitxml=outputs/test_results/junit.xml > outputs/test_results/pytest_summary.txt
```

**Expected result:**

```text
65 passed
```

The automated test suite includes normal, edge-case, and invalid-input tests covering acquisition, cleaning, validation, integration, numerical computations, analysis, visualization, and the complete workflow.

### F. Run the Performance Benchmark

```bash
python -m benchmarks.benchmark
```

The benchmark compares selected original and revised implementations using `time.perf_counter()`, multiple input sizes, and repeated measurements.

Results are saved in:

```text
outputs/performance/
```

### G. Re-execute and Export the Notebook (Optional)

To execute the notebook:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/analysis.ipynb
```

To export it to HTML:

```bash
python -m jupyter nbconvert --to html notebooks/analysis.ipynb
```

The existing executed notebook and HTML export are already included in the repository.

### H. Verify Reproduction

After running the workflow, execute:

```bash
git status --short outputs/processed outputs/integrated outputs/reports
```

The tracked CSV outputs should show no modifications when the regenerated results match the committed results.

Generated logs, PNG files, and the run manifest may change because of timestamps, environment information, or rendering differences.

For the independent group-member reproduction procedure, refer to `docs/peer_reproduction_record.md`.

## 6. Results and Output Locations

The complete workflow generates 10 analytical tables and 7 figures.

### Processed Data

Location: `outputs/processed/`

| File | Description |
|---|---|
| `practitioners_long.csv` | Cleaned government medical practitioner records. |
| `hospitals_long.csv` | Cleaned hospital records by region, year, and ownership. |
| `hospitals_national.csv` | National hospital totals. |
| `cleaning_quality_report.csv` | Before-and-after data quality evidence. |

### Integrated Data

Location: `outputs/integrated/`

| File | Description |
|---|---|
| `integrated_region_year.csv` | Matched practitioner and hospital records. |
| `merge_all_rows.csv` | Complete outer-merge results. |
| `unmatched_records.csv` | Records without a matching counterpart. |
| `integration_checks.csv` | Integration and consistency checks. |

### Analytical Results

Location: `outputs/reports/`

| File | Research Question |
|---|---|
| `q1_national_trend.csv` | Q1 – National practitioner trends. |
| `q1_anomalies_per_year.csv` | Q1 – Flagged annual changes. |
| `q1_regional_anomalies.csv` | Q1 – Regional practitioner anomalies. |
| `q2_concentration_gini.csv` | Q2 – Regional concentration. |
| `q2_regional_growth_2020_2023.csv` | Q2 – Regional growth. |
| `q2_regional_shares.csv` | Q2 – Regional distribution and shares. |
| `q2_workforce_per_gov_hospital.csv` | Q2 – Practitioner-to-government-hospital comparison. |
| `q3_hospital_regional_change.csv` | Q3 – Regional hospital changes. |
| `q3_hospital_sector_change.csv` | Q3 – Changes by hospital ownership. |
| `q3_hospital_sector_trend.csv` | Q3 – Hospital trends by sector. |

Additional validation and reference comparison reports are also saved in this directory.

### Visualizations

Location: `outputs/figures/`

| Figure | Description |
|---|---|
| `fig01_q1_national_practitioner_trend.png` | National practitioner trends. |
| `fig02_q1_flagged_changes_per_year.png` | Flagged practitioner changes per year. |
| `fig03_q2_regional_practitioner_heatmap.png` | Regional practitioner distribution. |
| `fig04_q2_concentration_gini.png` | Regional concentration measured using the Gini coefficient. |
| `fig05_q2_workforce_per_gov_hospital.png` | Practitioners per government hospital. |
| `fig06_q3_hospitals_by_sector.png` | Hospital trends by ownership sector. |
| `fig07_q3_regional_hospitals_by_sector.png` | Regional hospital distribution by ownership. |

### Logs, Performance, and Test Evidence

| Location | Contents |
|---|---|
| `outputs/logs/` | Workflow and notebook logs. |
| `outputs/performance/` | Benchmark results and environment information. |
| `outputs/test_results/` | Saved pytest results, JUnit XML, and fresh-environment verification. |
| `outputs/run_manifest.json` | Execution environment, raw-data hashes, row counts, and integration summary. |

## 7. Limitations

The findings should be interpreted within the limitations of the original datasets and the project's analytical scope.

1. **Different coverage periods:** Table 9.14 covers 2013–2023, while Table 9.18 covers 2020–2024. Their combined regional analysis is therefore limited to 2020–2023.

2. **Reporting changes:** Table 9.14 contains a reporting break between 2019 and 2020. Changes exceeding 50% occur in 20 of the 68 regional practitioner series. These changes may reflect differences in reporting coverage rather than actual hiring or workforce reductions.

3. **No population or healthcare demand measures:** The datasets do not include regional population, hospital bed capacity, facility utilization, or disease burden. Therefore, the analysis describes resource distribution and does not establish whether healthcare resources are adequate.

4. **Government practitioner coverage:** The practitioner dataset includes government medical personnel from regional offices and Local Government Units (LGUs), including personnel who may not work directly in hospitals. Therefore, the calculated number of practitioners per government hospital should not be interpreted as an actual hospital staffing ratio.

5. **Caraga 2013 reporting:** All four practitioner categories for Caraga are printed as zero in the original table. The project treats this region-year as not reported rather than as an actual zero workforce count. The original printed values are preserved for source-total validation.

6. **Descriptive analysis:** The project identifies patterns and differences but does not establish causal relationships between practitioner distribution, hospital ownership, and healthcare outcomes.

## 8. Documentation and Supporting Evidence

The following documents provide additional information about the project.

| File | Purpose |
|---|---|
| `docs/data_documentation.md` | Data sources, source URLs, access dates, provenance, usage conditions, and data quality documentation. |
| `docs/data_dictionary.md` | Descriptions, data types, and meanings of input, processed, and integrated dataset columns. |
| `docs/debugging_log.md` | Documented defects, their causes, corrections, and verification. |
| `docs/performance_note.md` | Benchmark methodology, results, comparison, and optimization discussion. |
| `docs/peer_reproduction_record.md` | Independent reproduction procedure and recorded results. |
| `docs/evidence_map.md` | Mapping of project requirements to implementation and supporting evidence. |
| `docs/feedback_response.md` | Summary of how the instructor's previous feedback was addressed. |
| `docs/collaboration_log.md` | Recorded member responsibilities, contributions, reviews, and pull requests. |
| `docs/assistance_disclosure.md` | External resources, AI assistance, and verification activities. |

The following final deliverables are included in `reports/`:

- `Technical_Report.pdf` – Complete technical report.
- `GROUP06_2DSA2_PRESENTATION.pdf` – Study Group 6 presentation slides.

**Collaboration documentation note:** The submitted archive currently contains `docs/collaboration_log.md`, but separate responsibility matrix and individual contribution statements are not yet included. The collaboration log also contains representative commit-hash placeholders that must be completed. These records should be finalized and added before submission to satisfy the collaboration requirements.

---

## 9. Reproducibility and Final Submission

The project uses Git for version control and preserves the original PSA data files to support reproducible execution.

The recorded final commit is:

`89d58a68dc1c86697fb5e8d08740383665929c6f`

The final submission should use the `final-submission` tag and contain the same project files as the recorded commit.

Before submitting, verify the following:

- The instructor has access to the GitHub repository.
- The final tag points to the recorded final commit.
- The ZIP archive matches the recorded commit.
- All Python dependencies are specified in `requirements.txt`.
- The workflow executes successfully using `python main.py`.
- All automated tests pass using `python -m pytest`.
- The notebook and HTML export are included.
- The technical report and presentation PDFs are included.
- Data documentation and generated results are included.
- Collaboration records and individual contribution statements are complete.
- Assistance disclosure is included.
- No virtual environments, credentials, caches, or unrelated files are included.

**Final archive filename:**

`DSA4153_Group6_FinalProject.zip`

**Project:** Unequal Care – A Comprehensive Regional Analysis of the Distribution and Trends of Government Medical Personnel and Public and Private Hospital Infrastructure Across the Philippines.

**Study Group:** DSA4153 Group 6