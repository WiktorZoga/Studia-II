# Fall Challenge 2026 local workspace

Created November 4, 2026. Current priority: TryAngle Catch.

Private repository: [WiktorZoga/codingame](https://github.com/WiktorZoga/codingame).
Dedicated local Git checkout: `/Users/zoga/Projects/codingame/`.
It is a standalone repository outside the course scratch area, with its own
remote and versioned authored source. The old `.scratch/condingame` path is
only a compatibility symlink for preserved historical evidence. Soak Overflow and all existing coursework remain in place.

## Downloaded and configured

- Official referee: `eulerscheZahl/TryAngle-Catch`, pinned at
  `b6913124a10de328316ff42906448a18cb948431`; complete sources, generated league
  statements, boss, viewer assets and tests are in `.local/referee-source/`.
- Official engine framework at `e78a9a4e1e7e2cadd8f24717448abf33ce71ddf8`
  in `.local/engine/` for reference. Actual matches use the referee's engine
  dependency **4.1.6**, not that newer framework checkout.
- Professor's original `benchmarker-generic-2026.10.13.zip`, SHA-256
  `779c21edc09201d08d4e02b919182df79389ee934890c06521c6db818abfa5ff`.
  The archive and its existing extracted course directory are unchanged.
- Java 17, Maven dependencies and C++20 hold baseline built successfully.
- Authenticated official statement and stub snapshots stored privately. The API
  token is read-only, outside tracked files, with private file permissions.

Professor code, credentials, downloaded sources/dependencies and generated
artifacts are excluded from the new Git repository. The authored integration
extracts the ZIP into `.local/referee-work/`, configures seeds and output paths,
and records full results through a game adapter. The untouched upstream POM is
retained in the source checkout; only its disposable working copy pins the
floating JUnit test dependency to 5.10.2.

## Rules learned

See the [source-based game research](research/fall-challenge-2026.md) and the
new repository's `games/fall-challenge-2026/RULES.md`. Local league 3 enables
Bronze/full rules. The API reports Bronze but returned a tutorial statement;
this discrepancy is recorded and has not been checked through online test games.

Two players compete for triangles on a graph. Triangles generate points but can
also be spent to spawn, attack, or change paths. Costs and resolution order are
strategically important: attacks precede movement, and action costs consume
start-turn units. Ordinary elimination and bot faults both produce score -1,
so terminal summaries determine failure classification.

Deadline from the API: **November 9, 2026, 09:00 UTC / 10:00 Europe/Warsaw**.
Statement limits: 1000 ms initially, 50 ms per subsequent response, 200 decisions.

## Commands

From `/Users/zoga/Projects/codingame/`:

```sh
make doctor
make build
make bench
make bench ARGS='hold-a hold-b --games 4 --seed 17 --workers 2'
make rules
```

`make build` prepares the official referee with the actual professor scheduler
and workers. `make bench` plays both seats per seed and preserves manifests,
immutable executable copies, logs, referee scores and viewer data in its own
`artifacts/<run-id>/`. The upstream confidence display is not a promotion test.

## Execution evidence

| Check | Result |
| --- | --- |
| First baseline versus identical baseline, both seats | Two completed draws |
| Seeds 17–18, both seats, two workers | Four completed draws, exact schedule |
| Seed 17 repeated with one worker | Two completed draws; parameters, outputs, summaries and scores match the earlier run |
| Authored natural-elimination board, both seats | Two valid games with -1 losses counted normally |
| Deliberately exiting bot, both seats | Two faults recorded; wrapper returns failure, despite professor process returning 0 |
| Odd requested game count | Rejected before launch |
| Modified adapter bytecode | Rejected before launch; original bytes restored |

Local evidence run IDs:
`20261104-124309-7e13e025`, `20261104-124628-49b0f1c5`,
`20261104-124644-b715b5fd`, `20261104-124647-e2c6835b`,
`20261104-124648-56d7f46e`.

The hold bot is only a protocol/build baseline, not a competitive solution.
No online tests, submissions, IDE overwrites, or Soak Overflow changes occurred.
Next: implement initial capture/expansion behavior, benchmark it, and then add
the autonomous experiment/promotion controller described in the
[workflow plan](automated-challenge-workflow.md).
