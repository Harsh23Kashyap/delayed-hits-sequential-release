"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    ev = json.load(open(os.path.join(PKG, "results", "eval", "evaluation.json")))["results"]
    if [c["z"] for c in data["cases"]] != [5, 20, 100]:
        problems.append("cases are not Z = 5, 20, 100 in order")
    for case in data["cases"]:
        src = ev[str(case["z"])]
        for k, v in case.items():
            if k in ("claim_ids", "primary"):
                continue
            if src.get(k) != v:
                problems.append(f"case Z={case['z']} field {k} differs from evaluation.json")
        for cid in case["claim_ids"]:
            if cid not in claims:
                problems.append(f"case Z={case['z']} cites unknown claim {cid}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
