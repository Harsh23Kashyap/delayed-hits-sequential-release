"""Check a saved Z comparison against the site's data.json: provenance, claim ids and every case value."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASE_KEYS = ("z", "objects", "delta", "delta_ci95", "discordant_objects_batch", "ri_batch", "ri_sequential", "added_queueing_latency", "verdict")


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("schema") != 1 or exp.get("kind") != "z-comparison":
        problems.append("not a schema 1 z-comparison export")
    if exp.get("data_sha256") != data["data_sha256"] or exp.get("package_version") != data["package_version"]:
        problems.append("provenance does not match data.json")
    if not exp.get("exported_at"):
        problems.append("missing exported_at")
    cases = {c["z"]: c for c in data["cases"]}
    want_ids = set()
    for role in ("chosen", "compared"):
        got = exp.get(role) or {}
        src = cases.get(got.get("z"))
        if src is None:
            problems.append(f"{role}: Z {got.get('z')} is not a saved case")
            continue
        want_ids.update(src["claim_ids"])
        for k in CASE_KEYS:
            if got.get(k) != src[k]:
                problems.append(f"{role} Z={src['z']}: {k} differs from data.json")
    if exp.get("chosen", {}).get("z") == exp.get("compared", {}).get("z"):
        problems.append("chosen and compared are the same Z")
    known = {c["id"] for c in data["claims"]}
    if sorted(want_ids) != exp.get("claim_ids") or not want_ids <= known:
        problems.append(f"claim_ids {exp.get('claim_ids')} do not match the cases ({sorted(want_ids)})")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
