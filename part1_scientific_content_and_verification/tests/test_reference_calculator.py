"""Tests of MY verification tools (the reference calculator and the test-execution checker).
If the tool that defines 'expected' is wrong, every verification is wrong – so it is tested too."""
import os, copy, pytest
import expected_results as er, verify_test_execution as vt
INP = os.path.join(os.path.dirname(vt.HERE), "3_interface_test_cases", "inputs")

def test_half_up_rounding_rule_R3():
    assert er.round_half_up(2.25, 1) == 2.3 and er.round_half_up(98.05, 1) == 98.1
    assert round(2.25, 1) == 2.2          # documents WHY: Python/many platforms default to half-even

def test_significant_figures_rule_R4():
    assert er.round_sig(1.2349e13) == 1.23e13

def test_unit_conversion_rule_R2_ddpcr():
    recs = er.expected_values(os.path.join(INP, "TC05_ddpcr_TITER.csv"), er.load_spec("INT-DDP-VG-01"))
    assert recs[0]["expected_value"] == pytest.approx(1.2e13) and recs[0]["unit"] == "vg/mL"

def test_loq_rule_R5():
    recs = er.expected_values(os.path.join(INP, "TC06_empower_SEC.csv"), er.load_spec("INT-EMP-SEC-01"))
    hmw = next(r for r in recs if r["test_code"] == "SEC_HMW")
    assert hmw["expected_value"] is None and hmw["expected_text"] == "<0.1"

def test_spec_v10_rejects_upgraded_export():
    with pytest.raises(er.SpecViolation):
        er.expected_values(os.path.join(INP, "TC11_empower_after_upgrade.csv"), er.load_spec("INT-EMP-SEC-01"))

def test_spec_v11_upgraded_export_matches_pre_upgrade():
    v10 = er.load_spec("INT-EMP-SEC-01"); v11 = er.load_spec("INT-EMP-SEC-01", {"spec_version": "1.1", "column_aliases": {"Area %": "% Area"}})
    a = er.expected_values(os.path.join(INP, "TC12_empower_before_upgrade.csv"), v10)
    b = er.expected_values(os.path.join(INP, "TC11_empower_after_upgrade.csv"), v11)
    key = lambda r: (r["sample_id"], r["test_code"], r["expected_value"])
    assert [key(r) for r in a] == [key(r) for r in b]

def test_checker_detects_platform_defects_in_run1():
    rep = vt.verify("actual_results_run1.csv")
    assert set(rep[rep.result == "FAIL"].test_id) == {"TC01", "TC06"}

def test_checker_passes_run2_after_fix():
    assert (vt.verify("actual_results_run2_after_fix.csv").result == "PASS").all()
