# Develop and review a playable slice

Use the host’s existing tools and native delivery format. Keep a review read-only.
For deep game-feel diagnosis or exact trace comparison, use the optional
game-playtest-loop companion if installed. These steps also work independently.

## Pick the uncertain player experience

- For movement, test press, release, reversal and collision. Log world position, camera, pose and visible displacement separately.
- For a narrative game, preserve essential sound, visuals and pacing. Play through one meaningful choice, save, restore and verify its consequence. Ask a player to retell the cause before explaining it.
- For strategy, compare two viable paths, a loss and restart under a fixed seed. Verify that rejected input leaves committed state unchanged.
- For a visual target, annotate a reference with timing, palette, layer or silhouette, one counterexample and the feature to preserve. Test one representative scene on the target device before committing the full asset budget.
- For branching works, isolate child saves, pin the parent revision and verify both exports. Reuse the project's canonical story rules and read only the relevant section.

## Implement and compare

Choose a small reversible slice. Record build, seed, timestep, start state, input
sequence, visible checkpoints and failure/recovery expectations. Keep a control.
Explore different mechanisms in isolated variants when useful, then change one
variable at a time to attribute the result. Give tunable parameters units,
bounds, reset and a versioned preset. Keep controls out of release artifacts.

Drive the game through player inputs. Compare checkpoints in clean sessions
and report the first divergence with tick or timestamp. Prefer the project's
independent runner. For multi-engine work align events and units, run both
native builds, and record missing hosts explicitly. Preserve the last working
build. Stop a stale hypothesis and inspect the next discriminating signal.

## Decide

Report launch, functional checks (passed / required, with skips), visual
evidence and player judgment separately. Keep the same denominator across
variants. A recording can show what happened. Only actual player feedback
can establish preference. Present the smallest remaining decision, a replay
entry, cost per accepted variant where known, and how to undo the change.
