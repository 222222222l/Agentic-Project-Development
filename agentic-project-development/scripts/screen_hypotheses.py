"""Optional, offline AP1/AP4 advice. Takes trusted host projections, never executes probes."""


def _key(row):
    # Display wording and session IDs do not identify an experiment.
    values = tuple(row[name] for name in ("scope", "target", "baseline", "workload",
                                           "oracle", "mechanism", "condition"))
    if not all(isinstance(v, str) and v and v == v.strip() for v in values):
        raise ValueError("incomplete experiment key")
    return values


def screen(candidates, history, *, verified, available):
    """One authorized comparison group in host order. Units are fixed by the caller.

    verified maps receipt ID to the independent, current experiment key and
    verdict. A note from a previous session alone cannot suppress a candidate.
    """
    if type(available) is not int or available < 0:
        raise ValueError("net budget required")
    excluded = set()
    for row in history:
        proof = verified.get(row["receipt"])
        if proof and proof["verdict"] == "refuted" and _key(proof) == _key(row):
            excluded.add(_key(row))

    seen, reasons = set(), {}
    best = None
    group = None
    for row in candidates:
        key = _key(row)
        if group is None:
            group = key[:5]
        if key[:5] != group:
            raise ValueError("mixed comparison group")
        name = row["id"]
        if not isinstance(name, str) or not name.strip() or name in reasons:
            raise ValueError("invalid or duplicate candidate")
        ceiling, cost = row.get("ceiling"), row.get("cost")
        if key in excluded:
            reasons[name] = "refuted"
        elif not all(type(n) is int and n > 0 for n in (ceiling, cost)) or not (
                isinstance(row.get("probe"), str) and row["probe"].strip()):
            reasons[name] = "missing"
        elif cost > available:
            reasons[name] = "over_budget"
        elif key in seen:
            reasons[name] = "duplicate"
        else:
            seen.add(key)
            reasons[name] = "deferred"
            # Exact ceiling/cost order. Keep the first candidate on ties.
            if best is None or ceiling * best[1] > best[0] * cost:
                best = ceiling, cost, name
    pick = best[2] if best else None
    if pick is not None:
        reasons[pick] = "probe"
    return {"pick": pick, "reasons": reasons}
