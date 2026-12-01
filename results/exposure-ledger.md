# Exposure ledger

Every look at data before the seal.

| Date | Data | Rows | What was computed | By |
|---|---|---|---|---|
| 2026-12-01 | `data/trace.csv` lines 1 to 2,500 (development slice) | 2,500 requests | LRU and LRU-MAD, batch release, Z = 5, 20, 100: mean latency, miss counts, RI, object-bootstrap SE and CI | `scripts/run_baseline.py` |
| 2026-12-01 | Section 2.4 toy sequence | 200 periods of 18 slots | static A, static B, LRU at Z = 1, 5, 17, 22 | `scripts/run_baseline.py` |
| 2026-12-01 | `data/trace.csv` lines 1 to 2,500 | 2,500 requests | maximum concurrent objects (108), cache entries (5) | `scripts/run_baseline.py` |

Not looked at before the seal: lines 2,501 to 5,000 of the trace, other than the scout stage's whole-file row and object counts (5,000 rows, 1,606 objects). No sequential-release run on any data.
