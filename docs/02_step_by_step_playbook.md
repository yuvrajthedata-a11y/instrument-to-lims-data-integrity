# 02 · Step-by-step playbook – what I own and where the evidence is

> I do **not** build or run the lab bus. Lab Informatics / IT-OT configure and administer the platform.
> I own the **scientific content** it must implement and I **verify its output**.

Paths below are relative to `part1_scientific_content_and_verification/`.

## Phase 1 – Onboarding a new instrument / method
| # | Step | What I do | Evidence |
|---|---|---|---|
| 1 | Understand the method | Reportable result, replicate scheme, units, decimals, specs, LOQ, system suitability | `1_mapping_specifications/lims_test_definitions.csv` |
| 2 | Collect source & target examples | Real instrument export + LIMS test codes / sample template | `4_production_verification/instrument_exports/` |
| 3 | **Write the mapping specification** | Field-by-field mapping and rules R1–R9 (reportable, units, rounding, LOQ, versions, SST) with scientific rationale | `1_mapping_specifications/*.yaml`, `docs/03` |
| 4 | Hand over to IT/OT | Spec is the requirement; IT/OT configures the platform | RACI `docs/01` |
| 5 | **Build expected results** | Reference calculator applies the approved rules to test inputs | `2_reference_calculator/expected_results.py` |
| 6 | **Write test cases** | 12 cases incl. rounding boundary, round-once, <LOQ, OOS, SST fail, standards, whitespace, upgrade | `3_interface_test_cases/test_protocol.csv`, `inputs/` |
| 7 | **Verify test execution** | IT/OT runs inputs through the platform in TEST; I compare expected vs. actual | `verify_test_execution.py`, `test_execution_report_run1.csv` |
| 8 | Raise defects, re-test | Run 1: 10/12 – TC01 (half-even rounding), TC06 (LOQ as number). Run 2 after fix: 12/12 | `test_execution_report_run2_after_fix.csv`, `docs/04` |
| 9 | Support validation & go-live | Evidence to CSV/QA; release under change control | `docs/07` |

## Phase 2 – Daily verification of production output
| # | Step | What I do | Evidence |
|---|---|---|---|
| 10 | Review the platform transfer log | PARTIAL / FAILED / NOT_SENT transfers, error queue | `4_production_verification/lims_extract/lab_bus_transfer_log.csv` |
| 11 | **Reconcile** | Completeness, accuracy, integrity: raw export vs. LIMS extract | `reconcile.py`, `output/reconciliation_report.csv` |
| 12 | **Triage** | Rounding/formatting artifact vs. true integrity issue | `docs/06` |
| 13 | **Control limits & RBE** | Reference-standard I-charts; route exceptions to manual review | `5_control_limits_and_rbe/` |

## Phase 3 – Change & improvement
| # | Step | What I do | Evidence |
|---|---|---|---|
| 14 | Impact assessment & regression | Empower upgrade: TC11 (reject), spec v1.1, TC12 (identical) | `docs/07` |
| 15 | CAPA effectiveness check | Re-reconcile LIMS extract after IT/OT fix | `4_production_verification/output/after_capa/` |
