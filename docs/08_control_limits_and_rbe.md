# 08 · Statistical control limits and Review by Exception (RBE)

**Assay controls trended:** SEC reference-standard main peak (%), potency reference-standard EC50 (ng/mL).
**Limits:** I-chart, mean ± 3 SD from a locked baseline (demo: first 6 runs; in practice ≥ 20–30 runs, re-assessed periodically and after method changes).
**Rules:** Nelson 1 (point beyond limits), Nelson 2 (9 consecutive points on one side of the mean).

**RBE rule (deterministic, all must pass):**
1. Reconciliation status = EXACT_MATCH / ROUNDING_ARTIFACT / LOQ_TEXT_MATCH
2. System suitability / assay validity = Pass
3. Run's assay control in statistical control
4. Result within specification

Otherwise → **MANUAL_REVIEW** with the reasons listed (`5_control_limits_and_rbe/output/rbe_decisions.csv`).
Synthetic run: **75 RBE-eligible, 13 manual review** (8 assay-control out of control, 2 stale version, 2 duplicate, 1 OOS).

**Scientific judgment in triage:** a control-limit breach is a signal, not a conclusion – check SST, reference-standard lot/handling, column or cell-passage history, analyst/instrument, then product.
**Next step (optional):** multivariate monitoring (PCA on SST parameters such as retention time, plate count, tailing, resolution) to detect drift earlier than single-parameter charts; ML anomaly detection as an *advisory* signal outside the validated RBE decision.
