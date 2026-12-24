"""Runs every verification step I own, in order. Nothing here moves data into LIMS –
the lab bus platform (IT/OT) does that; these scripts VERIFY its output."""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__))
for d in ("2_reference_calculator", "3_interface_test_cases", "4_production_verification", "5_control_limits_and_rbe"):
    sys.path.insert(0, os.path.join(H, d))
import verify_test_execution as vt, reconcile as rc, control_limits_and_rbe as cl

print("== Step A · Interface test execution (test environment) ==")
for run in ("actual_results_run1.csv", "actual_results_run2_after_fix.csv"):
    r = vt.verify(run); print(f"  {run}: {(r.result == 'PASS').sum()}/{len(r)} PASS", "| FAIL:", ", ".join(r[r.result == "FAIL"].test_id) or "none")
print("== Step B · Production: transfer-log review + daily reconciliation ==")
print(rc.transfer_log_review().to_string(index=False))
r = rc.reconcile(); print(r.status.value_counts().to_string())
print("== Step C · Control limits + Review by Exception ==")
os.makedirs(cl.OUT, exist_ok=True)
ctrl = cl.apply_limits(cl.assay_control_series()); ctrl.to_csv(os.path.join(cl.OUT, "assay_control_limits.csv"), index=False)
rbe = cl.rbe_decisions(ctrl); rbe.to_csv(os.path.join(cl.OUT, "rbe_decisions.csv"), index=False); print(rbe.rbe_decision.value_counts().to_string())
print("== Step D · CAPA effectiveness check (LIMS extract after IT/OT fix) ==")
r2 = rc.reconcile(lims_file=os.path.join(rc.LIMS, "lims_results_extract_after_capa.csv"), out_dir=os.path.join(rc.OUT, "after_capa"))
print(r2.status.value_counts().to_string())
print("== Step E · Charts =="); subprocess.run([sys.executable, os.path.join(H, "5_control_limits_and_rbe", "make_charts.py")], check=True)
