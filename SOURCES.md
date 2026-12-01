# Sources

All checked 2026-12-01.

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Justine Sherry homepage | https://www.justinesherry.com/ | fetched 2026-12-01 | not stated | title, contact, instructions for people who want to join the group, leave status, research highlights |
| CMU CSD directory page | https://csd.cmu.edu/people/faculty/justine-sherry | fetched 2026-12-01 | not stated | title, department, office, email, Fall 2026 courses |
| Paper: Caching with Delayed Hits (SIGCOMM 2020) | https://justinesherry.com/papers/atre-sigcomm20.pdf | DOI 10.1145/3387514.3405883; PDF sha256 41b5b0674ae896df2166daf2bf9e838a42858e74e6e62207a759471f907f093f | ACM copyright held by the authors; personal-use notice on page 1 | method, evaluation, limitations, reported numbers |
| Artifact repo cmu-snap/Delayed-Hits | https://github.com/cmu-snap/Delayed-Hits | commit 450e6f0d1b44229f37838709cf99094634efb300 | The Clear BSD License, Copyright (c) 2020 Carnegie Mellon University | reference for the LRU-MAD code path (`caching/src/cache_lru_aggdelay.cpp`) and the trace format |
| Example trace `data/trace.csv` in the repo | same repo and commit | sha256 1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400 | repo Clear BSD license | input for the planned LRU versus LRU-MAD run |
| cereal 1.3.0 (bundled in repo `libs/`) | same repo and commit | 1.3.0 | own LICENSE file in `libs/cereal-1.3.0/` | not used |

Local copies: the PDF, its extracted text and the repo clone are in `../../cache/study-035/` (shared cache). Page renders used to read figures are in `private/paper/`.
