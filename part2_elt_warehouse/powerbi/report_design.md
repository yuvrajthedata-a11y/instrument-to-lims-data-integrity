# Power BI report build guide

Import [qc_dashboard.csv](../reporting/qc_dashboard.csv) as qc_dashboard. Set IDs and reported_text to Text, active_count and source_version to Whole number, reported_value to Decimal number and transferred_at to Date/Time. Keep qualified and missing values blank in the numeric field. Import [control_trends.csv](../reporting/control_trends.csv) separately as control_trends. Parse run_date as YYYYMMDD and sort chronologically. Add [quality_events.csv](../reporting/quality_events.csv) as a separate event list. Never join events to sample results by date alone.

Create the following measures individually.

```dax
Requests = COUNTROWS(qc_dashboard)

Missing Results = COALESCE(CALCULATE([Requests], qc_dashboard[active_count] = 0), 0)

Duplicate Pairs = COALESCE(CALCULATE([Requests], qc_dashboard[active_count] > 1), 0)

Active Pairs = CALCULATE([Requests], qc_dashboard[active_count] > 0)

Manual Reviews = COALESCE(CALCULATE([Requests], qc_dashboard[review_route] = "MANUAL_REVIEW"), 0)

Eligible Pairs = COALESCE(CALCULATE([Requests], qc_dashboard[review_route] = "RBE_ELIGIBLE"), 0)

RBE Eligible % = DIVIDE([Eligible Pairs], [Active Pairs])
```

| Page | Visual and action | Initial acceptance check |
|---|---|---|
| QC workload | Cards for requests, missing and duplicates. Matrix by test_code and receipt_status. Drill to sample_id. | 90 requests, 2 missing, 2 duplicate pairs |
| Scientific review | Filter review_route to MANUAL_REVIEW. Show source_version, transfer_check and batch_id. | 13 manual, 75 eligible, 85.23% eligible among 88 active pairs |
| Assay monitoring | Separate line charts by control. Plot value, lcl and ucl by run_date. Preserve units. | Two signals on September 10 |
| Leadership | Compare initial and follow-up counts by issue. Keep an independent event list by state and record_type. | Duplicates fall to zero. Two tests remain missing. |

Filter the workload page to POTENCY to verify 20 requests and two duplicate pairs. The blank numeric results on duplicates are intentional. Use the source extract to investigate both records. A notification may direct an owner to the controlled record. It must not authorize disposition.

This deliverable contains report-ready CSVs, DAX and a page specification. It does not include a PBIX or a deployed report.
