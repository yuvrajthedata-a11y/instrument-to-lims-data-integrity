# 01 · Role and RACI – who owns what

> "You lead the scientific and data-quality dimension, while infrastructure and platform administration remain with IT/OT."

| Activity | QC Scientist (Data) | QC Analysts | Lab Informatics / IT-OT | QA |
|---|---|---|---|---|
| Define reportable result, units, rounding, LOQ handling per method | **R/A** | C | I | C |
| Write / review mapping specification | **R/A** | C | C | I |
| Configure the parser in the lab bus platform to match my spec | C (spec owner) | – | **R/A** | I |
| Write interface test cases, verify field-by-field in test | **R** | C | C | **A** (approves) |
| Install, patch, back up middleware, LIMS, Empower servers | I | – | **R/A** | I |
| Daily reconciliation and triage (artifact vs. true issue) | **R/A** | C | C | I |
| Fix platform defect (retry logic, connector, network) | C | – | **R/A** | I |
| Maintain control limits and RBE rules | **R/A** | C | I | C |
| Deviation / CAPA ownership for data-integrity events | **R** | C | C | **A** |
| Change impact assessment + regression after releases | **R** (science) | – | **R** (platform) | **A** |

R = Responsible, A = Accountable, C = Consulted, I = Informed.
**Parallel with Ultragenyx:** EDA owned Fivetran, Snowflake and dbt Cloud administration; as data steward I owned the business logic, data meaning, dbt models/tests and discrepancy triage – the same split.
