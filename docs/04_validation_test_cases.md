# 04 · Interface test cases – expected vs. actual

**Who does what:** I write the protocol and expected results (reference calculator). Lab Informatics executes each input through the lab bus in the **test** environment and records the LIMS values. I verify actual vs. expected.

| ID | Requirement | Rule | Expected | Run 1 (2025-08-21) | Run 2 (2025-08-27) |
|---|---|---|---|---|---|
| TC01 | Half-boundary rounding | R3 | SEC_HMW 2.3 | **FAIL** – 2.2 | PASS |
| TC02 | Round once | R1 R3 | SEC_MAIN 98.1 | PASS | PASS |
| TC03 | Mean of 3 injections | R1 | 98.2 / 1.1 | PASS | PASS |
| TC04 | Fraction → % | R2 | 98 | PASS | PASS |
| TC05 | copies/µL → vg/mL, 3 s.f. | R2 R4 | 1.20E13 | PASS | PASS |
| TC06 | < LOQ as text | R5 | `<0.1` | **FAIL** – 0.1 (number) | PASS |
| TC07 | OOS transfers | — | 94.6 | PASS | PASS |
| TC08 | SST flag travels | R9 | Fail | PASS | PASS |
| TC09 | Standards not reported | R6 | no result | PASS | PASS |
| TC10 | Sample ID trimmed | R7 | S-TC-0010 | PASS | PASS |
| TC11 | Upgraded export rejected by v1.0 | spec | REJECTED | PASS | PASS |
| TC12 | v1.1 identical to pre-upgrade | regression | identical | PASS | PASS |

## Defect log
| Defect | Test | Finding | Classification | Root cause | Fix (owner) | Re-test |
|---|---|---|---|---|---|---|
| D-01 | TC01 | 2.25 % reported as 2.2 % | True defect – could flip a pass/fail at a spec limit | Platform default round-half-even | Rounding mode set to half-up (IT/OT) | TC01 PASS, plus TC02 regression |
| D-02 | TC06 | HMW 0.05 % reported as number 0.1 | True defect – non-quantitative value reported as a number | LOQ rule not configured | LOQ → text rule configured (IT/OT) | TC06 PASS |

Evidence: `3_interface_test_cases/test_execution_report_run1.csv`, `test_execution_report_run2_after_fix.csv`, `docs/images/test_execution_summary.png`.
My tools are also tested (`tests/test_reference_calculator.py`, 8 tests) – if "expected" is wrong, every verification is wrong.
