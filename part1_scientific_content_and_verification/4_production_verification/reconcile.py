"""Daily instrument-to-LIMS reconciliation (Completeness / Accuracy / Integrity).
Verifies the OUTPUT of the lab bus platform (owned by IT/OT): re-reads the raw instrument
exports, recomputes the unrounded reportable value, and compares it with the LIMS extract.
Classifies each record so formatting/rounding artifacts are separated from true integrity issues."""
import glob, os
import pandas as pd, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "instrument_exports")
LM = os.path.join(os.path.dirname(HERE), "1_mapping_specifications")
LIMS = os.path.join(HERE, "lims_extract")
OUT = os.path.join(HERE, "output")

def source_truth(export_dir=EXP) -> pd.DataFrame:
    """Latest-version, UNROUNDED reportable value per sample/test straight from instrument files."""
    rows = []
    for f in sorted(glob.glob(f"{export_dir}/empower_SEC_*.csv")):
        d = pd.read_csv(f); d = d[d["Sample Type"] == "Unknown"]
        for (s, pk), g in d.groupby(["SampleName", "Peak Name"]):
            if pk in ("Main", "HMW"):
                v = int(g["Result Version"].max()); g = g[g["Result Version"] == v]
                rows.append([s, "SEC_MAIN" if pk == "Main" else "SEC_HMW", g["% Area"].mean(), v, os.path.basename(f)])
    for f in sorted(glob.glob(f"{export_dir}/platereader_POT_*.csv")):
        d = pd.read_csv(f); d = d[d["Sample Type"] == "Test"]
        rows += [[r.Sample, "POTENCY", r["Relative Potency"] * 100, 1, os.path.basename(f)] for _, r in d.iterrows()]
    for f in sorted(glob.glob(f"{export_dir}/ddpcr_TITER_*.csv")):
        d = pd.read_csv(f)
        for s, g in d.groupby("Sample"):
            vg = (g["Conc(copies/uL)"] * g["Dilution Factor"] * g["Reaction-to-Sample Factor"] * 1000).mean()
            rows.append([s, "VG_TITER", vg, 1, os.path.basename(f)])
    df = pd.DataFrame(rows, columns=["sample_id", "test_code", "source_value", "source_version", "source_file"])
    # keep the highest version per sample/test (reprocessed file supersedes original)
    return df.sort_values("source_version").groupby(["sample_id", "test_code"], as_index=False).last()

def classify(r, defs):
    td = defs.loc[r.test_code]
    if pd.isna(r.lims_rows):                     return "MISSING_IN_LIMS"
    if r.lims_rows > 1:                          return "DUPLICATE_IN_LIMS"
    if pd.isna(r.source_value):                  return "ORPHAN_IN_LIMS"
    if r.lims_version < r.source_version:        return "STALE_VERSION"
    if pd.notna(r.reported_text):
        return "LOQ_TEXT_MATCH" if pd.notna(td.loq) and r.source_value < td.loq else "VALUE_MISMATCH"
    tol = abs(r.source_value) * 0.005 if r.test_code == "VG_TITER" else 0.5 * 10 ** (-int(td.decimals))
    diff = abs(r.source_value - r.reported_value)
    if diff == 0:                                return "EXACT_MATCH"
    if diff <= tol + 1e-9:                       return "ROUNDING_ARTIFACT"
    return "VALUE_MISMATCH"

def reconcile(lims_file=os.path.join(LIMS, "lims_results_extract.csv"), export_dir=EXP, out_dir=OUT):
    os.makedirs(out_dir, exist_ok=True)
    defs = pd.read_csv(f"{LM}/lims_test_definitions.csv").set_index("test_code")
    work = pd.read_csv(f"{LM}/lims_sample_worklist.csv")[["sample_id", "test_code"]]
    l = pd.read_csv(lims_file); l = l[l.result_status == "Active"]
    lims = (l.groupby(["sample_id", "test_code"], as_index=False)
              .agg(lims_rows=("lims_result_id", "count"), reported_value=("reported_value", "max"),
                   reported_text=("reported_text", "max"), lims_version=("source_version", "max")))
    src = source_truth(export_dir)
    # completeness is judged against what LIMS REQUESTED (worklist), plus anything in source not requested
    base = work.merge(src, on=["sample_id", "test_code"], how="outer").merge(lims, on=["sample_id", "test_code"], how="left")
    base["status"] = base.apply(classify, axis=1, defs=defs)
    unmatched = ~base.set_index(["sample_id", "test_code"]).index.isin(list(zip(work.sample_id, work.test_code)))
    base.loc[unmatched, "status"] = "UNMATCHED_SOURCE_ID"
    base["requires_investigation"] = ~base.status.isin(["EXACT_MATCH", "ROUNDING_ARTIFACT", "LOQ_TEXT_MATCH"])
    base["check"] = base.status.map({"MISSING_IN_LIMS": "Completeness", "UNMATCHED_SOURCE_ID": "Completeness",
                                     "DUPLICATE_IN_LIMS": "Integrity", "STALE_VERSION": "Integrity",
                                     "ORPHAN_IN_LIMS": "Integrity", "VALUE_MISMATCH": "Accuracy"}).fillna("Pass")
    base.to_csv(f"{out_dir}/reconciliation_report.csv", index=False)
    base[base.requires_investigation].to_csv(f"{out_dir}/reconciliation_exceptions.csv", index=False)
    return base

def transfer_log_review(log_file=os.path.join(LIMS, "lab_bus_transfer_log.csv")):
    """Step 1 of the daily review: anything the platform did not deliver cleanly."""
    log = pd.read_csv(log_file)
    return log[log.status != "SUCCESS"][["file", "interface_id", "status", "records_sent", "records_rejected", "message"]]

if __name__ == "__main__":
    print("Transfer log – non-SUCCESS entries:"); print(transfer_log_review().to_string(index=False)); print()
    r = reconcile()
    print(r.status.value_counts().to_string())
    print("\nExceptions requiring investigation:")
    print(r[r.requires_investigation][["sample_id", "test_code", "status", "check", "source_value", "reported_value", "lims_rows"]].to_string(index=False))
