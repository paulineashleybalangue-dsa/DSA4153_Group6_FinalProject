# DSA4153 Group 6 Final Project
## Philippine Healthcare Infrastructure and Medical Personnel Analysis

### Project Overview

This project examines the distribution of medical practitioners and regulated hospitals across the regions of the Philippines using government-provided datasets.

It processes two datasets:
- **Table 9.14:** Medical practitioners by category and region.
- **Table 9.18:** Regulated hospitals by region and ownership type.

The project applies a structured data workflow involving data acquisition, inspection, cleaning, validation, integration, analysis, and visualization. Its objective is to organize the available data into analysis-ready formats and present relevant patterns and comparisons across years and regions.

### Dataset Coverage

| Dataset | Coverage | Information |
|---|---|---|
| Medical Practitioners | 2013–2023 | Doctors, dentists, nurses, and midwives across 17 regions |
| Regulated Hospitals | 2020–2024 | Total, government, and private hospitals across 17 regions |

The original raw CSV files are retained in `data/raw/`. The cleaned reference files in `data/cleaned/` are used for comparison during validation.

### Project Workflow

The project is executed through `main.py`, which connects the different modules in the `src/` directory.

1. **Data Acquisition** – Copies the required raw datasets into the project outputs directory.
2. **Data Inspection** – Examines the datasets' dimensions, empty cells, and basic contents.
3. **Data Cleaning** – Parses and transforms the original datasets into normalized, analysis-ready formats.
4. **Data Validation** – Checks missing values, negative counts, regional coverage, year coverage, national totals, hospital ownership totals, and differences against cleaned reference files.
5. **Data Integration** – Produces annual summaries and a data catalog while preserving the separate measures and year coverage of each dataset.
6. **Data Analysis** – Generates annual statistics, regional hospital summaries, and hospital sector changes.
7. **Data Visualization** – Produces graphs illustrating practitioner trends, hospital sector comparisons, regional hospital distribution, and percentage changes.

### Project Structure

```text
DSA4153_Group6_FinalProject/
│
├── data/
│   ├── raw/
│   │   ├── T9_14_raw.csv
│   │   └── T9_18_raw.csv
│   │
│   └── cleaned/
│       ├── T9_14_cleaned.csv
│       ├── T9_18_cleaned.csv
│       ├── medical_practitioners_long.csv
│       ├── medical_practitioners_wide.csv
│       ├── regulated_hospitals_long.csv
│       └── regulated_hospitals_wide.csv
│
├── src/
│   ├── acquisition.py
│   ├── inspections.py
│   ├── cleaning.py
│   ├── validation.py
│   ├── integration.py
│   ├── analysis.py
│   └── viz.py
│
├── outputs/
│   ├── acquired_raw/
│   ├── integrated/
│   ├── reports/
│   └── visualizations/
│
├── main.py
├── requirements.txt
└── README.md
```

### Requirements

The project uses Python and the following libraries:

- pandas
- matplotlib

Install the required dependencies using:

```bash
pip install -r requirements.txt
```

### How to Run the Project

1. Clone the project repository.
2. Open the project directory in your terminal or VS Code.
3. Install the required dependencies.
4. Execute the main workflow:

```bash
python main.py
```

The script automatically runs all seven stages of the workflow and generates the corresponding output files.

### Generated Outputs

**Integrated Data (`outputs/integrated/`)**
- `practitioner_annual_summary.csv`
- `hospital_annual_summary.csv`
- `integrated_data_catalog.csv`

**Analysis Reports (`outputs/reports/`)**
- `validation_report.txt`
- `practitioner_total_checks.csv`
- `hospital_type_checks.csv`
- `practitioner_year_category_statistics.csv`
- `hospital_sector_annual_statistics.csv`
- `hospital_regional_statistics.csv`
- `hospital_sector_change_2020_2024.csv`

**Visualizations (`outputs/visualizations/`)**
- `practitioner_trends.png`
- `hospital_sector_comparison.png`
- `regional_hospital_distribution.png`
- `hospital_sector_change.png`

### Validation and Execution

The workflow generates a validation report before proceeding to integration and analysis. If validation returns a status other than `PASS`, the workflow stops and prompts the user to review the validation report.

After successful validation, the project generates its integrated datasets, analysis reports, and visualizations.

### Data Limitations

The datasets cover different time periods and represent different measures. Medical practitioner counts cover 2013–2023, while regulated hospital counts cover 2020–2024. Therefore, the two datasets are analyzed separately rather than combined into a single measure.

The project reports the values provided by the original source files. Differences in reported figures across years should be interpreted cautiously because the available datasets do not independently establish whether changes reflect actual changes in healthcare resources or differences in reporting and data coverage.

The analysis describes the available healthcare workforce and hospital distribution data. It does not directly measure healthcare service quality, patient outcomes, or the adequacy of healthcare capacity relative to disease burden.

## Group Contributions

| Member | Assigned Responsibility | Contributions |
|---|---|---|
| Balangue | Data Acquisition and Inspection | Acquired the source datasets and conducted initial data inspection. |
| Fernandez | Data Cleaning | Cleaned and standardized the raw datasets into structured formats. |
| Cubol | Data Validation | Implemented validation checks to assess data consistency, completeness, and accuracy. |
| Tilo | Data Integration | Integrated the processed datasets and prepared consolidated data outputs. |
| Espiritu | Data Analysis | Conducted statistical analysis and generated analytical summaries. |
| Alano | Visualization and Execution | Developed the visualization module, implemented the main workflow, generated visualizations, and tested the complete project execution. |

### Group 6

**DSA4153 – Group 6**

Final Project