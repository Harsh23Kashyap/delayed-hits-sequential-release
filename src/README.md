# src

`dhsim.py`: delayed-hits cache simulator, standard library only. It reimplements the request path of the authors' C++ simulator (penalised insertions, miss cost Z, insertion at fetch completion, one fully associative set) with LRU and LRU-MAD, and two release rules: `batch` (the paper's) and `sequential` (the k-th queued request waits k more timesteps).

Tests: `environment/.venv/bin/pytest -q tests` from the package folder.
