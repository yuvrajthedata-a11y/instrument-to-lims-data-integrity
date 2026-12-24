"""Assay-control trending (statistical control limits) and Review-by-Exception (RBE) logic.
- Control limits: mean +/- 3 SD from a locked baseline of reference-standard runs (I-chart).
- Rules: Nelson 1 (point beyond 3 SD) and Nelson 2 (9 in a row on one side of the mean).
- RBE: a LIMS result is 'RBE eligible' only if EVERY deterministic check passes; otherwise it
  goes to manual scientific review with the reasons listed. No probabilistic AI in this path."""
import glob, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); P1 = os.path.dirname(HERE)
EXP = os.path.join(P1, "4_production_verification", "instrument_exports")
LM = os.path.join(P1, "1_mapping_specifications")
RECON = os.path.join(P1, "4_production_verification", "output", "reconciliation_report.csv")
LIMS = os.path.join(P1, "4_production_verification", "lims_extract", "lims_results_extract.csv")
OUT = os.path.join(HERE, "output")
BASELINE_RUNS = 6   # locked baseline (first 6 runs); in practice >= 20-30 runs and limits re-assessed periodically

def assay_control_series():
    rows = []
    for f in sorted(glob.glob(f"{EXP}/empower_SEC_2*.csv")):
        if "REPROCESSED" in f: continue
        d = pd.read_csv(f); d = d[(d["Sample Type"] == "Standard") & (d["Peak Name"] == "Main")]
        rows.append(["SEC ref std main peak (%)", os.path.basename(f).split("_")[2][:8], d["% Area"].mean()])
    for f in sorted(glob.glob(f"{EXP}/platereader_POT_*.csv")):
        d = pd.read_csv(f); d = d[d["Sample Type"] == "Reference"]
        rows.append(["Potency ref std EC50 (ng/mL)", os.path.basename(f).split("_")[2][:8], d["EC50 (ng/mL)"].iloc[0]])
    return pd.DataFrame(rows, columns=["control", "run_date", "value"])

def apply_limits(s: pd.DataFrame) -> pd.DataFrame:
    out = []
    for c, g in s.groupby("control"):
        g = g.sort_values("run_date").reset_index(drop=True)
        base = g.value.iloc[:BASELINE_RUNS]
        m, sd = base.mean(), base.std(ddof=1)
        g["mean"], g["lcl"], g["ucl"] = m, m - 3 * sd, m + 3 * sd
        g["nelson1"] = (g.value < g.lcl) | (g.value > g.ucl)
        side = np.sign(g.value - m)
        g["nelson2"] = side.groupby((side != side.shift()).cumsum()).transform("count").ge(9)
        g["in_control"] = ~(g.nelson1 | g.nelson2)
        out.append(g)
    return pd.concat(out)

def rbe_decisions(ctrl: pd.DataFrame) -> pd.DataFrame:
    rec = pd.read_csv(RECON)
    lims = pd.read_csv(LIMS); lims = lims[lims.result_status == "Active"].drop_duplicates(["sample_id", "test_code"])
    defs = pd.read_csv(f"{LM}/lims_test_definitions.csv").set_index("test_code")
    df = lims.merge(rec[["sample_id", "test_code", "status"]], on=["sample_id", "test_code"], how="left")
    df["run_date"] = df.source_file.str.split("_").str[2].str[:8]
    ctl_map = {"INT-EMP-SEC-01": "SEC ref std main peak (%)", "INT-SMP-POT-01": "Potency ref std EC50 (ng/mL)"}
    ok = ctrl.set_index(["control", "run_date"]).in_control
    reasons_all, decision = [], []
    for _, r in df.iterrows():
        reasons = []
        if r.status not in ("EXACT_MATCH", "ROUNDING_ARTIFACT", "LOQ_TEXT_MATCH"): reasons.append(f"Reconciliation: {r.status}")
        if r.sst_status != "Pass": reasons.append("System suitability failed")
        c = ctl_map.get(r.interface_id)
        if c and not ok.get((c, r.run_date), True): reasons.append("Assay control out of statistical control")
        td = defs.loc[r.test_code]
        if pd.notna(r.reported_value) and ((pd.notna(td.lsl) and r.reported_value < td.lsl) or (pd.notna(td.usl) and r.reported_value > td.usl)):
            reasons.append("Out of specification")
        reasons_all.append("; ".join(reasons)); decision.append("RBE_ELIGIBLE" if not reasons else "MANUAL_REVIEW")
    df["rbe_decision"], df["exception_reasons"] = decision, reasons_all
    return df

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ctrl = apply_limits(assay_control_series())
    ctrl.to_csv(f"{OUT}/assay_control_limits.csv", index=False)
    print(ctrl[~ctrl.in_control][["control", "run_date", "value", "lcl", "ucl"]].round(3).to_string(index=False))
    rbe = rbe_decisions(ctrl); rbe.to_csv(f"{OUT}/rbe_decisions.csv", index=False)
    print(rbe.rbe_decision.value_counts().to_string())
    print(rbe[rbe.rbe_decision == "MANUAL_REVIEW"][["sample_id", "test_code", "reported_value", "exception_reasons"]].to_string(index=False))
