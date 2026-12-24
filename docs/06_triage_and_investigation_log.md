# 06 · Triage & investigation log (findings from the synthetic run)

| # | Finding (detected by) | Artifact or true issue? | Root cause | Action / owner |
|---|---|---|---|---|
| 1 | 82 SEC/potency/titer records differ from raw by ≤ ½ last digit (reconciliation) | **Artifact** – expected rounding | Reportable rounding | None |
| 2 | S-25-1027 SEC_MAIN/HMW **MISSING_IN_LIMS** + S-25-01027 **UNMATCHED_SOURCE_ID** (run 2025-09-05) | **True issue** – completeness | Sample ID typed with an extra "0" in the Empower sample set | Correct sample set with audit trail, resend; DEV-2025-0203 / CAPA: barcode-scanned sample sets |
| 3 | S-25-1031 SEC **STALE_VERSION**: LIMS 98.4 % (v1) vs Empower 98.8 % (v2 manual reintegration) | **True issue** – integrity | Lab bus v1 does not re-send new Result Versions | IT/OT: auto-resend + supersede (CC-2025-0420); I verified result had not been used for release |
| 4 | S-25-1052 / 1053 POTENCY **DUPLICATE_IN_LIMS** (plate 2025-09-11) | **True issue** – integrity | Network retry posted payload twice; no idempotency key | IT/OT: payload-hash idempotency (CAPA-2025-051) |
| 5 | Reference-standard SEC main peak 97.33 % (limits 98.25–98.96) and potency EC50 18.08 ng/mL (limits 10.68–13.36) on 2025-09-10 | **True signal** – assay performance | Reference standard handling (assumed for demo) | 8 run results routed to manual review by RBE; DEV-2025-0201 |
| 6 | S-25-1019 SEC_MAIN 94.7 % < 95.0 % spec | **True OOS** – product/test result | n/a (demo) | Transferred correctly (TC07), RBE → manual review, OOS process |
| 7 | S-25-1032 SEC_HMW reported `<0.1` | **Not an issue** – correct LOQ handling | Value below LOQ | None |

**CAPA effectiveness check** – after IT/OT implemented the fix, I re-ran reconciliation on the new LIMS extract for the same 10 days: DUPLICATE and STALE_VERSION dropped from 2 → 0 each; the sample-ID typo (2 + 2 records) remains, correctly, because it is a lab-entry issue fixed by a separate CAPA, not by the platform.
