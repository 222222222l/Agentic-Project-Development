# Compare fixes against the same failure

Use only the steps that can change the decision. Keep the simple edit path for routine requests.

1. Translate frustration into a reproducible observation. Capture the triggering input, earliest wrong state, wanted difference, and what must survive. Leave unsupported explanations open. A complaint about a slow search could mean input lag, server latency or stale results.
2. Reproduce with a pinned fixture, version and environment. Freeze one primary outcome, guardrails, and an independent check before changing anything. Compare equivalent warm/cold states. For subjective goals, collect examples and a human preference separately.
3. Probe the cheapest competing explanations. For search, measure keystroke to request, request to response and response to paint. If only paint regresses, try a smaller render before changing the API. For recurring tuning, expose a bounded reversible setting or test harness when it saves more work than it adds.
4. Isolate variants with separate outputs. Serialize shared writes and integration, respect available budget, and add workers only where permitted. Record failed attempts and human review time alongside successful runs. Unknown cost remains unknown.
5. Replay the same inputs, verify preserved behavior and compare first divergence. Stop the failed path when it adds no information. Revert that variant or switch hypotheses while preserving the last good state. Reconcile unknown side effects before another attempt.
6. Route one-off preferences to the current task, stable project decisions to the project profile, repeatable defects to regression tests and reusable methods to candidate evaluation. Before promotion compare with and without the method on held-out cases, including a near miss. Retain a rollback path.

Example decision record: query A followed by B originally displayed A last. A controlled delayed response reproduces it. After ignoring superseded requests the UI shows B, cancellation still works, and time to paint remains within the existing budget. Keep the out-of-order regression.
