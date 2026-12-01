import os
import random
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
TRACE = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "study-035", "Delayed-Hits", "data", "trace.csv"))
TRACE_SHA256 = "1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400"
DEV_SLICE = (0, 2500)
EVAL_SLICE = (2500, 5000)
CSCALE = 5

sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)


def relative_improvement(base_tot, new_tot, objs):
    b = sum(base_tot[o] for o in objs)
    n = sum(new_tot[o] for o in objs)
    return 1.0 - n / b if b else 0.0


def cluster_bootstrap(stat, objs, n_boot, seed):
    """Resample objects with replacement; return the list of statistics."""
    rng = random.Random(seed)
    objs = list(objs)
    return [stat([rng.choice(objs) for _ in objs]) for _ in range(n_boot)]


def percentile(vals, q):
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return s[idx]
