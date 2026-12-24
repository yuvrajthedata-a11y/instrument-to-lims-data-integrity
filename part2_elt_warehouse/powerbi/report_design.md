# Power BI – QC reporting on Snowflake MARTS
**Connection:** Get Data → Snowflake → warehouse `QC_WH`, role `REPORTER_ROLE`, import `MARTS` tables.
**Model:** star schema – `fct_qc_results` (fact) → `dim_batch` (Benchling), `dim_test` (LIMS test definitions); `dim_quality_event` (Veeva).

| Page | Visuals | Audience |
|---|---|---|
| Data-flow health | Match rate, open exceptions, exceptions by type/instrument, CAPA before/after | QC data scientist, lab informatics |
| Assay control trending | I-charts for reference standards with control limits | QC analysts, method owners |
| RBE overview | % RBE eligible, manual-review reasons | QC reviewers, QA |
| Release & quality events | Results vs. spec by batch, linked deviations/CAPAs | QC managers, leadership |

```DAX
Records Reconciled = COUNTROWS ( reconciliation_report )
Match Rate % = DIVIDE ( CALCULATE ( [Records Reconciled], reconciliation_report[requires_investigation] = FALSE () ), [Records Reconciled] )
Open Exceptions = CALCULATE ( [Records Reconciled], reconciliation_report[requires_investigation] = TRUE () )
RBE Eligible % = DIVIDE ( CALCULATE ( COUNTROWS ( rbe_decisions ), rbe_decisions[rbe_decision] = "RBE_ELIGIBLE" ), COUNTROWS ( rbe_decisions ) )
Pending Results = CALCULATE ( COUNTROWS ( fct_qc_results ), fct_qc_results[receipt_status] = "Pending / not received" )
```
Mock-up of the data-flow health page: `docs/images/data_flow_health_dashboard.png`.
