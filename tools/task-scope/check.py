"""Report exact-path scope for an immutable pair of Git commits."""
import argparse
import json
import re
import subprocess
import sys


def git(*args):
    return subprocess.run(
        ["git", "--no-replace-objects", *args], check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def valid_path(path):
    return (
        isinstance(path, str)
        and not any(c in path for c in "\\:*?[]\x00")
        and all(part not in {"", ".", ".."} for part in path.split("/"))
    )


def check(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("expected a JSON object")
    base, head = manifest["base"], manifest["head"]
    for ref in (base, head):
        if not isinstance(ref, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", ref):
            raise ValueError("expected full lowercase commit IDs")
        if git("rev-parse", "--verify", ref + "^{commit}").strip().decode("ascii") != ref:
            raise ValueError("expected an exact commit, not a tag or tree")
    paths = manifest["allowed_paths"]
    if not isinstance(paths, list) or not paths or not all(map(valid_path, paths)) or len(paths) != len(set(paths)):
        raise ValueError("expected nonempty unique exact repository-relative paths")
    # Disabling rename detection reports a cross-path move as deletion + addition.
    raw = git("diff", "--no-renames", "--no-ext-diff", "--ignore-submodules=none",
              "--name-only", "-z", base, head, "--")
    if raw and not raw.endswith(b"\x00"):
        raise ValueError("expected NUL-terminated Git output")
    changed = raw[:-1].decode("utf-8").split("\x00") if raw else []
    if any(not path for path in changed):
        raise ValueError("empty Git path")
    outside = sorted(set(changed) - set(paths))
    return {
        "status": "BLOCK" if outside else "PASS",
        "base": base, "head": head, "changed_paths": sorted(set(changed)),
        "outside_paths": outside,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="UTF-8 JSON file (or - for stdin)")
    args = parser.parse_args()
    try:
        if args.manifest == "-":
            manifest = json.load(sys.stdin)
        else:
            with open(args.manifest, encoding="utf-8") as source:
                manifest = json.load(source)
        result = check(manifest)
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        result = {"status": "ERROR", "error": str(exc)}
    print(json.dumps(result, sort_keys=True))
    return {"PASS": 0, "BLOCK": 1, "ERROR": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
