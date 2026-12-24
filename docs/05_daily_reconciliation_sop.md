# 05 · Daily reconciliation – working instruction (≈30–45 min)

1. **07:00 automated run** – lab bus log export + `reconcile.py` (or the dbt equivalent in Part 2).
2. **Review KPIs** – match rate, open exceptions, FAILED/NOT_SENT transfers, error queue.
3. **Classify every exception**

| Check | Status | Meaning | Default action |
|---|---|---|---|
| Accuracy | EXACT_MATCH / ROUNDING_ARTIFACT | difference ≤ ½ last reported digit | none – artifact |
| Accuracy | LOQ_TEXT_MATCH | source < LOQ and LIMS shows `<LOQ` text | none |
| Accuracy | VALUE_MISMATCH | difference beyond rounding | hold result, investigate mapping/parser |
| Completeness | MISSING_IN_LIMS | requested in LIMS, no result received | check log/error queue |
| Completeness | UNMATCHED_SOURCE_ID | instrument result with unknown sample ID | correct in source with audit trail, resend |
| Integrity | DUPLICATE_IN_LIMS | >1 active result | controlled correction; platform ticket |
| Integrity | STALE_VERSION | LIMS has older Result Version than Empower | resend latest; check if result was used |

4. **Escalate** – platform defects → IT/OT ticket; GMP impact → deviation (QA).
5. **Record** – exception log with date, record, classification, action, owner, closure.
6. **Never** edit LIMS data directly to "make it match"; corrections go through the controlled process with audit trail.
