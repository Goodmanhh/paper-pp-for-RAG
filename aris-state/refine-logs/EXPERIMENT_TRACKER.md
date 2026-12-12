# Experiment Tracker

| ID | Block | System | Status | Notes |
|----|-------|--------|--------|-------|
| R001 | B0 | HNSW sanity | DONE | `hnsw_sanity.json` n=100 |
| R002 | B0 | CKKS sanity | DONE | `ckks_sanity.json` n=40 |
| R003 | B0 | LWE-PIR sanity | DONE | `lwe_pir_sanity.json` n=100 |
| R004 | B1 | HNSW main | DONE | dense, **n=5000**, Recall@10=0.978 |
| R005 | B1 | CKKS main | DONE | dense, **n=2000**, E2E 18.47 s |
| R006 | B1 | LWE-PIR main | DONE | dense, **n=5000**, server 6.39 ms |
| R007 | B2 | HNSW/CKKS scale | DONE | n∈{100,200,300,500,1000,2000} + HNSW n=5000 |
| R008 | B3 | HNSW ef sweep | DONE | ef∈{50,100,200,400} @ n=5000 |
| R009 | B3 | CKKS poly sweep | DONE | poly∈{8192,16384} @ n=80 |
| R010 | B4 | Real-data marker | DONE | not re-run this call; already complete |
