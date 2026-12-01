"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


CASE_FIELDS = ("z", "objects", "delta", "delta_ci95", "discordant_objects_batch", "ri_batch", "ri_sequential", "added_queueing_latency", "verdict")
CASE_CLAIMS = {"5": ["C6"], "20": ["C1", "C2", "C3", "C4", "C5"], "100": ["C6"]}


def cases_from_results():
    ev = json.load(open(os.path.join(PKG, "results", "eval", "evaluation.json")))
    return [dict({k: ev["results"][z][k] for k in CASE_FIELDS}, claim_ids=CASE_CLAIMS[z], primary=(z == str(ev["primary_z"])))
            for z in ("5", "20", "100")]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["cases"] = cases_from_results()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
