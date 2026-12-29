# Agent System Engineering

## Contents

- Architecture and runtime routing
- Node contracts and reliability
- Tool and context efficiency
- Framework selection
- Model-harness evaluation and human control
- [State over Action](#state-over-action)

- [Screen one hypothesis](#screen-one-hypothesis)

## Use When

Use this mode when building or changing an LLM agent, coding agent, tool-using workflow, memory system, evaluator, handoff graph, durable run, or multi-agent application.

## Architecture Rule

Start with the simplest executable design that can satisfy the acceptance and eval gates:

1. Deterministic code without an agent when rules are known.
2. One model call with structured input/output.
3. One agent with a small tool set.
4. A deterministic workflow around one or more agents.
5. A stateful graph or multi-agent system only when parallelism, specialization, durability, or independent verification has measured value.

Do not use multiple agents merely to simulate an organization. Each added agent must own a distinct capability or independent check that exceeds its coordination cost.

## Project Runtime Routing

Use `project-model-routing.md` when routing project work through the current Codex or another agent harness. Keep orchestration and integration with one main owner. Select subagents by semantic capability role first and map to concrete model IDs only when the active runtime exposes them.

The routing skill is policy, not a scheduler. It may request an exposed subagent model, reuse a worker handle, and require fresh verification, but it cannot switch the current main model or create persistence and telemetry the harness does not provide.

## Required Contracts

For every node or agent, define:

```markdown
Responsibility:
Allowed inputs and tools:
Structured output:
Verifier:
Side effects and approvals:
Retry budget:
Escalation / abstention:
```

Keep state transitions explicit. Persist only information needed for recovery, audit, or future decisions.

## Reliability Workflow

1. Define capabilities, unacceptable failures, and fatal gates.
2. Build a representative multi-run task suite before optimizing prompts or topology.
3. Instrument tool calls, state transitions, approvals, token/cost signals,
   artifacts, and verifier outputs. For coding agents eligible for patch
   minimization, preserve normalized task-owned edit sequence, file,
   before/after artifact references, feedback request, and final-survival
   linkage; use `trajectory-guided-patch-minimization.md` rather than creating a
   second trace system.
4. Separate exact metrics, threshold gates, and human preference using `agent-evaluation-standard.md`.
5. Diagnose failed trajectories as:
   - **Local**: one node, tool call, schema, or action is wrong; retry or repair that unit.
   - **Upstream**: a valid downstream step received bad context; repair from the source transition.
   - **Structural**: decomposition, topology, contract, or verifier is wrong; re-plan the graph.
6. Prefer localized retry, partial re-execution, or re-decomposition over full blind replay.
7. Preserve a compact repair memory: failure evidence, attributed cause, correction, and boundary where it applies.
8. Re-run the task suite across more than one seed or attempt before release.
9. Reassess model and worker routing when a failure becomes upstream or structural, rather than assuming the original specialization remains correct.

## Tool and Context Efficiency

Use `efficient-execution.md` when trace costs justify intervention. Tool
architecture changes need matched evaluation: preserve available capabilities,
count cache-adjusted cost, failed runs and verification, and test both success
and repeated reliability. Structured state updates need validation, explicit
deletion semantics and a recoverable evidence trail. A shorter context does not
prove that necessary history has been preserved.

For long workflows, persist dependencies and completed regression obligations;
resume against real environment state. For Skill/harness tuning, use staged
behavior-based development verification and sealed confirmation from
`skill-context-harness-governance.md`. These procedures do not require replacing
the existing framework with the latest research harness.

## Framework Selection

Choose a framework only after identifying the missing runtime property:

| Need | Candidate | Why |
| --- | --- | --- |
| Lightweight Python agents, tools, handoffs, guardrails, sessions, tracing, sandbox work | OpenAI Agents SDK | Small core with explicit agent primitives and long-horizon sandbox support |
| Python/.NET production workflows, graph orchestration, checkpointing, OTel, governance, HITL | Microsoft Agent Framework | Broad production and enterprise runtime surface |
| Low-level stateful graphs, durable execution, interrupts, memory, trajectory inspection | LangGraph | Fine control over long-running state transitions |
| Typed Python outputs, dependency injection, provider portability, evals, OTel, durable runs | Pydantic AI | Strong schema and validation boundaries |
| Autonomous software-engineering runtime experiments | SWE-agent or OpenHands | Useful reference harnesses and benchmarks, not default app libraries |
| Spec-first coding-agent methodology | GitHub Spec Kit | Executable spec/plan/task/converge artifacts, not an agent runtime |
| Skill-driven coding discipline | Superpowers | Composable methodology and behavior evals; its universal TDD rule is optional here |

Do not install or migrate frameworks solely because they are popular. Preserve the repository's existing runtime when it already supplies the needed state, tracing, validation, and recovery.

## Model-Harness Evaluation

Evaluate the full configuration, not the base model name. Record model/version, prompt or skill set, tool schemas, context policy, permissions, retry limits, state backend, and verifier. A model may move between capability profiles when the harness changes.

Minimum release evidence:

- Exact task outcomes and fatal gate pass rate.
- Verification coverage and unsupported self-claims.
- Recovery efficiency after injected or natural failures.
- Abstention quality when evidence or permissions are missing.
- Cost, latency, turns, and repeated-run variance.
- Trace packets for human review of subjective quality.

## Human Control

Require authorization for consequential external actions and reuse it when
already given for the same scope. Keep authorization separate from model
confidence. Make retries idempotent where possible, attach rollback or
compensation to side effects, and never let a recovered trajectory conceal an
earlier external mutation.

## State over Action

Use this when a fixed tool cannot express an authorized goal or when changing
what an agent can observe or compute. Keep the simplest working action for
routine work. Describe the target state and invariants without prescribing the
solver. The host owns the authoritative state and every real effect.

1. Read a scoped projection with stable IDs, base revision, provenance, units,
   dependencies, protected fields and missing observations. Fetch detail only
   for the decision at hand. Keep the final holdout inaccessible.
2. Use a programmable execution environment only when the host can constrain
   inputs, writable scratch space, network, credentials, time and cost. A copy
   alone cannot confine code. Keep production, approval records and graders
   outside the writer's reach. Otherwise use approved operations or return a
   proposal with the missing capability. The Skill grants no execution rights.
3. Return a typed candidate delta, assumptions, affected IDs, artifact digest
   and replay evidence. An independent verifier recomputes the effect from
   trusted inputs, checks preserved fields and rejects stale or mismatched
   evidence. Test one valid change and one plausible shortcut that must fail.
4. Only the host may apply through its existing transaction after rechecking
   the base, authorization, approvals and idempotency key. Read back the
   actual outcome independently. On a lost reply, reconcile before retry.
   On drift, stop and rebuild from the new baseline. On a failed postcondition,
   use the authorized rollback or compensation path and verify recovery.

Reuse the task receipt. Capture the base, proposed and observed differences,
verifier identity and evidence, failed attempts and the next safe action. If
deciding whether additional access to observations, computation or experience
helps, use the [environment comparison](agent-evaluation-standard.md#environment-comparison)
within this task. Preserve existing role selection and delivery gates.

## Screen one hypothesis

Use this only within the next authorized task. The host freezes the eligible set
after ownership, permissions, priority, dependency and side-effect checks. An
unknown write outcome must be reconciled before the task can enter this set.

1. Record the bottleneck, the largest recoverable gain in one metric, the
   cheapest discriminating check and a falsifier. Supply trusted normalized
   rows to `screen(candidates, history, verified=..., available=...)` in
   [the offline helper](../scripts/screen_hypotheses.py). One group shares
   `scope, target, baseline, workload, oracle` (tenant/project, objective,
   immutable revision, frozen inputs/environment, independent check version).
   Append host-mapped `mechanism, condition` for the full key. Bind condition
   to material evidence such as a changed operating limit. Renaming a proposal
   or starting another chat preserves the key.
2. Supply a unique `id`, a descriptive `probe`, positive integer `ceiling`
   and `cost` in consistent units. Cost includes validation and disposal.
   `available` is the residual after committed work and protected completion
   headroom, counted once. The first eligible row per key competes by
   ceiling per unit cost, stable on ties. Inspect `pick` (null means abstain)
   and per-ID `reasons`. The host may decline. Text is never executable.
3. Append a scoped failure to the existing handoff with the key, receipt ID,
   observation, falsifier, cost and reopening condition. Rebuild `verified`
   from the current independent receipt store after checking scope, artifact,
   version and revocation. Only a matching `refuted` verdict excludes. An
   interrupted probe remains unresolved. On new counterevidence, supersede
   the old verdict with a linked receipt and preserve both observations.
4. For long probes, mark the first useful output as preview. Pin input,
   method, progress, intermediate state and digest outside the worker.
   Resume only the matched suffix on a disposable copy. Compare the final
   result against uninterrupted execution with an independent readback.
   Track first preview separately from total elapsed, discarded work,
   reruns and review. Only verified final results can close the task.
