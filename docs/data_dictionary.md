# Data dictionary

Types: `int` = whole number (pandas `int64` / nullable `Int64`), `float`, `str`, `bool`.
"Missing allowed" means the column may hold `NaN`/`<NA>` and why.

## Inputs

### `data/raw/T9_14_raw.csv` (raw, print layout - read as text)
| Part | Description |
|---|---|
| Row 1 | Title, must contain `TABLE 9.14` |
| Row 4 | Region header: `NCR a, CAR, I b, II b, III b, IV-A, MIMA-ROPA, V b, VI, VII, VIII b, IX b, X, XI, XII b, Caraga, BARMM` (columns 4-20) |
| Year rows | First cell is a 4-digit year, other cells blank |
| Category rows | `Doctors`, `Dentists`, `Nurses`, `Midwives`; column 2 = national total (`Philippines`); columns 4-20 = regions; numbers may use `,` separators |

### `data/raw/T9_18_raw.csv` (raw, print layout - read as text)
| Part | Description |
|---|---|
| Row 1 | Title, must contain `TABLE 9.18` |
| Row 3 | `Regions`, then year labels (`2020 a`, `2021 b`, `2022 c`, `2023`, `2024`), each spanning 3 columns |
| Row 4 | `Total`, `Govern-\nment`, `Private` repeated per year |
| `Total Number of Hospitals` row | national totals |
| 17 region rows | hospital counts |

### `data/reference/region_crosswalk.csv`
| Column | Type | Description |
|---|---|---|
| `region_key` | str | Join key used by every table (e.g. `NCR`, `R04A`, `CARAGA`) |
| `region_name` | str | Readable name used in tables and figures |
| `sort_order` | int | Standard PSA region order, 1-17 |
| `island_group` | str | Luzon, Visayas or Mindanao |
| `practitioner_label` | str | Region label as printed in Table 9.14 |
| `hospital_label` | str | Region label as printed in Table 9.18 (whitespace normalised) |

## Cleaned tables (`outputs/processed/`)

### `practitioners_long.csv` - one row per year x category x region (748 rows)
| Column | Type | Missing allowed | Description |
|---|---|---|---|
| `year` | int | no | 2013-2023 |
| `category` | str | no | Doctors, Dentists, Nurses, Midwives |
| `region_key` | str | no | see crosswalk |
| `count_raw` | int | no | Count exactly as printed (persons) |
| `national_total` | int | no | Printed national total for the year and category |
| `reported` | bool | no | False when every category of the region-year is printed as 0 |
| `count` | int | yes - when `reported` is False | Count used in analysis (persons) |

### `hospitals_long.csv` - one row per year x sector x region (255 rows)
| Column | Type | Missing allowed | Description |
|---|---|---|---|
| `year` | int | no | 2020-2024 |
| `sector` | str | no | Total, Government, Private |
| `region_key` | str | no | see crosswalk |
| `count` | int | no | Regulated hospitals |

### `hospitals_national.csv` (15 rows)
`year`, `sector`, `national_count` - the "Total Number of Hospitals" row, used to check regional sums.

### `cleaning_quality_report.csv`
`dataset`, `quality_measure`, `before_raw`, `after_cleaning` - before-and-after evidence.

## Integrated tables (`outputs/integrated/`)

### `integrated_region_year.csv` - matched rows only, 2020-2023 x 17 regions (68 rows)
| Column | Type | Description |
|---|---|---|
| `year`, `region_key` | int, str | join key |
| `doctors`, `dentists`, `nurses`, `midwives` | int | government practitioners by category (persons) |
| `total_practitioners` | int | sum of the four categories; missing if the region-year was not reported |
| `hospitals_total`, `hospitals_government`, `hospitals_private` | int | regulated hospitals |
| `region_name`, `island_group`, `sort_order` | str, str, int | from crosswalk |
| `practitioners_per_gov_hospital` | float | `total_practitioners / hospitals_government` (persons per hospital, 1 dp) |
| `doctors_per_gov_hospital`, `nurses_per_gov_hospital` | float | same, per category (2 dp) |
| `private_share_of_hospitals_pct` | float | `100 * hospitals_private / hospitals_total` |

### `merge_all_rows.csv` (204 rows)
All columns above (no ratios) plus `_merge` = `both`, `left_only` (practitioners only), `right_only` (hospitals only).

### `unmatched_records.csv` (136 rows)
`year`, `region_key`, `region_name`, `_merge` for every row without a partner.

### `integration_checks.csv`
`check`, `value` - row counts, unmatched years, cardinality and total-preservation checks.

## Result tables (`outputs/reports/`)

| File | Question | Columns |
|---|---|---|
| `q1_national_trend.csv` | Q1 | `year, category, national_total, yoy_change_pct, large_change_flag` |
| `q1_regional_anomalies.csv` | Q1 | `year, category, region_key, previous, current, change_pct, region_name` (changes > 50%) |
| `q1_anomalies_per_year.csv` | Q1 | `year, flagged_changes` |
| `q2_regional_shares.csv` | Q2 | `region_key, region_name, island_group, <category>_share_pct, all_practitioners_share_pct` (2023, % of national) |
| `q2_concentration_gini.csv` | Q2 | `year` + Gini coefficient per category (0-1) |
| `q2_regional_growth_2020_2023.csv` | Q2 | `region_key, region_name, total_2020, total_2023, annual_growth_pct` |
| `q2_workforce_per_gov_hospital.csv` | Q2 | ranked 2023 ratios by region |
| `q3_hospital_sector_trend.csv` | Q3 | `year, Government, Private, Total, private_share_pct` |
| `q3_hospital_sector_change.csv` | Q3 | `sector, first_year, first_count, last_year, last_count, absolute_change, percent_change` |
| `q3_hospital_regional_change.csv` | Q3 | per region: government/private 2020 and 2024, change, private share 2024 |
| `validation_checks.csv` | - | `dataset, check, passed, critical, detail` |
| `practitioner_total_checks.csv` | - | `year, category, regional_sum, national_total, difference, matches` |
| `hospital_sector_checks.csv` | - | `year, region_key, Government, Private, Total, difference, matches` |
| `hospital_national_checks.csv` | - | `year, sector, regional_sum, national_count, difference, matches` |
| `reference_differences.csv` | - | cells that differ from the reference files (empty when all agree) |
