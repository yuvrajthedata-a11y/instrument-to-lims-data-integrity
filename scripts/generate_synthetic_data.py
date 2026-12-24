"""Generate SYNTHETIC QC data for the demo. No real company, product or batch data.
Creates: LIMS worklist + test definitions and instrument exports (Empower SEC-HPLC,
plate-reader potency, ddPCR titer) for 10 run days, plus a reprocessed Empower result and an
'Empower upgrade' export. The LIMS extracts in 4_production_verification/lims_extract/ are
committed synthetic files representing what the lab bus platform (IT/OT) delivered."""
import numpy as np, pandas as pd, os
np.random.seed(11)
P1 = os.path.join(os.path.dirname(__file__), "..", "part1_scientific_content_and_verification")
EXP = os.path.join(P1, "4_production_verification", "instrument_exports")
LM = os.path.join(P1, "1_mapping_specifications")
CR = os.path.join(P1, "3_interface_test_cases", "inputs")

tests = pd.DataFrame([
    # test_code, name, unit, decimals, lsl, usl, loq, method_id, instrument_software
    ["SEC_MAIN", "SEC-HPLC Main Peak", "%", 1, 95.0, None, None, "QCM-0101", "Empower 3"],
    ["SEC_HMW", "SEC-HPLC HMW Species", "%", 1, None, 3.0, 0.1, "QCM-0101", "Empower 3"],
    ["POTENCY", "Cell-Based Relative Potency", "%", 0, 70, 130, None, "QCM-0205", "SoftMax Pro"],
    ["VG_TITER", "Vector Genome Titer (ddPCR)", "vg/mL", 2, 8.0e12, 1.6e13, None, "QCM-0310", "QX Manager"],
], columns=["test_code", "test_name", "unit", "decimals", "lsl", "usl", "loq", "method_id", "instrument_software"])
tests.to_csv(f"{LM}/lims_test_definitions.csv", index=False)

