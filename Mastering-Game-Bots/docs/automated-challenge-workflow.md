# Automated CodinGame challenge workflow

Planning date: November 4, 2026. Status: implementation plan, not a working system.

The new challenge takes priority. Soak Overflow is retained for a later return;
its source, protocol snapshots, and assignment records are unchanged.
The challenge name, URL, deadline, rules, and available referee are still unknown.
No game-specific strategy or contest permission is assumed here.

## Outcome and scope

Build a reusable local system that can improve a bot for hours without routine
human review: propose an experiment, build an isolated candidate, play complete
games, assess evidence, promote or reject it, and choose the next experiment.
The user sets direction; executable checks govern ordinary iteration.

The first objective is a trustworthy baseline match, followed by the first
measured improvement. Generalize only what this path requires. A large agent
framework, custom simulator, or web dashboard is not a prerequisite.

This document plans the work. It does not start unattended jobs, create a remote
repository, migrate existing projects, or submit a bot. Research and local
findings are collected in [the tooling note](automation-tooling-research.md).

## Existing assets

- [Soak Overflow](../soak-overflow/README.md): C++20 bot and saved league protocols.
- [Previous local-testing plan](../.scratch/assignment-2/plan.md): integration
  findings, including seed pairing, incorrect game counts, loss classification,
  and misleading confidence labels. This ignored file may be absent in a clone.
- [Assignment 2](../P2/README.md) and [lecture notes](course/lecture-2.md): local
  benchmarking requirements and the distinction between a referee and a simulator.
- Python, a C++ compiler, CMake, and Maven were found on this machine. Working
  Java versions, available capacity, and match throughput still need runtime checks.

Preserve the lecturer's benchmarker. Prefer a small independently authored runner
or an explicitly local adaptation after testing whether the supplied tool saves
time. Do not copy nonpublic lecturer tools into a shared games repository.

## Repository proposal

Use a private standalone repository, provisionally `codingame-lab`. Start it with
the new challenge and the minimal shared harness. Leave the existing course and
standalone Soak Overflow copies where they are; migration can happen separately
after their development-location decision is settled.

```text
codingame-lab/
  README.md
  lab/                       # scheduler, builds, matches, statistics, reports
  games/<slug>/
    game.yaml                # verified game configuration and limits
    bot/                     # source used to produce a submission
    adapter/                 # launch referee; normalize results and diagnostics
    scenarios/               # small regression cases from actual failures
    opponents/               # authored baselines and immutable version manifests
    notes/                   # hypotheses, strategy findings, rule changes
  protocols/                 # development, experiments, promotion, incident recovery
  experiments/               # compact manifests and decisions, safe to version
  artifacts/                 # ignored binaries, raw logs, replays, temporary builds
  vendor/                    # ignored downloaded referees, pinned by revision
```

Store repository origin, referee commit, license, and any patches in a manifest.
Keep course PDFs, slides, private tools, credentials, and large generated files
outside the shared source tree. Private visibility does not authorize copying
restricted materials. Public release is a separate decision after applicable
contest and course restrictions are resolved.

## Components and their boundaries

| Component | Responsibility | Evidence it produces |
| --- | --- | --- |
| Game adapter | Configure the official referee, league, players, seed, action protocol, scoring and terminal causes | Normalized match record and original referee output |
| Build service | Compile immutable source snapshots; assemble and check submission source | Source/build hashes, compiler flags, binary and submission artifact |
| Match scheduler | Allocate seed/opponent/seat jobs, isolate processes, bound concurrency and retry infrastructure failures | Complete job ledger, timeouts, stderr and selected replays |
| Evaluator | Compare candidate with champion and opponent pool under a frozen policy | Scores, uncertainty, reliability and runtime summary |
| Experiment controller | Select hypotheses, request bounded edits, invoke checks, promote or reject | Experiment history and next task |
| Reporter | Explain current champion, accepted changes, failures and resource use | Local HTML or Markdown report and resumable state |

The official referee is the authority for local full-game results. An internal
bot simulator is a separate optional optimization for lookahead. If introduced,
check its transitions against the referee before trusting search results.
If the challenge has no usable local referee, record that limitation and choose
an explicit fallback; do not claim a homemade approximation proves game strength.

Python is the proposed orchestration language; C++ is a likely bot language,
subject to the actual game and supported compiler. Use simple process execution,
JSON records, and an SQLite job ledger before adding services or containers.
Keep a direct macOS runner; add a Linux environment only when platform differences
or reproducibility justify it.

