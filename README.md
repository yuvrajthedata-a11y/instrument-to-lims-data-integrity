# QC data integrity and enterprise analytics

How can a transfer succeed while the result is wrong? And how can a dashboard show 90 active records when two requested results never arrived?

This portfolio follows laboratory results through two equally weighted workstreams. All samples, instrument exports and quality records are synthetic. **LabPAS** is the project label for the instrument integration layer, also called the lab bus in the technical notes. CSV files simulate its output. The code does not connect to a live instrument, LabPAS or LabWare.

| Project scope | What I verify | Where to begin |
|---|---|---|
| **50% Instrument-to-LIMS integration through LabPAS** | Method rules, parser behavior, field mapping, result versions and daily reconciliation | [Mapping specifications](part1_scientific_content_and_verification/1_mapping_specifications/) and [interface tests](part1_scientific_content_and_verification/3_interface_test_cases/) |
| **50% Enterprise ELT, stewardship, statistics and Power BI** | Fivetran column selection, Snowflake models, dbt tests, statistical signals and reporting decisions | [Warehouse walkthrough](part2_elt_warehouse/) and [Power BI measures](part2_elt_warehouse/powerbi/report_design.md) |

[Technical presentation and evidence](presentation/) · [Investigation log](docs/06_triage_and_investigation_log.md) · [Review by Exception](docs/08_control_limits_and_rbe.md)

```mermaid
flowchart TD
 A[Empower SEC-HPLC] --> D[LabPAS integration layer]
 B[SoftMax Pro potency] --> D
 C[QX Manager ddPCR] --> D
 D --> E[LabWare LIMS]
 E --> F[QC reconciliation against exports and worklist]
 E --> G[Fivetran]
 H[Benchling and Veeva] --> G
 G --> I[Snowflake Bronze raw data]
 I --> J[Silver facts and dimensions]
 J --> K[Gold views and dbt checks]
 K --> L[Power BI reporting]
 F --> L
```

## My role in the workflow

I began in QC data analysis, working on field mapping and LabWare verification for cell-based assays, SEC-HPLC and ELISA. In mid-2025, I represented LIMS as a data steward on a greenfield Snowflake warehouse initiative. I helped engineers scope Fivetran columns and explained how laboratory rules should carry into reporting.

The enterprise team built Bronze and Silver. I contributed curated Gold views, dbt checks for method-specific precision and nullability, and Power BI reports for QC management. The examples here reconstruct those responsibilities with synthetic records. The runnable instrument examples cover SEC, potency and ddPCR. ELISA is part of my professional background.

## 1. Instrument verification

The [scientific rules](docs/03_scientific_rules_and_mapping.md) define which results belong in LIMS. A [Python reference calculator](part1_scientific_content_and_verification/2_reference_calculator/expected_results.py) calculates expected results from the original exports. QC compares those with simulated interface outputs. Lab Informatics and IT/OT own platform administration.

- **Interface qualification.** Two of 12 cases initially failed. A 2.25% mean became 2.2% instead of 2.3%, and a below-LOQ result became a number. All 12 checks passed on the corrected extract. [Test evidence](part1_scientific_content_and_verification/3_interface_test_cases/test_execution_report_run1.csv)
- **Daily monitoring.** Eight of 92 reconciliation rows flagged three issues. One mistyped ID accounts for four rows. Two stale result versions and two duplicate postings account for the rest. [Exception rows](part1_scientific_content_and_verification/4_production_verification/output/reconciliation_exceptions.csv)
- **Corrective action.** The second extract resolves the duplicate and stale records. The sample identity discrepancy remains open. [Before and after](docs/06_triage_and_investigation_log.md)

![Synthetic interface verification results](docs/images/test_execution_summary.png)

## 2. Enterprise ELT and reporting

The [Silver models](part2_elt_warehouse/dbt/models/silver/) preserve every active result. The [Gold view](part2_elt_warehouse/dbt/models/gold/qc_reporting.sql) starts from requested tests and leaves ambiguous values blank. Counting active rows alone would conceal the missing tests.

| Metric | Initial extract | Corrected extract |
|---|---:|---:|
| Requested sample and test pairs | 90 | 90 |
| One active result with valid field format | 86 | 88 |
| Multiple active results | 2 | 0 |
| Missing results | 2 | 2 |

A valid field format cannot establish that a result is current or scientifically acceptable. The [Power BI input](part2_elt_warehouse/reporting/qc_dashboard.csv) adds the independent transfer check and review route. Of 88 distinct active pairs, 75 qualify for exception-based review and 13 need manual review. Two missing requests remain separate.

![Synthetic reference control trends](docs/images/assay_control_charts.png)

The initial six runs establish illustrative limits. On September 10 both references crossed a limit. The [control series](part2_elt_warehouse/reporting/control_trends.csv) includes standardized deviations for further investigation. Control signals do not determine product release.

## Run locally

From the repository root, run the enterprise walkthrough with Python 3.9+ and its standard library. It reads the saved Part 1 reports. No cloud accounts are needed.

```bash
python3 part2_elt_warehouse/run_demo.py
python3 part2_elt_warehouse/test_demo.py
```

To regenerate the instrument checks and figures first, use Python 3.10+ in a virtual environment.

```bash
python3 -m pip install -r requirements.txt
python3 part1_scientific_content_and_verification/run_all.py
python3 -m pytest -v part1_scientific_content_and_verification/tests
```

## Scope and safeguards

This is an offline demonstration. In a deployment I would verify the actual parser and data lake copy, enforce exact midpoint and qualifier checks in daily reconciliation, and require manual review for absent controls. The demo currently uses tolerance screening and date-based control matching. See [change control](docs/07_change_control_and_regression.md) and [ALCOA+ and AI boundaries](docs/09_alcoa_plus_and_ai_guardrails.md). No automated release decisions or production credentials are included.
