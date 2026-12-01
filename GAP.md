# Gap: Caching with Delayed Hits (Atre, Sherry, Wang, Berger, SIGCOMM 2020)

Quick depth, 2026-12-01. Built from the express read recorded in READ_COVERAGE.json (8 of 19 pages read, 11 skimmed) and private/notes/reading-notes.md. Nothing here comes from the skimmed pages.

## Demonstrated
- A request for an object whose fetch is still outstanding (a delayed hit) costs the remaining fetch time, so latency under a fixed hit rate depends on how requests cluster in time. Hit-rate-based estimates for LRU understate true latency by 14% to 63% in switch caches and 22% to 36% in CDNs (introduction).
- LRU-MAD ranks objects by estimated aggregate delay per miss window divided by time since last access (Algorithm 1, page 8). On a C++ CDN prototype with a 243M-request trace it lowers mean latency against LRU by 12.4%, 14.7% and 18.3% for three origins (Figure 14). In trace-driven simulation (CDN, CAIDA network, storage traces) X-MAD beats X at almost every Z, with gains that grow with Z over the millisecond range (Figures 16 to 18).
- Assumptions: discrete time slots, instantaneous cache operations, deterministic fetch latency Z, unit object size, and every queued delayed hit released at once when the fetch completes (Sections 5.2 and 6).

## Reproducible here
- The simulator request path is small and the repo ships it under the Clear BSD License, so a pure Python reimplementation is feasible in seconds of CPU per run (FEASIBILITY.md).
- Only one input is public: the repo's anonymised 5,000-request example trace (1,606 objects). The paper's CDN, CAIDA and storage traces are not available, so magnitudes from Figures 14 to 22 cannot be checked; only the direction of LRU-MAD versus LRU can.
- The Section 2.4 toy table is fully specified as a request sequence but not as an averaging rule.

## Weakness
- The batch-release assumption. Section 6 says many systems serve queued requests one after another, which adds queueing delay. MAD's ranking and every reported gain assume batch release. This matters for the gain because the queued requests sit on bursty objects, which are exactly the ones MAD prefers to keep.
- Deterministic fetch latency: MAD's AggDelay estimate uses a fixed Z.
- The online rule has a competitive ratio of Omega(kZ) (page 8); the evaluation shows average-case gains only.

## Prior work
- The paper itself lists sequential release as an open item in Section 6 and does not evaluate it.
- Later work was not searched at quick depth. The closest work already met in the reading is the authors' own belady-ad and BELATEDLY (same paper, Sections 3 and 4), which share the batch-release model.

## Outcomes
- Useful: under sequential release, LRU-MAD's relative gain over LRU is measurably larger (or smaller) than under batch release on the held-out half of the example trace, with the CI clear of zero.
- Tie: the difference sits inside the plus or minus 4 percentage point margin fixed in PROTOCOL.md.
- Failure: the CI is wider than the precision floor, fewer than 20 objects separate the two policies, or the mechanism check fails; any of these is reported as inconclusive, not as support.