## Autonomous experiment protocol

1. **Observe:** inspect loss cases, runtime failures and results across opponent
   styles. Maintain a ranked hypothesis queue, including why each change may help.
2. **Specify:** freeze one experiment's parent champion, hypothesis, change scope,
   tuning budget, discovery seeds, validation schedule, metric, and stopping rule.
3. **Implement:** give the coding worker a source snapshot in its own worktree.
   It returns a patch and rationale. It cannot change the promotion policy,
   runner, result history, or sealed evaluation schedule as part of a bot experiment.
4. **Check:** compile, validate the actual assembled submission, run protocol
   scenarios, and play a short smoke batch. Stop invalid candidates immediately.
5. **Explore:** use cheap discovery games and bounded weight tuning. Stop clearly
   losing variants early; retain failed results rather than silently deleting them.
6. **Confirm:** freeze the artifact and run a fresh comparison under the declared
   evaluation policy. No further edits based on that batch can retain its status
   as unseen confirmation data.
7. **Decide:** the evaluator accepts, rejects, or reports insufficient evidence.
   Promotion updates an atomic champion pointer to an immutable artifact. A crash
   or incomplete batch cannot promote a candidate. Keep the previous champion.
8. **Continue:** write the result, update the hypothesis queue, and take the next
   task until the budget or contest freeze is reached. Summaries require no approval.

Use one controller and one coding worker initially. Build and match workers can
run concurrently within resource limits. Add parallel coding experiments only
after the loop works, using separate worktrees and artifact directories. Restrict
each experiment to its declared parent; re-evaluate before promoting across a
champion change. Specialist roles are tasks, not permanently running agents.

Use the lightest adequate model for routine tasks, escalate for observed difficult
failures, and spend compute on actual matches rather than repeated broad planning.
Record model/task usage where available without assuming a fixed cost per task.

## Benchmark policy

**Correctness comes first.** Exercise legal termination, malformed commands,
crashes, hangs, missing scores and intentional losing play. Legitimate losses
must count as losses; bot faults must remain visible and count against readiness.
Infrastructure failures make a run incomplete and may be retried with the
original failure retained. Stderr text alone does not establish a failure.

**Control the comparison.** Pin referee revision and patches, game mode, league,
compiler, limits, bot randomness, opponent snapshots and seed schedule. For a
two-player symmetric setup, play each seed with both seats and analyze the seed
pair as a unit. For multiplayer or asymmetric games, use balanced seat rotations
and lineups, and define the score before testing. Verify seed replay behavior;
do not assume determinism just because a seed is accepted.

**Use several opponents.** Include the current champion, older champions, and
simple distinct styles. Head-to-head improvement alone can select a bot that
exploits one opponent while becoming weaker overall. Freeze pool weights per
evaluation epoch and report per-opponent regressions. Add genuine failure cases
to the next epoch rather than moving the current acceptance target mid-run.

**Separate tuning from selection.** Discovery seeds are reusable. Confirmation
batches are fresh and assigned by the controller. A fixed hidden seed list reused
for every promotion would eventually become tuning data through accept/reject
feedback. Keep a separate final audit batch for release readiness.

**Make promotion statistical and bounded.** For two-player matches, report W/D/L,
literal wins/games and draw-adjusted score separately. A proposed starting metric
is mean score difference versus the champion across a weighted opponent pool,
using the same seed/seat blocks for both versions. Report direct head-to-head too.
Use uncertainty at the block level, not independent-game assumptions for paired
games. Initial policy: a one-sided improvement test with a predeclared practical
margin and 5% family error budget per frozen selection epoch. Divide that budget
across the declared maximum confirmation attempts, or implement a valid sequential
procedure before allowing repeated looks. The epoch size, practical margin and
sample cap must be chosen from baseline variance and available throughput before
candidate selection begins. Do not reset an epoch merely to retest a failed bot.

For a single fixed confirmation batch, evaluate once at the declared sample size.
Otherwise use the declared sequential procedure. An interval that crosses the
promotion threshold means insufficient evidence, not a win. No fixed number of
games guarantees a meaningful result. Coursework's 60% requirement remains a
separate criterion for Soak Overflow, not a universal contest promotion rule.

**Keep timing representative.** Record crashes, invalid outputs, memory use and
turn-time distribution, including tail latency. Stress the worst observed states
with the actual submission artifact. Run final timing checks with low background
load and the real configured limits. Relaxed diagnostic runs cannot establish
release readiness, and local timing cannot guarantee CodinGame timing.

