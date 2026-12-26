# Enterprise QC data stewardship

## Follow one column through the warehouse

A reprocessed SEC result for S-25-1031 changes from 98.4% to 98.8%. A dashboard that omits the source version cannot explain the change.

| Stage | Responsibility | Acceptance evidence |
|---|---|---|
| LIMS stewardship | Define source_version as the instrument result revision. Confirm that a reprocessed record can supersede a prior one. | Check the version alongside the original result ID, status and timestamp. |
| Fivetran | The steward requests the new column. Engineering confirms connector selection, historical coverage and backfill. | Compare a known original and reprocessed row at source and destination. [Connector scope](fivetran/connectors.md) |
| Bronze | The enterprise team retains the raw history and ingestion metadata. | Keep superseded rows available for investigation. |
| Silver | Engineering establishes the request fact, active result fact and batch dimension. | Preserve duplicate rows until the count test runs. [Models](dbt/models/silver/) |
| Gold | The steward defines the reporting view, including reviewable blanks and source version. | Confirm one row per requested sample and test. Never average duplicate transfers. [Views](dbt/models/gold/) |
| Power BI | QC agrees on the denominator and drill-through fields. | Compare dashboard totals to the reconciled worklist before promotion. [Report guide](powerbi/report_design.md) |

## Reproduce the checks

Run [run_demo.py](run_demo.py) from any directory using its path. It loads CSVs into in-memory SQLite and runs the Silver and Gold SQL and singular tests after resolving simple dbt references. Local staging uses clean CSV headers and filters active rows. It does not emulate CDC, connector deletes, Snowflake permissions or dbt source freshness.

The original Part 1 extract drives [initial reporting](reporting/qc_summary.csv). The Part 2 LIMS source contains the corrected snapshot and drives [follow-up counts](reporting/after_correction.csv). Only the initial snapshot joins to the saved review decisions. Quality events have no reliable sample key and stay in a separate [event view](reporting/quality_events.csv).

The [SQL test output](reporting/test_counts.csv) intentionally shows two missing requests and two duplicate keys in the initial data. The [regression suite](test_demo.py) passes when the checks detect the seeded problems. It also challenges null values, qualified text and precision. A numeric test can reject excess precision but cannot prove how many trailing zeros a system displayed.

## Statistical analysis and decisions

The script calculates each control’s z-score against the first six observations using sample standard deviation. Compare September 9 with September 10 at full precision. The potency reference changes from just inside the upper limit to clearly beyond it. Review the original curves and reference history before assigning a cause. Consider lot and method version effects before pooling data. The baseline is too small to justify routine operational limits.

The [control report](reporting/control_trends.csv) retains the original Nelson flags. For future multivariate work, fit PCA on comparable historical runs and check false alerts on later runs. This project makes no predictive performance claim.

## Snowflake implementation notes

The [Snowflake setup](snowflake/setup.sql) sketches objects for an administrator. Use an approved sandbox, a local qc_snowflake profile, and source relations matching [sources](dbt/models/staging/_sources.yml) with Fivetran metadata. The folder names are logical layers. Models land in the configured target schema by default. Configure access to the target database, schema and views before connecting a reporting role. Run dbt debug, dbt run and dbt test from the dbt folder. The offline demo does not provision cloud resources.

Each execution creates a fresh qc-run-* directory beside the script. Compare its CSVs with the reporting directory or point Power BI at the new folder.
