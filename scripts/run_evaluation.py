"""Sealed evaluation: batch versus sequential release of delayed hits, LRU and LRU-MAD.

Runs only on the held-out evaluation slice, only if results/freeze.json matches,
and never overwrites an existing results/eval/ output.
"""
import json
import os
import statistics
import sys
import time

from common import (CSCALE, EVAL_SLICE, PKG, TRACE, TRACE_SHA256, cluster_bootstrap,
                    percentile, relative_improvement)
import dhsim
from prt import integrity

PRIMARY_Z = 20
SECONDARY_Z = (5, 100)
N_BOOT = 2000
SEED = 20
MARGIN = 0.04
HALF_WIDTH_FLOOR = 0.04
DISCORDANT_FLOOR = 20


def classify(delta, lo, hi):
    if hi - delta > HALF_WIDTH_FLOOR or delta - lo > HALF_WIDTH_FLOOR:
        return "inconclusive (CI half-width above floor)"
    if lo > 0:
        return "supports hypothesis (sequential gain larger)"
    if hi < 0:
        return "refutes hypothesis (sequential gain smaller)"
    if -MARGIN < lo and hi < MARGIN:
        return "tie (CI inside equivalence margin)"
    return "inconclusive"


def evaluate_z(keys, z, seed):
    tots = {}
    for release in ("batch", "sequential"):
        for p in ("lru", "lru_mad"):
            tots[(release, p)] = dhsim.per_object_totals(keys, dhsim.run(keys, z, p, CSCALE, release))
    objs = sorted(tots[("batch", "lru")])

    def delta(sample):
        return (relative_improvement(tots[("sequential", "lru")], tots[("sequential", "lru_mad")], sample)
                - relative_improvement(tots[("batch", "lru")], tots[("batch", "lru_mad")], sample))

    d = delta(objs)
    boot = cluster_bootstrap(delta, objs, N_BOOT, seed)
    lo, hi = percentile(boot, 0.025), percentile(boot, 0.975)
    added = {p: sum(tots[("sequential", p)].values()) - sum(tots[("batch", p)].values()) for p in ("lru", "lru_mad")}
    discordant = sum(1 for o in objs if tots[("batch", "lru")][o] != tots[("batch", "lru_mad")][o])
    out = {
        "z": z,
        "objects": len(objs),
        "discordant_objects_batch": discordant,
        "ri_batch": relative_improvement(tots[("batch", "lru")], tots[("batch", "lru_mad")], objs),
        "ri_sequential": relative_improvement(tots[("sequential", "lru")], tots[("sequential", "lru_mad")], objs),
        "delta": d,
        "delta_bootstrap_se": statistics.stdev(boot),
        "delta_ci95": [lo, hi],
        "added_queueing_latency": added,
        "mechanism_check_pass": added["lru_mad"] < added["lru"],
        "mean_latency": {f"{r}/{p}": sum(t.values()) / sum(1 for k in keys if k is not None) for (r, p), t in tots.items()},
    }
    if discordant < DISCORDANT_FLOOR:
        out["verdict"] = "inconclusive (discordant objects below floor)"
    else:
        out["verdict"] = classify(d, lo, hi)
    return out


def main(pkg=PKG, trace=TRACE):
    problems = integrity.check_seal(pkg) if os.path.exists(os.path.join(pkg, "results", "freeze.json")) else ["no seal"]
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    out_dir = os.path.join(pkg, "results", "eval")
    out_path = os.path.join(out_dir, "evaluation.json")
    if os.path.exists(out_path):
        raise SystemExit(f"refusing to overwrite {out_path}")
    if integrity.sha256_file(trace) != TRACE_SHA256:
        raise SystemExit("trace sha256 mismatch")
    keys = dhsim.read_trace(trace)[EVAL_SLICE[0]:EVAL_SLICE[1]]
    progress = os.path.join(out_dir, "progress.jsonl")
    os.makedirs(out_dir, exist_ok=True)
    started = time.time()
    results = {}
    for z in (PRIMARY_Z,) + SECONDARY_Z:
        results[str(z)] = evaluate_z(keys, z, SEED + z)
        integrity.append_progress(progress, {"z": z, "done": True, "t": round(time.time() - started, 2)})
    record = {
        "label": "actual local execution (sealed evaluation)",
        "eval_slice": EVAL_SLICE,
        "cache_entries": dhsim.cache_entries(keys, CSCALE),
        "primary_z": PRIMARY_Z,
        "results": results,
        "seconds": round(time.time() - started, 2),
    }
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
