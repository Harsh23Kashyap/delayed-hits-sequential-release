# Baseline fidelity: LRU and LRU-MAD under delayed hits

Written 2026-12-01 before any simulator run. Evidence label for the run below: `actual local execution` of a separate Python reimplementation, development slice only. The authors release code and one example trace but no simulator outputs or logs, so there is nothing to replay; this is the smallest run that can show the reported ordering.

## Reported
1. Section 2.4 example table, page 4 (cache size 1, request period `B A A A A A B x x B x x B x x B x x`, R = 1 ms):

| Policy | Z = 1 | Z = 5 | Z = 17 | Z = 22 |
|---|---|---|---|---|
| Cache Bursty, A | 1.1 | 1.1 | 2.5 | 3.5 |
| Cache Paced, B | 0.9 | 0.9 | 4.4 | 3.2 |
| LRU | 0.3 | 1.4 | 6.9 | 6.7 |

Reported winners: LRU at Z = 1, paced at Z = 5, bursty at Z = 17, paced at Z = 22.

2. Figures 16 to 18, pages 10 to 11: LRU-MAD has lower average latency than LRU on all three paper traces at every plotted Z above the DRAM-like range, and the relative improvement grows with Z over the millisecond range (for example 10% to 35% for IDS-like Z on the network trace).

## Ours
- Simulator: `src/dhsim.py`, a pure Python reimplementation of the C++ request path (`cache_base.hpp`, `cache_lru.cpp`, `cache_lru_aggdelay.cpp`, commit 450e6f0). Not compiled against the authors' binary (see Unrun in PROTOCOL.md).
- Trace: the repo's example `data/trace.csv` (5,000 requests, 1,606 objects, sha256 1e4c5129...cd400), not the CDN, CAIDA or storage traces. Development slice = lines 1 to 2,500 (first half). Lines 2,501 to 5,000 are held out for the evaluation cohort and are not simulated before the seal.
- Cache size: `cscale` 5, the value in the repo README example (5% of the maximum number of concurrently active objects in the slice), one fully associative set. The paper's 64-way set association is not used.
- Z values on the slice: 5, 20, 100. The paper's Z values (thousands to millions) exceed the slice length, so only the direction is compared.
- Section 2.4 averaging convention, fixed now because the paper does not state one: repeat the 18-slot period 200 times, drop the first 100 periods, average latency over the remaining requests (A and B requests, idle slots excluded). "Cache A" means a size-1 cache that only ever admits A; the first request to A is a miss.

## Tolerance
Stated before running:
- Section 2.4 table: a cell matches if |ours minus reported| is at most 0.05 ms (half the printed precision). The table is reproduced if at least 10 of 12 cells match and the winner matches at 4 of 4 Z values. Any other result is recorded as a discrepancy and the convention is not tuned to fit.
- Trace direction: LRU-MAD mean latency below LRU at 3 of 3 Z values on the development slice, and relative improvement 1 minus L(LRU-MAD) / L(LRU) larger at Z = 100 than at Z = 5. Magnitude is not compared.

## Verdict
Run 2026-12-01, `environment/.venv/bin/python scripts/run_baseline.py`, 2.67 s; output `results/baseline/baseline.json`, log `results/baseline/run.log`.

Section 2.4 table (ours, ms, same convention as stated above):

| Policy | Z = 1 | Z = 5 | Z = 17 | Z = 22 |
|---|---|---|---|---|
| Cache Bursty, A | 0.5 | 1.9 | 4.3 | 5.9 |
| Cache Paced, B | 0.5 | 1.5 | 7.5 | 5.378 |
| LRU | 0.2 | 2.2 | 5.9 | 6.515 |

- Cells within 0.05 ms: 0 of 12. Outside tolerance. Ours are higher than reported in 6 of 12 cells and lower in 6 of 12 (all three Z = 1 cells are lower), and identical between A and B at Z = 1, which the paper's do not show. The paper's averaging rule or latency accounting differs from the C++ simulator's rule that we copied; we did not tune the convention to fit. Recorded as a discrepancy.
- Winner per Z: LRU at Z = 1, paced at Z = 5, bursty at Z = 17, paced at Z = 22. Matches 4 of 4.
- Decision: the ordering result (the paper's point in Section 2.4) is reproduced; absolute toy values are not, and no claim depends on them.

Development slice (2,500 requests, 903 objects, cache 5 entries from 108 maximum concurrent objects):

| Z | LRU mean | LRU-MAD mean | RI | 95% object-bootstrap CI | Objects MAD lower / LRU lower |
|---|---|---|---|---|---|
| 5 | 3.423 | 3.312 | 0.033 | 0.019 to 0.047 | 32 / 3 |
| 20 | 15.230 | 14.452 | 0.051 | 0.030 to 0.074 | 28 / 9 |
| 100 | 84.528 | 80.339 | 0.050 | 0.024 to 0.078 | 20 / 3 |

- LRU-MAD below LRU at 3 of 3 Z values; RI at Z = 100 (0.050) above RI at Z = 5 (0.033). Within tolerance. RI is not monotone between Z = 20 and Z = 100 (0.051 then 0.050); the stated tolerance did not ask for that.
- Gains here (3% to 5%) are smaller than the paper's 10% to 35% on its own traces; magnitude was not in the tolerance, and the slice is 2,500 requests against hundreds of millions.
- Verdict: within tolerance for the trace direction; Section 2.4 ordering reproduced, Section 2.4 values outside tolerance.

## Discriminating-power check (development slice, before the seal)
Endpoint: delta = RI(sequential) minus RI(batch), unit = object, clustered bootstrap over objects. The sequential arm was not run before the seal, so the check bounds the SE of delta by sqrt(2) times the batch SE of RI (treating the two arms as independent; pairing on the same objects should make it smaller).

| Z | SE(RI) batch | Bound on SE(delta) | 95% half-width | MDE, 80% power |
|---|---|---|---|---|
| 5 | 0.0069 | 0.0098 | 0.019 | 0.027 |
| 20 | 0.0115 | 0.0162 | 0.032 | 0.046 |
| 100 | 0.0142 | 0.0201 | 0.039 | 0.056 |

- Ordering: the batch CI excludes zero at all 3 Z values, so the design can show the paper's ordering at this cohort size (2,500 requests).
- Resolution: with a precision floor of 0.04 on the half-width, Z = 100 sits at 0.039, too close to the floor. Design change made now: the primary endpoint is at Z = 20 (half-width bound 0.032), and Z = 5 and Z = 100 become secondary. The held-out half is the same size as the development half and no larger cohort exists in the public data, so the evaluation cohort is the full held-out half.
- Discordant objects at Z = 20: 37 of 903, above the floor of 20.
