# Feasibility

Checked 2026-12-01 on the Apple laptop (darwin, arm64).

## Tools
- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv for the environment (system python3 is 3.14.6 and is not used for runs).
- pytest 8.4.2, pinned in `environment/pyproject.toml`, locked in `environment/uv.lock` (7 packages). The simulator uses the standard library only.

## Install commands used
```
cd environment
uv lock
uv sync
```

## Inputs
- `cmu-snap/Delayed-Hits` at commit 450e6f0d1b44229f37838709cf99094634efb300, Clear BSD License, cloned into `../../cache/study-035/Delayed-Hits` by the scout stage. Read, not built.
- `data/trace.csv` from that commit, sha256 1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400; both runners refuse to start on a mismatch.

## Preflight
- `environment/.venv/bin/pytest -q tests`: 12 passed (simulator semantics against hand-computed cases, MAD record against Algorithm 1, runner seal and overwrite refusal).
- Baseline on the development slice: 2.67 s wall time for the toy table plus 6 trace simulations and 6,000 bootstrap resamples. The sealed evaluation runs 12 simulations on 2,500 requests plus 6,000 resamples, so it fits well inside a minute; it does not need `prt heavy` but should go through it anyway for the lock.
- Disk: package working data under 1 MB.

## Not done
- Building the authors' C++ simulator to cross-check our Python against it line for line. Boost is present under /opt/homebrew/include and cmake is installed, but a CMake build is outside this stage's time box and the card's no-build preference. Exact command recorded under Unrun in PROTOCOL.md.
