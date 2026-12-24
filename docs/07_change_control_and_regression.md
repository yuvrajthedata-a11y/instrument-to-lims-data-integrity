# 07 · Change control & regression – Empower upgrade example (CC-2025-0412)

**Change:** an Empower patch renames the export column `% Area` → `Area %`.

| Step | Owner | Action | Result |
|---|---|---|---|
| Impact assessment | Me + IT/OT | Which specs consume this export? | INT-EMP-SEC-01 (SEC_MAIN, SEC_HMW) |
| Regression on current spec v1.0 | IT/OT executes, I verify | TC11: upgraded file through the platform | **Rejected** with "required column missing" – no blank or zero values reached LIMS |
| Update spec → v1.1 | **Me** | Add alias `Area %` → `% Area`; no rule changes | Spec reviewed and approved |
| Configure v1.1 | IT/OT | Platform configuration change | — |
| Regression on v1.1 | IT/OT executes, I verify | TC12: same samples before vs. after upgrade | Identical sample/test/value |
| Release | QA | Change closed; first week 100 % reconciliation | — |

**Changes that always trigger this:** instrument software/firmware updates, LIMS releases, lab bus updates, method revisions (tests, decimals, specs, LOQ), new instrument qualification.
