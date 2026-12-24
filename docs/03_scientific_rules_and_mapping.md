# 03 · Scientific rules and mapping specifications (the content I own)

## Rules (applied in every spec and in my reference calculator)
| Rule | Rule text | Why it matters scientifically | Test case |
|---|---|---|---|
| R1 | Reportable = mean of replicate injections / wells, per method | The method defines the reportable, not the software | TC03 |
| R2 | Convert units **before** rounding (fraction→%, copies/µL→vg/mL) | Order-of-magnitude errors are the most damaging transfer error | TC04, TC05 |
| R3 | Round **once**, at the reportable step, **ROUND HALF-UP** | Many platforms/languages default to half-even (2.25 → 2.2); intermediate rounding shifts results (98.05 → 98.0) | TC01, TC02 |
| R4 | Titer to 3 significant figures | Matches method precision | TC05 |
| R5 | Value < LOQ → text (e.g. `<0.1`), never a number | A number below LOQ is not quantitative and can be trended wrongly | TC06 |
| R6 | Only sample rows are reportable; reference standards are assay controls | Prevents control results being reported as product results | TC09 |
| R7 | Sample ID trimmed and must exist in LIMS worklist; no auto-creation | Unmatched IDs must be visible, never silently dropped or created | TC10 |
| R8 | Highest Result Version is reportable; superseded kept for audit trail | Reprocessing (manual integration) changes the result | Production check |
| R9 | System-suitability / assay-validity status travels with the result | Invalid runs must not be RBE-eligible | TC08 |
| — | OOS results transfer unaltered | The OOS process starts from LIMS | TC07 |
| — | A file that does not match the spec is rejected, not guessed | Software upgrades can rename fields | TC11, TC12 |

## INT-EMP-SEC-01 – Empower 3 SEC-HPLC (method QCM-0101)
| Empower field | LIMS field | Rules |
|---|---|---|
| SampleName | sample_id | R7 |
| Sample Type = Unknown | – | R6 |
| Peak Name = Main, % Area | SEC_MAIN (%, 1 dp) | R1, R3 |
| Peak Name = HMW, % Area | SEC_HMW (%, 1 dp; LOQ 0.1 → `<0.1`) | R1, R3, R5 |
| Result Version | source_version | R8 |
| System Suitability | sst_status | R9 |

## INT-SMP-POT-01 – SoftMax Pro cell-based potency (QCM-0205)
| Field | LIMS field | Rules |
|---|---|---|
| Relative Potency (fraction) | POTENCY (%, 0 dp) | R2 (×100), R3 |
| Parallelism | sst_status | R9 |
| Reference rows (EC50) | not transferred; trended as assay control | R6 |

## INT-DDP-VG-01 – QX Manager ddPCR titer (QCM-0310)
| Field | LIMS field | Rules |
|---|---|---|
| Conc(copies/µL) × dilution × reaction factor × 1000 µL/mL | VG_TITER (vg/mL, 3 s.f.) | R1, R2, R4 |

Machine-readable versions: `part1_scientific_content_and_verification/1_mapping_specifications/*.yaml`.
