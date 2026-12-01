"""Pre-seal baseline on the development slice and the Section 2.4 toy sequence.

Writes results/baseline/baseline.json once; refuses to overwrite.
"""
import json
import os
import statistics
import time

from common import (CSCALE, DEV_SLICE, PKG, TRACE, TRACE_SHA256, cluster_bootstrap,
                    percentile, relative_improvement)
import dhsim
from prt import integrity

TOY_Z = (1, 5, 17, 22)
DEV_Z = (5, 20, 100)
N_BOOT = 2000


def main():
    out_path = os.path.join(PKG, "results", "baseline", "baseline.json")
    if os.path.exists(out_path):
        raise SystemExit(f"refusing to overwrite {out_path}")
    if integrity.sha256_file(TRACE) != TRACE_SHA256:
        raise SystemExit("trace sha256 mismatch")
    started = time.time()
    toy = {kind: {z: round(dhsim.toy_average(kind, z), 4) for z in TOY_Z} for kind in ("A", "B", "lru")}

    keys = dhsim.read_trace(TRACE)[DEV_SLICE[0]:DEV_SLICE[1]]
    entries = dhsim.cache_entries(keys, CSCALE)
    dev = {}
    for z in DEV_Z:
        lats = {p: dhsim.run(keys, z, p, CSCALE) for p in ("lru", "lru_mad")}
        tots = {p: dhsim.per_object_totals(keys, lats[p]) for p in lats}
        objs = sorted(tots["lru"])
        ri = relative_improvement(tots["lru"], tots["lru_mad"], objs)
        boot = cluster_bootstrap(lambda s: relative_improvement(tots["lru"], tots["lru_mad"], s), objs, N_BOOT, seed=z)
        diff = [tots["lru"][o] - tots["lru_mad"][o] for o in objs]
        dev[z] = {
            "mean_latency_lru": dhsim.mean_latency(lats["lru"]),
            "mean_latency_lru_mad": dhsim.mean_latency(lats["lru_mad"]),
            "miss_count_lru": sum(1 for l in lats["lru"] if l == z),
            "miss_count_lru_mad": sum(1 for l in lats["lru_mad"] if l == z),
            "relative_improvement": ri,
            "bootstrap_se": statistics.stdev(boot),
            "bootstrap_ci95": [percentile(boot, 0.025), percentile(boot, 0.975)],
            "objects": len(objs),
            "objects_mad_better": sum(1 for d in diff if d > 0),
            "objects_lru_better": sum(1 for d in diff if d < 0),
        }
    record = {
        "label": "actual local execution (development slice, pre-seal)",
        "trace_sha256": TRACE_SHA256,
        "dev_slice": DEV_SLICE,
        "requests": sum(1 for k in keys if k is not None),
        "cscale": CSCALE,
        "cache_entries": entries,
        "max_concurrent": dhsim.max_concurrent(keys),
        "toy_section_2_4": toy,
        "dev": dev,
        "n_boot": N_BOOT,
        "seconds": round(time.time() - started, 2),
    }
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
