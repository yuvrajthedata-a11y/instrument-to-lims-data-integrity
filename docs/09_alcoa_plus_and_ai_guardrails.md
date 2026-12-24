# 09 · ALCOA+ by design and AI guardrails

| ALCOA+ | How it is built in |
|---|---|
| Attributable | interface_id, spec_version, source_result_ids stored with every LIMS result |
| Legible | structured fields; `<LOQ` stored as text, not a fake number |
| Contemporaneous | transferred_at timestamp; transfer log |
| Original | raw instrument exports never modified; my reconciliation re-reads them |
| Accurate | half-up rounding at reportable step only (spec rule R3); 12 interface test cases verified expected vs. actual |
| Complete | worklist-driven completeness check; error queue, never silent drops |
| Consistent | same mapping spec version for all runs; regression on change |
| Enduring / Available | superseded results kept (status = Superseded), not deleted |

## AI use
- **Used to accelerate:** drafting verification scripts, test-case ideas, SQL/dbt, documentation (e.g., Claude / ChatGPT via enterprise Copilot, dbt Copilot, Snowflake Cortex Code).
- **Controls:** every AI-drafted artifact is reviewed, tested (pytest/dbt tests) and released under change control.
- **Never:** probabilistic AI in the validated transfer path, reconciliation outcome, RBE decision, or GMP quality decisions. No GMP data in non-approved tools.
