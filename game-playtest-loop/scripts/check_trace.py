"""Compare an independently recorded, deterministic game route with frozen expectations."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate key {k}")
        obj[k] = v
    return obj


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False)


def decode(raw):
    obj = json.loads(raw, object_pairs_hook=unique)
    encode(obj)  # reject NaN, Infinity and overflow
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    return obj


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def compare(plan_path, trace_path, build_path):
    raw = plan_path.read_bytes()
    plan, trace = decode(raw), decode(trace_path.read_bytes())
    if set(plan) != {"route", "inputs", "checks"} or set(trace) != {
            "route", "plan_sha256", "build_sha256", "checks"}:
        raise ValueError("unexpected or missing fields")
    if not isinstance(plan["route"], str) or not plan["route"].strip():
        raise ValueError("invalid route")
    if trace["route"] != plan["route"] or trace["plan_sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("wrong route or plan")
    if not build_path.stat().st_size or trace["build_sha256"] != digest(build_path):
        raise ValueError("wrong or empty build")
    inputs = plan["inputs"]
    if not isinstance(inputs, list) or not inputs or any(
            not isinstance(item, str) or not item.strip() for item in inputs):
        raise ValueError("missing inputs")
    expected, observed = plan["checks"], trace["checks"]
    if not isinstance(expected, list) or not expected or not isinstance(observed, list):
        raise ValueError("invalid checks")
    previous = -1
    for i, target in enumerate(expected):
        if (not isinstance(target, dict) or set(target) != {"tick", "state"}
                or type(target["tick"]) is not int or target["tick"] <= previous
                or not isinstance(target["state"], dict) or not target["state"]):
            raise ValueError(f"bad checkpoint {i + 1}")
        previous = target["tick"]
        if i >= len(observed) or encode(observed[i]) != encode(target):
            raise ValueError(f"first mismatch at check {i + 1}, expected tick {previous}")
    if len(expected) != len(observed):
        raise ValueError("extra observations")
    return {"result": "match", "route": plan["route"], "checks": len(expected),
            "build_sha256": trace["build_sha256"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "trace", "build"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(encode(compare(args.plan, args.trace, args.build)))
    except (OSError, ValueError, RecursionError) as e:
        sys.exit(f"blocked: {e}")
