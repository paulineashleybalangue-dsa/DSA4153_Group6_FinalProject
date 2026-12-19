## 1. Pauline Ashley Balangue

**Task:** Data Acquisition and Raw Dataset Inspection

**Function/Method:** `inspect_raw_datasets()` and acquisition functions in `acquisition.py` — handles raw dataset inspection, source validation, and acquisition of the original PSA datasets.

**Representative commit:** 6fa8a10e9a7c42ca2a72a48cc73cbbd83a82ab06

**Reviewed by:** Coleen Dian Fernandez

**Pull Request:** [#1 — Implement Data Acquisition and Raw Dataset Inspection](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/1)

---

## 2. Mary Belle Cubol

**Task:** Dataset Validation Pipeline

**Function/Method:** `validate()` — performs structural, schema, aggregation, consistency, and reference-file checks for the cleaned T9_14 and T9_18 datasets. Generates validation reports and consistency-check CSV files.

**Representative commit:** c851640111274b8789ae52a16f6341115e5721ef

**Reviewed by:** Mikaela Stefanie Tilo

**Pull Request:** [#3 — Dataset Validation Pipeline for T9_14 and T9_18](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/3)

---

## 3. Rolando Banjo Alano

**Task:** Visualization Development and Workflow Execution

**Function/Method:** Visualization functions in `viz.py`, `main.py`, and workflow tests in `tests/test_workflow.py` — develops the eight visualizations, integrates the visualization module into the main workflow, and updates automated tests and documentation.

**Representative commit:** 
27097f8f69b56e1a7797a13d8e4942eb689a04b1
029f71faa0609dc05bd66cb840cd4e09831ba5f9

**Reviewed by:** Pauline Ashley Balangue

**Pull Requests:**
- [#6 — Visualization and Workflow Execution Implementation](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/6)
- [#7 — Expand Visualizations to Eight Graphs and Update Project Documentation](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/7)

---

## 4. Mikaela Stefanie Tilo

**Task:** Data Integration

**Function/Method:** `integrate()` — processes and summarizes the annual practitioner and hospital datasets into separate CSV files and generates an integrated data catalog containing dataset metadata.

**Representative commit:** b036020f1b2110e55aa6cc1b6bd80ebb9adb4118

**Reviewed by:** Meghan Isabelle Espiritu

**Pull Request:** [#4 — Data Integration](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/4)

---

## 5. Meghan Isabelle Espiritu

**Task:** Data Analysis

**Function/Method:** `run_analysis()` — calculates descriptive statistics for medical practitioners and hospitals, including annual totals, regional means and medians, hospital sector comparisons, and changes from 2020 to 2024.

**Representative commit:** c45a4ee00e07d2e213649c7b3d3b8c863a1506f8

**Reviewed by:** Rolando Banjo Alano

**Pull Request:** [#5 — Data Analysis](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/5)

---

## 6. Coleen Dian Fernandez

**Task:** Data Cleaning and Raw-to-Clean Pipeline Development

**Function/Method:** Dataset parsing functions and `clean_raw_datasets()` — processes the raw PSA T9_14 and T9_18 datasets, converts them into clean analysis-ready formats, and exports the cleaned long and wide CSV files.

**Representative commit:** 3f1551ee5fc1ea56d20be77a1841e3706c274255

**Reviewed by:** Mary Belle Cubol

**Pull Request:** [#2 — Add raw-to-clean pipeline for practitioner and hospital datasets](https://github.com/paulineashleybalangue-dsa/DSA4153_Group6_FinalProject/pull/2)