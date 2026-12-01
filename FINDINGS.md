# Findings: sequential release of delayed hits and LRU-MAD's gain over LRU

Paper: "Caching with Delayed Hits" (Atre, Sherry, Wang, Berger, SIGCOMM 2020). Study package study-035, quick depth, 2026-12-01.

## Primary result
Evidence label: `actual local execution` of the sealed protocol (PROTOCOL.md, sealed before the run).

On the held-out half of the repo's example trace (lines 2,501 to 5,000: 2,500 requests to 931 objects, 6 cache entries) at Z = 20, serving queued delayed hits one per timestep instead of all at once raised LRU-MAD's relative latency improvement over LRU by delta = 0.0029. The 95% object-bootstrap CI was 0.0007 to 0.0055 (2,000 resamples), so it lies above 0. By the sealed rule this supports the hypothesis that the gain grows under sequential release.

- Control, same slice and Z: under batch release (the paper's rule), LRU-MAD improved on LRU by RI = 0.0224. Under sequential release it improved by RI = 0.0253.
- Mean latency per request at Z = 20: LRU 14.87 batch and 15.58 sequential; LRU-MAD 14.54 batch and 15.18 sequential.
- Mechanism check passed. Sequential release added 1,613 timesteps of queueing latency for LRU-MAD and 1,766 for LRU.
- Discordant objects (batch totals differ between the two policies): 25 of 931, above the floor of 20.
- CI half-width about 0.0024, inside the precision floor of 0.04.

The effect is small. The observed delta of 0.0029 is about one sixteenth of the planned minimum detectable effect, 0.046. The CI excludes 0 because the bootstrap SE came out at 0.0012, far below the conservative development-slice bound of 0.0162. The result clears the sealed rule on this one slice. It does not show an effect that matters in practice.

## Secondary results (descriptive, do not change the verdict)
- Z = 5: delta 0.0018, CI -0.0006 to 0.0040, 26 discordant objects. Tie (CI inside the plus or minus 0.04 margin).
- Z = 100: delta 0.0005, CI -0.0002 to 0.0019. Inconclusive, because only 17 objects were discordant, below the floor of 20.
- The mechanism check passed at both.

## Checks on the result
- Separate validator (`validate/validate_eval.py`, imports nothing from the simulator): 44 of 44 checks passed and 6 of 6 planted corruptions were rejected. It recomputed RI, delta, added queueing latency and the verdict at all 3 Z values from integer latency totals. Evidence label: `separately implemented local validation`.
- Clean rerun from copied sealed files: 52 of 52 compared fields matched exactly. Evidence label: `clean rerun`.
- The validator could not recompute the bootstrap CI, the SE or the discordant counts, because per-object totals were not saved.

## Baseline fidelity (what matched and what failed)
- Development slice (lines 1 to 2,500, 903 objects, 5 cache entries): LRU-MAD had lower mean latency than LRU at 3 of 3 Z values (RI 0.033, 0.051, 0.050 at Z = 5, 20, 100). Same direction as the paper's Figures 16 to 18. Our gains of 3% to 5% are smaller than the paper's 10% to 35% on its own, far larger traces. Magnitude was not part of the tolerance.
- Section 2.4 toy example: the winning policy matched at 4 of 4 Z values. The cell values failed: 0 of 12 were within 0.05 ms of the printed table. The paper does not state its averaging rule. We fixed one before running and did not tune it afterwards. No claim depends on these values.

## Limits
- One public trace of 5,000 requests and 1,606 objects. The paper's CDN, CAIDA and storage traces are not public and were not used.
- Z values of 5 to 100 timesteps, against the paper's thousands to millions. One fully associative set, not the paper's 64-way sets.
- The simulator is our Python reimplementation of the authors' C++ request path. Its equality with the compiled C++ binary on the same trace has not been checked.
- The object bootstrap ignores interaction between objects through the shared cache.
- This tests a release rule the paper names as a limitation (Section 6). It does not contradict the paper's results, which all use batch release.

## Unrun
- Cross-check against the authors' C++ simulator on a scratch copy (full 5,000-request trace, so compare with a full-trace Python run): `command cp -R <workspace>/cache/study-035/Delayed-Hits /tmp/dh-build && cd /tmp/dh-build && sed -i '' 's/^add_subdirectory(belatedly)/# add_subdirectory(belatedly)/' CMakeLists.txt && mkdir -p build && cd build && cmake .. && make cache_lru cache_lru_aggdelay && ./bin/cache_lru --trace ../data/trace.csv --cscale 5 --zfactor 20 && ./bin/cache_lru_aggdelay --trace ../data/trace.csv --cscale 5 --zfactor 20`
- Rerun of the baseline runner on the development slice. Its trace path is relative to the package, so it needs a copy at the original depth.
- Candidates 2 and 3 in IDEAS.md (latency jitter, randomised eviction), and a novelty search of later work.
