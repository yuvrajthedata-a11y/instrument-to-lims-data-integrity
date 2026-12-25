# QC Instrument-to-LIMS Data Integrity: Scientific Content & Verification (+ Enterprise ELT)

> **All data in this repository is synthetic.** Samples, batches, products, deviations and results are invented to resemble the *structure* of GMP QC data (monoclonal antibody and AAV gene therapy). This is a representative demo of my working approach, not a production system.

![Ownership and data flow](docs/images/architecture.png)

## Technical presentation

[Can QC trust the result in LIMS?](presentation/) is a 20-minute case study with a downloadable PowerPoint, timed speaker notes and links to the underlying checks.

## What this repo shows
In a digital QC lab, the **lab bus platform is configured and administered by Lab Informatics / IT-OT**. The QC Scientist (Data) owns the **scientific and data-quality dimension**:

1. **Mapping rules** – what the reportable result is, unit conversions, rounding, LOQ handling, result versions, system suitability
2. **Expected results** – an independent reference calculator built from the approved rules
3. **Interface test cases** – expected vs. actual LIMS values in the test environment, defects, re-test
4. **Production verification** – daily reconciliation of instrument exports vs. the LIMS extract
5. **Control limits & Review by Exception** – assay-control trending and exception routing

Nothing in this repo moves data into LIMS. Every script **verifies** what the platform delivered.

| Part | Scope | Share |
|---|---|---|
| **Part 1** `part1_scientific_content_and_verification/` | Empower SEC-HPLC, SoftMax Pro potency, QX Manager ddPCR → LIMS: rules, specs, test cases, reconciliation, triage, SPC, RBE, change control, CAPA check | **~80 %** |
| **Part 2** `part2_elt_warehouse/` | LIMS + Benchling + Veeva → Fivetran → Snowflake → dbt → Power BI (mirrors my Ultragenyx data-steward work) | **~20 %** |

## Quick start (offline, ~10 s)
```bash
pip install -r requirements.txt
python part1_scientific_content_and_verification/run_all.py      # test verification -> reconciliation -> RBE -> CAPA check -> charts
pytest -v part1_scientific_content_and_verification/tests        # tests of my verification tools
```

## Results (synthetic run)
| Step | Result |
|---|---|
| Interface test cases – run 1 | **10 / 12 pass** – D-01 half-even rounding (2.25 → 2.2), D-02 below-LOQ value sent as number |
| Interface test cases – run 2 after IT/OT fix | **12 / 12 pass** |
| Empower upgrade regression | v1.0 rejects renamed column; v1.1 gives identical results |
| Production reconciliation | 92 records · 82 rounding artifacts · **8 true exceptions** (sample-ID typo, stale version, duplicate retry) |
| Assay control | 2025-09-10 SEC reference standard and potency EC50 outside ±3 SD |
| Review by Exception | 75 eligible · 13 manual review |
| CAPA effectiveness | duplicates 2 → 0 · stale versions 2 → 0 |

![Test execution](docs/images/test_execution_summary.png)
![Production verification](docs/images/data_flow_health_dashboard.png)
![Assay control charts](docs/images/assay_control_charts.png)

## Documentation
| Doc | Topic |
|---|---|
| [01](docs/01_role_and_raci.md) | Role & RACI – science/data quality vs. IT/OT platform |
| [02](docs/02_step_by_step_playbook.md) | 15-step playbook with evidence links |
| [03](docs/03_scientific_rules_and_mapping.md) | **Scientific rules R1–R9** and mapping specifications |
| [04](docs/04_validation_test_cases.md) | **Test cases, expected vs. actual, defect log** |
| [05](docs/05_daily_reconciliation_sop.md) | Daily reconciliation working instruction |
| [06](docs/06_triage_and_investigation_log.md) | Triage: artifacts vs. true integrity issues; CAPA |
| [07](docs/07_change_control_and_regression.md) | Empower upgrade – change control & regression |
| [08](docs/08_control_limits_and_rbe.md) | Control limits & Review by Exception |
| [09](docs/09_alcoa_plus_and_ai_guardrails.md) | ALCOA+ and responsible AI use |
| [10](docs/10_jd_alignment_matrix.md) | Job-description alignment |
| [11](docs/11_presentation_talk_track.md) | Presentation talk track |

## Repository layout
```
part1_scientific_content_and_verification/
  1_mapping_specifications/    # rules + specs I own (YAML) + LIMS test definitions
  2_reference_calculator/      # expected values from the approved rules
  3_interface_test_cases/      # protocol, inputs, actual results (run 1, run 2), checker, reports
  4_production_verification/   # instrument exports, LIMS extract, reconciliation + output
  5_control_limits_and_rbe/    # I-charts, Nelson rules, RBE decisions, charts
  tests/                       # tests of my own verification tools
  run_all.py
part2_elt_warehouse/           # data_sources, fivetran, snowflake, dbt, powerbi
docs/                          # step-by-step documentation + images
scripts/                       # synthetic data generators
```