## Reproducibility and unattended operation

Each experiment records its ID, hypothesis, parent, source hash, binary hash,
submission hash, build flags, adapter/referee versions, rules/league snapshot,
opponents, seeds and seat assignments, bot RNG settings, limits, machine profile,
worker count, all job outcomes, summary, decision, and cost/runtime where available.

Keep an append-only event log plus a queryable job ledger. On restart, recover
completed jobs and rerun only interrupted jobs; use job IDs to prevent duplicate
counting. Terminate an entire match process group on timeout. Start with a fresh
referee process per match; reuse processes only after repeatability tests show
that it is safe and speed measurements show a benefit.

Bound each run by wall time, number of candidate attempts, matches, disk use and
model spend where measurable. Measure sustainable concurrency before setting it;
reserve capacity for the machine's normal use. Persist a stop flag, heartbeat,
checkpoint and last valid champion. Repeated identical failures stop that task
and yield a diagnosis; they do not trigger an endless retry loop.

Retain failures and representative losses. Sample routine winning replays to
control storage. Never garbage-collect the champion or artifacts referenced by
retained evidence. Protect evaluator code and results from ordinary coding workers;
runner changes use a separate maintenance task with fault-injection checks.

## Platform connection

Local self-play and online ranked play are different stages. CodinGame now
documents an official agent API for rules, test games, textual game logs,
submissions and rankings; use that supported path rather than browser automation
where it covers the challenge. See [the official overview](https://www.codingame.com/start/)
and [API discovery document](https://www.codingame.com/llms.txt).
Inspect the actual challenge's AI/tooling, account, source visibility and
submission rules. Do not import historical limits into the plan as facts.

Use the documented OAuth device flow for initial account connection; the user
must complete the account authorization step if no usable connection exists.
After that, for supported and permitted games, submit locally qualified artifacts
automatically, record artifact hashes and server responses, and observe actual
ranked results. Respect returned rate limits and retry delays. Stop on
authentication failures or rejections rather than retrying aggressively. A
changed league or rule snapshot triggers adapter/protocol revalidation and a new
evaluation epoch. Local replay rendering remains useful because the API supplies
text logs rather than visual replays; details are in [the tooling note](automation-tooling-research.md).

If online submission cannot be automated reliably, keep the local improvement
loop running and export the ready-to-submit source. State the remaining boundary
plainly. Human review is not a routine local gate. Missing required access or
game information is a real dependency. Local wins do not prove league promotion
or a top-ten ranking.

## Implementation sequence and completion evidence

| Order | Deliverable | Done when |
| --- | --- | --- |
| 1 | Identify challenge and pin rules/referee | URL, deadline/timezone, scoring, player count, league, protocol, tool rules and runtime limits are recorded; unknowns are explicit |
| 2 | Establish the smallest end-to-end path | A baseline compiles, plays a full local match, saves result and replay, and repeats a scheduled matchup |
| 3 | Make results trustworthy | Seat rotation, failure classification, isolated outputs, exact job counts, interruption recovery and intentionally broken-bot checks work |
| 4 | Freeze baseline and evaluator | Immutable builds, opponent pool, separated seed schedules, promotion policy, report and submission packaging are exercised |
| 5 | Close the autonomous loop | One bounded run implements an experiment, benchmarks it and makes an evidence-based decision without user review; rejection is also a valid outcome |
| 6 | Improve and scale | Loss analysis drives several experiments; measured throughput sets concurrency; parameter tuning and optional search are added where useful |
| 7 | Connect and stabilize | Permitted platform path is exercised if available; final artifact passes fresh audit and timing checks; best-known artifact is preserved for deadline submission |

Do not spend several days polishing infrastructure before testing strategy.
After step 3, prioritize a first useful improvement while completing the minimum
evaluator and controller. Defer UI polish, elaborate agent hierarchies, distributed
workers, and general support for every CodinGame game.

Proposed command contract, **not implemented commands**:

```text
lab doctor --game <slug>
lab build --game <slug> --version <source-id>
lab match --game <slug> --schedule <schedule-id>
lab compare --experiment <id>
lab improve --game <slug> --config <bounded-run-config>
lab report --game <slug>
lab export --game <slug> --version champion
lab stop --run <run-id>
```

When returning to Soak Overflow, reuse the proven harness through its own game
adapter. Preserve its separate assignment evidence and stage-specific protocols.
