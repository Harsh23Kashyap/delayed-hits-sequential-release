# Data and licenses

| Item | Source | License | Where it is used |
|---|---|---|---|
| Example trace `data/trace.csv` (5,000 requests, 1,606 objects), sha256 1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400 | https://github.com/cmu-snap/Delayed-Hits, commit 450e6f0d1b44229f37838709cf99094634efb300 | The Clear BSD License, Copyright (c) 2020 Carnegie Mellon University | Read from the shared cache by `scripts/`; not copied into this package |
| Paper "Caching with Delayed Hits", SIGCOMM 2020 | see `SOURCES.md` | publisher terms | Read only; page images kept in `private/` |
| Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/`) | this package | MIT (`LICENSE`) | Public |
| Our results (`results/`) | produced here | MIT | Public |

No artifact code is copied; `src/dhsim.py` reimplements the request path. No personal data is used.
