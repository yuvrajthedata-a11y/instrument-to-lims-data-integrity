# 11 · Talk track (~4 minutes, use with docs/images)

1. **Problem (30 s)** – "What reaches LIMS must be exactly what left the instrument. Errors hide in rounding, units, LOQ handling, result versions and sample IDs."
2. **Ownership (30 s)** – show `architecture.png`: green = mine, grey = IT/OT. "IT/OT runs the lab bus. I own what it must do – the rules – and I prove it does it."
3. **Scientific rules (45 s)** – R1–R9: reportable, units before rounding, round once half-up, LOQ as text, versions, SST.
4. **Test cases (45 s)** – show `test_execution_summary.png`: run 1 found two real defects – half-even rounding (2.25 → 2.2) and a below-LOQ value sent as a number. Fixed by IT/OT, re-tested 12/12. Empower upgrade rejected loudly, then identical results after spec v1.1.
5. **Daily verification (45 s)** – dashboard: 92 records, 82 rounding artifacts, 8 true exceptions from 3 root causes; CAPA removed duplicates and stale versions.
6. **Control limits & RBE (30 s)** – one out-of-control run date routed 8 results to manual review; 75 of 88 RBE-eligible.
7. **Close (15 s)** – "Same split as my Ultragenyx data-steward role: EDA owned the platform, I owned the business logic and source-to-target verification."

*All data is synthetic; this is a representative demo of my approach.*
