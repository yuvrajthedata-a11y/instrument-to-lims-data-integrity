"""Verify interface test execution: EXPECTED (my reference calculator, from the approved spec)
vs. ACTUAL (LIMS values recorded by Lab Informatics after running each input through the
lab bus in the TEST environment). Produces a test execution report with PASS/FAIL per test.

Usage:  python verify_test_execution.py actual_results_run1.csv
"""
import os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "2_reference_calculator"))
import expected_results as er

INTERFACE = {"empower_SEC": "INT-EMP-SEC-01", "platereader_POT": "INT-SMP-POT-01", "ddpcr_TITER": "INT-DDP-VG-01",
             "empower_after_upgrade": "INT-EMP-SEC-01", "empower_before_upgrade": "INT-EMP-SEC-01"}

def expected_for(tc: dict) -> tuple[str, list[dict]]:
    """Returns (expected outcome, expected records) for one protocol row."""
    f = tc["input_file"].split(" vs ")[-1] if tc["test_id"] == "TC12" else tc["input_file"]
    iface = next(v for k, v in INTERFACE.items() if k in f)
    spec = er.load_spec(iface)
    try:
        recs = er.expected_values(os.path.join(HERE, "inputs", f), spec)
    except er.SpecViolation:
        return "REJECTED", []
    return ("NO_RESULT" if not recs else "TRANSFERRED"), recs

def same(exp, act_val, act_text):
    if exp["expected_text"] is not None:
        return pd.isna(act_val) and act_text == exp["expected_text"]
    return pd.notna(act_val) and abs(float(act_val) - exp["expected_value"]) <= abs(exp["expected_value"]) * 1e-9 and pd.isna(act_text)

def verify(actual_file: str) -> pd.DataFrame:
    proto = pd.read_csv(os.path.join(HERE, "test_protocol.csv"))
    act = pd.read_csv(os.path.join(HERE, actual_file), dtype={"reported_text": str})
    rows = []
    for _, tc in proto.iterrows():
        outcome, recs = expected_for(tc)
        a = act[act.test_id == tc.test_id]
        act_outcome = a.outcome.iloc[0] if len(a) else "NOT_EXECUTED"
        findings = []
        if act_outcome != outcome:
            findings.append(f"outcome expected {outcome}, actual {act_outcome}")
        for e in recs:
            m = a[(a.sample_id == e["sample_id"]) & (a.test_code == e["test_code"])]
            if m.empty:
                findings.append(f"{e['sample_id']}/{e['test_code']} missing in LIMS"); continue
            r = m.iloc[0]
            exp_show = e["expected_text"] or e["expected_value"]
            act_show = r.reported_text if pd.notna(r.reported_text) else r.reported_value
            if not same(e, r.reported_value, r.reported_text if pd.notna(r.reported_text) else None):
                findings.append(f"{e['test_code']}: expected {exp_show}, actual {act_show}")
            if r.sst_status != e["expected_sst"]:
                findings.append(f"{e['test_code']}: SST expected {e['expected_sst']}, actual {r.sst_status}")
        rows.append({"test_id": tc.test_id, "requirement": tc.requirement, "acceptance_criterion": tc.acceptance_criterion,
                     "expected_outcome": outcome, "actual_outcome": act_outcome,
                     "result": "PASS" if not findings else "FAIL", "findings": "; ".join(findings)})
    rep = pd.DataFrame(rows)
    rep.to_csv(os.path.join(HERE, actual_file.replace("actual_results", "test_execution_report")), index=False)
    return rep

if __name__ == "__main__":
    rep = verify(sys.argv[1] if len(sys.argv) > 1 else "actual_results_run2_after_fix.csv")
    print(rep[["test_id", "result", "findings"]].to_string(index=False))
    print(f"\n{(rep.result == 'PASS').sum()} / {len(rep)} PASS")
