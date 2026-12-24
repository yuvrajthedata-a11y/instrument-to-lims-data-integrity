"""Reference calculator – MY verification tool (not part of the transfer path).

It applies the approved mapping-specification rules (reportable rule, unit conversion,
rounding, LOQ handling) to raw instrument exports and produces the EXPECTED LIMS value.
The lab bus platform (configured and administered by Lab Informatics / IT-OT) produces the
ACTUAL LIMS value. Verification = expected vs. actual.

Rules implemented (see docs/03_scientific_rules_and_mapping.md):
  R1 Reportable = mean of replicate injections/wells (unrounded)       – per method
  R2 Unit conversion before rounding                                   – per spec
  R3 Round ONCE, at the reportable step, ROUND HALF-UP                 – GMP reporting convention
  R4 Titer reported to 3 significant figures                           – per method
  R5 Value < LOQ -> report text (e.g. "<0.1"), never a number           – per method
  R6 Only sample rows (Unknown/Test) are reportable; standards are assay controls
  R7 Sample ID trimmed; must exist in LIMS worklist
  R8 Highest Result Version is the reportable (reprocessing)
  R9 System-suitability / assay-validity status travels with the result
"""
import os
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd, yaml

SPEC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "1_mapping_specifications")

class SpecViolation(Exception):
    """File does not conform to the approved specification -> must be rejected, never guessed."""

def round_half_up(value: float, decimals: int) -> float:                       # R3
    return float(Decimal(str(value)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))

def round_sig(value: float, sig: int = 3) -> float:                             # R4
    return float(f"{Decimal(str(value)):.{sig - 1}e}") if value else 0.0

def convert(values: pd.Series, rows: pd.DataFrame, transform: str) -> pd.Series:  # R2
    if transform == "none":
        return values
    if transform == "multiply_100":                    # fraction -> %
        return values * 100
    if transform == "ddpcr_to_vg_per_ml":              # copies/uL x dilution x reaction factor x 1000 uL/mL
        return values * rows["Dilution Factor"] * rows["Reaction-to-Sample Factor"] * 1000
    raise SpecViolation(f"Unknown transform {transform}")

def load_spec(interface_id: str, version_override: dict | None = None) -> dict:
    for f in os.listdir(SPEC_DIR):
        if f.startswith(interface_id) and f.endswith(".yaml"):
            spec = yaml.safe_load(open(os.path.join(SPEC_DIR, f)))
            spec.update(version_override or {})
            return spec
    raise FileNotFoundError(interface_id)

def test_definitions() -> pd.DataFrame:
    return pd.read_csv(os.path.join(SPEC_DIR, "lims_test_definitions.csv")).set_index("test_code")

def read_export(path: str, spec: dict) -> pd.DataFrame:
    df = pd.read_csv(path).rename(columns=spec.get("column_aliases") or {})
    missing = [c for c in spec["required_columns"] if c not in df.columns]
    if missing:
        raise SpecViolation(f"required column(s) missing {missing} for {spec['interface_id']} v{spec['spec_version']}")
    if spec.get("sample_type_column"):                                           # R6
        df = df[df[spec["sample_type_column"]].isin(spec["include_sample_types"])]
    return df

def expected_values(path: str, spec: dict) -> list[dict]:
    df, defs, out = read_export(path, spec), test_definitions(), []
    for r in spec["results"]:
        td, sub = defs.loc[r["test_code"]], df
        for col, val in (r.get("row_filter") or {}).items():
            sub = sub[sub[col] == val]
        for sid, g in sub.groupby(spec["sample_id_column"]):
            if spec.get("version_column"):                                       # R8
                g = g[g[spec["version_column"]] == g[spec["version_column"]].max()]
            raw = float(convert(g[r["value_column"]].astype(float), g, r["transform"]).mean())   # R1, R2
            value = round_sig(raw) if r["rounding"] == "significant_figures_3" else round_half_up(raw, int(td.decimals))
            text = None
            if pd.notna(td.loq) and raw < float(td.loq):                         # R5
                value, text = None, r.get("below_loq_text", "<LOQ")
            ss = spec.get("system_suitability_column")
            out.append({"sample_id": str(sid).strip(), "test_code": r["test_code"],          # R7
                        "expected_value": value, "expected_text": text, "unit": td.unit,
                        "expected_sst": "Pass" if not ss or (g[ss] == "Pass").all() else "Fail",   # R9
                        "unrounded_value": raw})
    return out
