# Task scope receipt (opt-in)

Run from the intended Git repository:

```sh
python3 tools/task-scope/check.py /path/to/manifest.json
python3 tools/task-scope/test_check.py
```

Manifest fields: `base` and `head` are full commit IDs; `allowed_paths` is a nonempty array of unique, case-sensitive repository-relative file paths (no wildcards). The checker emits JSON with `PASS` (exit 0), `BLOCK` (exit 1 for out-of-scope paths), or `ERROR` (exit 2 for unusable input or Git errors). A move is checked as a deletion plus an addition. Paths that Git returns but that cannot be decoded as UTF-8 fail with ERROR.

This reads committed trees only. It neither reads staged/uncommitted changes nor edits Git/files, grants permissions, validates reviewer identity, or enforces a merge rule. A trusted caller must select and verify both commits and the scope independently. A PASS means only that the observed paths were allowed. Changes in content, tests and behavior still require their own review.
