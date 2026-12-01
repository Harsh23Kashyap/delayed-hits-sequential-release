# Paper selection: Justine Sherry (CMU)

Checked 2026-12-01. Quick depth (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No pre-screen file exists at `tracker/eligibility/justine-sherry-cmu.json`, so nothing was inherited. The first candidate passed, so the second slot was not used.

Source of the shortlist: the "Research Highlights" list on https://www.justinesherry.com/ names four papers: Delayed Hits (SIGCOMM 2020), Ensō (OSDI 2023), BBR (Un)Fairness (IMC 2019), Pigasus (OSDI 2020). Ensō and Pigasus need NIC or FPGA hardware, and the BBR study measures live congestion control, so all three fall under the card's exclusions (no hardware builds, no live network measurement, no wall-clock throughput claims). Delayed Hits is a trace-driven simulation study and was checked first.

## Candidate 1: Caching with Delayed Hits (chosen)

- Venue and year: ACM SIGCOMM 2020, DOI 10.1145/3387514.3405883
- Authors (from page 1 of the PDF): Nirav Atre (Carnegie Mellon University), Justine Sherry (Carnegie Mellon University), Weina Wang (Carnegie Mellon University), Daniel S. Berger (Microsoft Research). Sherry is second author; Atre was her PhD student (listed as an alumnus on her homepage, PhD 2024).
- Open-access PDF: https://justinesherry.com/papers/atre-sigcomm20.pdf (19 pages, sha256 41b5b0674ae896df2166daf2bf9e838a42858e74e6e62207a759471f907f093f)
- Code: https://github.com/cmu-snap/Delayed-Hits at commit 450e6f0d1b44229f37838709cf99094634efb300. LICENSE file read: "The Clear BSD License, Copyright (c) 2020 Carnegie Mellon University". Bundled `libs/cereal-1.3.0` carries its own LICENSE.
- Data: the repo ships `data/trace.csv`, described in the README as an example anonymized trace of 5K requests (5,000 rows, 1,606 distinct object IDs, format `timestamp;object_id`). It sits under the repo's Clear BSD license. The paper's own traces (a production CDN trace, CAIDA Equinix 10G packet traces, a Microsoft networked file system trace) are not shipped; CAIDA needs a signed access agreement and the CDN trace is not public, so none is used.

### Feasibility gate
- Authorship: pass. Sherry is a co-author with a CMU affiliation on the paper itself.
- Access: pass. Free PDF on her official site.
- Artifact: partial. The released simulator is C++17 with CMake and Boost `program_options`; BELATEDLY also needs Gurobi, which needs a license. That is a compile-from-source toolchain, which the card asks to avoid. The mechanism to reproduce is small and fully specified: Algorithm 1 (page 8) plus `caching/src/cache_lru_aggdelay.cpp` (191 lines). Plan: reimplement the delayed-hits simulator with LRU and LRU-MAD in pure Python (standard library plus numpy, pip only), crediting the Clear BSD source. No Boost, no Gurobi, no BELATEDLY.
- Data: pass at reduced scope. Two public inputs: (a) the shipped 5K-request trace, and (b) the fully specified toy request sequence of Section 2.4 (cache size 1, objects A and B, Z in {1, 5, 17, 22}), for which the paper prints exact average latencies for three policies.
- Compute fit: pass. A Python LRU or LRU-MAD run over 5,000 requests at one Z value is seconds of CPU on an Apple laptop; a sweep of Z from 1 to 10K stays well under 30 minutes. No timing claims are made; latency is counted in simulator timesteps, as in the paper.
- Scale: pass with a caveat. Z is the ratio of fetch latency to request inter-arrival, so the effect is defined at any trace length. Whether a 5,000-request trace with 1,606 objects is bursty enough to show the paper's LRU-MAD gain is unknown until run; the Section 2.4 example does not depend on that.

### Substance scores
- Scientific value: 24 of 30. Names a cache outcome (the delayed hit) that standard hit-rate models ignore, and shows that hit-rate-optimal Belady is not latency-optimal.
- Centrality to the professor: 21 of 25. Listed first under her homepage Research Highlights; second author.
- Headroom: 14 of 20. Section 6 lists open items that a small study can probe: variable backing-store latency, sequential release of queued requests, poor competitive ratio of MAD, randomized policies.
- Scale invariance: 11 of 15. The Z-normalised model transfers to a small trace; the size of the gain depends on burstiness, which a small trace may lack.
- Application and fit: 8 of 10. Harsh's systems background fits a trace-driven cache simulator; the study needs no hardware.
- Total: 78 of 100.

### Reproduction target
1. Section 2.4 example table (page 4): average latency for "Cache Bursty, A", "Cache Paced, B" and LRU at Z = 1, 5, 17, 22. Exact reported values are in `private/notes/reading-notes.md`.
2. LRU-MAD versus LRU relative latency improvement as Z grows, on the shipped trace, compared in direction (not magnitude) with Figures 16 to 18.

## Winner
Chosen: "Caching with Delayed Hits" (Atre, Sherry, Wang, Berger, SIGCOMM 2020). It was the first candidate checked and it passes the gate once the simulator is reimplemented in Python; its primary experiments are trace-driven simulations that run in seconds on a CPU with public inputs.
