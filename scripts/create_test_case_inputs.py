"""Creates the small, purpose-built instrument files used as interface test-case inputs (synthetic)."""
import os, shutil, glob, pandas as pd
T = os.path.join(os.path.dirname(__file__), "..", "part1_scientific_content_and_verification", "3_interface_test_cases", "inputs")

def sec(name, mains, hmws, sid, sst="Pass", stype="Unknown"):
    rows = []
    for i, (m, h) in enumerate(zip(mains, hmws), 1):
        for pk, v in (("Main", m), ("HMW", h), ("LMW", round(100 - m - h, 3))):
            rows.append({"Sample Set ID": f"SS-{name}", "SampleName": sid, "Sample Type": stype, "Inj": i, "Peak Name": pk,
                         "% Area": v, "Result Id": f"R-{name}-{i}{pk}", "Result Version": 1, "Processing Method": "SEC_QCM0101_v3",
                         "Date Acquired": "2025-08-20 10:00:00", "System Suitability": sst})
    pd.DataFrame(rows).to_csv(f"{T}/{name}_empower_SEC.csv", index=False)

sec("TC01", [97.0, 97.0, 97.0], [2.2, 2.3, 2.25], "S-TC-0001")             # HMW mean 2.25 -> 2.3 (half-up)
sec("TC02", [98.04, 98.04, 98.07], [1.0, 1.0, 1.0], "S-TC-0002")          # mean 98.05 -> 98.1 (round once)
sec("TC03", [98.0, 98.2, 98.4], [1.0, 1.1, 1.2], "S-TC-0003")             # mean of 3 injections
sec("TC06", [99.9, 99.9, 99.9], [0.05, 0.05, 0.05], "S-TC-0006")          # HMW < LOQ 0.1
sec("TC07", [94.6, 94.6, 94.6], [2.0, 2.0, 2.0], "S-TC-0007")             # OOS must transfer
sec("TC08", [98.0, 98.0, 98.0], [1.0, 1.0, 1.0], "S-TC-0008", sst="Fail")  # SST flag must travel
sec("TC09", [98.6, 98.6, 98.6], [1.0, 1.0, 1.0], "RS-MAB-2024A", stype="Standard")  # standard not reportable
sec("TC10", [98.0, 98.0, 98.0], [1.0, 1.0, 1.0], " S-TC-0010 ")           # whitespace in sample ID
pd.DataFrame([{"Plate ID": "PL-TC04", "Sample": "S-TC-0004", "Sample Type": "Test", "EC50 (ng/mL)": None,
               "Relative Potency": 0.9849, "Parallelism": "Pass", "Read Time": "2025-08-20 14:00:00"}]).to_csv(f"{T}/TC04_platereader_POT.csv", index=False)
pd.DataFrame([{"Run ID": "DD-TC05", "Sample": "S-TC-0005", "Well": w, "Conc(copies/uL)": 12000.0, "Dilution Factor": 1000,
               "Reaction-to-Sample Factor": 1000, "Acquired": "2025-08-20 16:00:00"} for w in ("A01", "A02")]).to_csv(f"{T}/TC05_ddpcr_TITER.csv", index=False)
base = sorted(glob.glob(os.path.join(T, "..", "..", "4_production_verification", "instrument_exports", "empower_SEC_2*.csv")))[0]
shutil.copy(base, f"{T}/TC12_empower_before_upgrade.csv")
print("test inputs:", sorted(os.listdir(T)))
