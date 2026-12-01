"""Independent validator for results/eval/evaluation.json.

Uses only the raw output files, the trace, PROTOCOL.md rules and the paper's RI definition
(RI = 1 minus total latency of LRU-MAD over total latency of LRU). Imports nothing from src/ or scripts/.
Not recomputable here: the bootstrap CI, because per-object totals are not in the raw outputs.
"""
import copy
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE = os.path.join(PKG, "..", "..", "cache", "study-035", "Delayed-Hits", "data", "trace.csv")
EVAL = "results/eval/evaluation.json"
PROGRESS = "results/eval/progress.jsonl"
RECEIPT = "results/receipts/eval-run-1.json.gz"
FREEZE = "results/freeze.json"
TRACE_SHA = "1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400"
SLICE = (2500, 5000)
N_REQ = SLICE[1] - SLICE[0]
ZS = ("20", "5", "100")
FLOOR, MARGIN, HALF_WIDTH = 20, 0.04, 0.04
EPS = 1e-12


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def slice_objects():
    with open(TRACE) as f:
        rows = [line.strip().split(";") for line in f if line.strip()]
    return rows, {r[1] for r in rows[SLICE[0]:SLICE[1]]}


def classify(r):
    lo, hi = r["delta_ci95"]
    if r["discordant_objects_batch"] < FLOOR:
        return "inconclusive"
    if max(r["delta"] - lo, hi - r["delta"]) > HALF_WIDTH:
        return "inconclusive"
    if lo > 0:
        return "supports"
    if hi < 0:
        return "refutes"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def check_doc(doc, n_objects):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("slice is lines 2,501 to 5,000", doc.get("eval_slice") == list(SLICE), str(doc.get("eval_slice")))
    add("primary Z is 20", doc.get("primary_z") == 20)
    res = doc.get("results", {})
    add("result keys are exactly Z 20, 5, 100 in that order", list(res) == list(ZS), str(list(res)))
    recomputed = {}
    for z in ZS:
        r = res.get(z)
        if r is None:
            add(f"Z={z} present", False)
            continue
        add(f"Z={z} z field matches key", r.get("z") == int(z), str(r.get("z")))
        add(f"Z={z} objects equals distinct objects in slice ({n_objects})", r.get("objects") == n_objects, str(r.get("objects")))
        ml = r["mean_latency"]
        tot = {k: ml[k] * N_REQ for k in ml}
        add(f"Z={z} totals are integers", all(abs(v - round(v)) < 1e-6 for v in tot.values()))
        tot = {k: round(v) for k, v in tot.items()}
        ri_b = 1 - tot["batch/lru_mad"] / tot["batch/lru"]
        ri_s = 1 - tot["sequential/lru_mad"] / tot["sequential/lru"]
        delta = ri_s - ri_b
        add(f"Z={z} ri_batch recomputed", abs(ri_b - r["ri_batch"]) < EPS, f"{ri_b} vs {r['ri_batch']}")
        add(f"Z={z} ri_sequential recomputed", abs(ri_s - r["ri_sequential"]) < EPS, f"{ri_s} vs {r['ri_sequential']}")
        add(f"Z={z} delta recomputed", abs(delta - r["delta"]) < EPS, f"{delta} vs {r['delta']}")
        add_lru = tot["sequential/lru"] - tot["batch/lru"]
        add_mad = tot["sequential/lru_mad"] - tot["batch/lru_mad"]
        aq = r["added_queueing_latency"]
        add(f"Z={z} added queueing latency recomputed", aq == {"lru": add_lru, "lru_mad": add_mad}, f"{add_lru}, {add_mad} vs {aq}")
        add(f"Z={z} sequential never faster than batch", add_lru >= 0 and add_mad >= 0)
        add(f"Z={z} mechanism flag matches", r["mechanism_check_pass"] == (add_mad < add_lru))
        lo, hi = r["delta_ci95"]
        add(f"Z={z} CI contains point estimate", lo <= r["delta"] <= hi, f"{lo}, {r['delta']}, {hi}")
        add(f"Z={z} discordant count within objects", 0 <= r["discordant_objects_batch"] <= r["objects"])
        want = classify(r)
        add(f"Z={z} verdict matches protocol rule ({want})", r["verdict"].split(" ")[0] == want, r["verdict"])
        recomputed[z] = {"ri_batch": ri_b, "ri_sequential": ri_s, "delta": delta,
                         "added_queueing_latency": {"lru": add_lru, "lru_mad": add_mad}, "verdict": want}
    return checks, recomputed


def main():
    os.chdir(PKG)
    with open(EVAL) as f:
        doc = json.load(f)
    rows, objs = slice_objects()
    checks, recomputed = check_doc(doc, len(objs))
    extra = []
    extra.append({"name": "trace sha256 matches PROTOCOL.md", "ok": sha(TRACE) == TRACE_SHA, "detail": sha(TRACE)})
    extra.append({"name": "trace has 5,000 requests, one per timestep", "ok": len(rows) == 5000 and all(int(r[0]) == i for i, r in enumerate(rows))})
    with gzip.open(RECEIPT, "rt") as f:
        rec = json.load(f)
    extra.append({"name": "receipt exit 0 and stdout equals evaluation.json", "ok": rec["returncode"] == 0 and json.loads(rec["stdout"]) == doc})
    with open(FREEZE) as f:
        frz = json.load(f)["files"]
    bad = [p for p, h in frz.items() if sha(p) != h]
    extra.append({"name": f"sealed file hashes unchanged ({len(frz)} files)", "ok": not bad, "detail": ", ".join(bad)})
    with open(PROGRESS) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    extra.append({"name": "progress log has one done line per Z", "ok": sorted(str(p["z"]) for p in prog if p.get("done")) == sorted(ZS)})
    checks = extra + checks

    def mutate(fn):
        d = copy.deepcopy(doc)
        fn(d)
        c, _ = check_doc(d, len(objs))
        return not all(x["ok"] for x in c)

    def reorder(d):
        r = d["results"]
        d["results"] = {"5": r["5"], "20": r["20"], "100": r["100"]}

    def reorder_swap_arms(d):
        r = d["results"]["20"]
        r["ri_batch"], r["ri_sequential"] = r["ri_sequential"], r["ri_batch"]

    def score(d):
        d["results"]["20"]["delta"] += 0.001

    def membership(d):
        d["results"]["20"]["objects"] -= 1

    def membership_drop(d):
        del d["results"]["100"]

    def label(d):
        d["results"]["100"]["verdict"] = "supports hypothesis (sequential gain larger)"

    corruption = [{"name": n, "rejected": mutate(fn)} for n, fn in [
        ("reorder Z blocks", reorder), ("swap batch and sequential RI at Z=20", reorder_swap_arms),
        ("change primary delta by 0.001", score), ("change object count at Z=20", membership),
        ("drop Z=100 from results", membership_drop), ("flip Z=100 verdict to supports", label)]]
    out = {
        "validator": "validate/validate_eval.py",
        "inputs": {p: sha(p) for p in (EVAL, PROGRESS, RECEIPT, FREEZE)},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption),
        "checks": checks,
        "corruption_tests": corruption,
        "recomputed": {"primary_endpoint": recomputed.get("20", {}).get("delta"), "per_z": recomputed},
        "not_recomputed": ["delta_ci95 and delta_bootstrap_se (per-object totals not in raw outputs)",
                           "discordant_objects_batch (needs per-object totals)", "cache_entries"],
    }
    dest = os.path.join(PKG, "results", "eval-validation.json")
    with open(dest, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruption": corruption, "primary": out["recomputed"]["primary_endpoint"]}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