products = {"MAB-01": "Monoclonal antibody", "AAV-GT-01": "AAV gene therapy"}
work, sec, pot, dd = [], [], [], []
sid = 1000
days = pd.date_range("2025-09-01", periods=10, freq="B")
for d_i, day in enumerate(days):
    ref_shift = -1.2 if d_i == 7 else 0.0           # planted: reference standard drift on day 8
    # ---- SEC-HPLC sequence (Empower) ----
    ss = f"SS-{day:%Y%m%d}-01"
    for inj in (1, 2):                               # reference standard injections (assay control)
        main = 98.6 + ref_shift + np.random.normal(0, 0.12)
        hmw = round(100 - main - 0.4, 3)
        for pk, v in (("Main", main), ("HMW", hmw), ("LMW", 100 - main - hmw)):
            sec.append([ss, "RS-MAB-2024A", "Standard", inj, pk, round(v, 3), f"R{len(sec)+50000}", 1, "SEC_QCM0101_v3", f"{day:%Y-%m-%d} 08:{10+inj:02d}:00", "Pass"])
    for k in range(3):
        sid += 1; s = f"S-25-{sid}"; prod = "MAB-01" if k < 2 else "AAV-GT-01"
        work += [[s, f"{prod}-L{sid}", prod, "Release", "SEC_MAIN"], [s, f"{prod}-L{sid}", prod, "Release", "SEC_HMW"]]
        base = 98.3 if prod == "MAB-01" else 97.2
        if d_i == 3 and k == 0: base = 94.6              # planted: true OOS (must still transfer)
        if d_i == 5 and k == 1: base = 99.62             # planted: HMW below LOQ
        name = s if not (d_i == 4 and k == 2) else s.replace("S-25-", "S-25-0")  # planted: sample-ID typo
        for inj in (1, 2, 3):
            main = base + np.random.normal(0, 0.1)
            hmw = 0.05 if base == 99.62 else round(min(2.5, 100 - main - 0.5), 3)
            for pk, v in (("Main", main), ("HMW", hmw), ("LMW", max(0, 100 - main - hmw))):
                sec.append([ss, name, "Unknown", inj, pk, round(v, 3), f"R{len(sec)+50000}", 1, "SEC_QCM0101_v3",
                            f"{day:%Y-%m-%d} {9+inj}:00:00", "Pass"])
    # ---- Potency (plate reader) ----
    plate = f"PL-{day:%Y%m%d}-A"
    ec50_ref = 12.0 * (1.35 if d_i == 7 else 1.0) * np.exp(np.random.normal(0, 0.06))
    pot.append([plate, "RS-MAB-2024A", "Reference", round(ec50_ref, 3), 1.000, "Pass", f"{day:%Y-%m-%d} 14:00:00"])
    for k in range(2):
        sid += 1; s = f"S-25-{sid}"
        work.append([s, f"MAB-01-L{sid}", "MAB-01", "Release", "POTENCY"])
        rp = np.exp(np.random.normal(0, 0.06))
        pot.append([plate, s, "Test", None, round(rp, 4), "Pass", f"{day:%Y-%m-%d} 14:00:00"])
    # ---- ddPCR (titer, AAV) ----
    sid += 1; s = f"S-25-{sid}"
    work.append([s, f"AAV-GT-01-L{sid}", "AAV-GT-01", "Release", "VG_TITER"])
    for w in ("A01", "A02"):
        conc = 1.2e13 / 1e9 * np.exp(np.random.normal(0, 0.04))   # copies/uL in reaction (x1000 dilution x1000 reaction factor x1000 uL/mL)
        dd.append([f"DD-{day:%Y%m%d}", s, w, round(conc, 2), 1000, 1000, f"{day:%Y-%m-%d} 16:00:00"])
    # write one export file per instrument per day
    day_sec = [r for r in sec if r[0] == ss]
    pd.DataFrame(day_sec, columns=["Sample Set ID", "SampleName", "Sample Type", "Inj", "Peak Name", "% Area", "Result Id",
                 "Result Version", "Processing Method", "Date Acquired", "System Suitability"]).to_csv(f"{EXP}/empower_SEC_{day:%Y%m%d}.csv", index=False)
    pd.DataFrame([r for r in pot if r[0] == plate], columns=["Plate ID", "Sample", "Sample Type", "EC50 (ng/mL)", "Relative Potency",
                 "Parallelism", "Read Time"]).to_csv(f"{EXP}/platereader_POT_{day:%Y%m%d}.csv", index=False)
    pd.DataFrame([r for r in dd if r[0] == f"DD-{day:%Y%m%d}"], columns=["Run ID", "Sample", "Well", "Conc(copies/uL)",
                 "Dilution Factor", "Reaction-to-Sample Factor", "Acquired"]).to_csv(f"{EXP}/ddpcr_TITER_{day:%Y%m%d}.csv", index=False)

pd.DataFrame(work, columns=["sample_id", "batch_id", "product_code", "study_type", "test_code"]).to_csv(f"{LM}/lims_sample_worklist.csv", index=False)
pd.DataFrame([[p, d] for p, d in products.items()], columns=["product_code", "modality"]).to_csv(f"{LM}/lims_products.csv", index=False)

# planted: reprocessing on day 6 (manual reintegration -> Result Version 2) AFTER the original transfer
d6 = pd.read_csv(f"{EXP}/empower_SEC_{days[5]:%Y%m%d}.csv")
first = d6[d6["Sample Type"] == "Unknown"]["SampleName"].iloc[0]
rep = d6[(d6.SampleName == first)].copy()
rep.loc[rep["Peak Name"] == "Main", "% Area"] += 0.45
rep.loc[rep["Peak Name"] == "HMW", "% Area"] -= 0.45
rep["Result Version"] = 2; rep["Result Id"] = rep["Result Id"].str.replace("R", "RX")
rep["Processing Method"] = "SEC_QCM0101_v3 (manual reintegration, reason: baseline)"
rep.to_csv(f"{EXP}/empower_SEC_{days[5]:%Y%m%d}_REPROCESSED.csv", index=False)

# planted: Empower software upgrade renames a column -> used for regression testing
up = pd.read_csv(f"{EXP}/empower_SEC_{days[0]:%Y%m%d}.csv").rename(columns={"% Area": "Area %"})
up.to_csv(f"{CR}/TC11_empower_after_upgrade.csv", index=False)
print("synthetic data written:", len(work), "LIMS test requests")
