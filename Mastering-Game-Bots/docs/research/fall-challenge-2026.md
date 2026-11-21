# Fall Challenge 2026: TryAngle Catch

Official event: <https://www.codingame.com/contests/fall-challenge-2026>.
The authenticated statement explicitly links the
[official referee](https://github.com/eulerscheZahl/TryAngle-Catch).
Source inspected at commit `b6913124a10de328316ff42906448a18cb948431`.
This note is source inspection, not evidence of successful matches or promotion.

## Evidence and league discrepancy

Read-only API snapshot: `/Users/zoga/Projects/codingame/.local/snapshots/20261104-123759/`
(`challenge.json`, `statement.md`, `stub.json`). It says `registered: true`,
`league: Bronze`, and exactly two players, but its statement contains only the
first tutorial's MOVE/SPAWN rules. Treat that statement as incomplete, not as
proof that Bronze lacks attacks or path actions. The source's generated
[level4 statement](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/level4/statement_en.html)
contains all rules; the
[statement template](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/statement_en.html.tpl)
explicitly maps level2 to Wood1 and level3 to Bronze, with no further rules in
higher leagues.

| Local source level | Enabled game actions |
| --- | --- |
| 1 | MOVE, SPAWN |
| 2 | Above plus ATTACK |
| 3 and higher | Above plus ADD_PATH, REMOVE_PATH |

Use local level 3 for full Bronze rules. WAIT is accepted at every level.
Task classes enforce those gates; referee sends linkable paths only at level >=3.
[Sources: Task](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/task/Task.java),
[task classes](https://github.com/eulerscheZahl/TryAngle-Catch/tree/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/task),
[Referee](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/com/codingame/game/Referee.java).

## State and objective

Two players start with three units each on a geometric graph of houses and
paths. A triangle consists of three mutually connected houses containing no
other house. Own all three corners while eligible to capture it; ownership then
persists until use, capture by the opponent, or removal of its geometry. Each
owned triangle earns one point per finalized game turn. A consumed triangle
becomes neutral and cannot be recaptured by its user until all three corners
have no units of that player, or the opponent captures it.
[Sources: full statement](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/level4/statement_en.html),
[Triangle](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Triangle.java),
[Board](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Board.java).

House ownership is subtle: `Node.getOwner()` first checks whether every neighbor
has a strict unit majority for a player, then checks the house's own majority.
It does not recursively propagate neighbor ownership. Surrounding kills likewise
use strict neighbor unit majorities, require at least one neighbor, and eliminate
all surrounded units of the other player.
[Sources: Node](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Node.java),
[Board.surroundNodes](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Board.java).

## Actions and phases

Output exactly one line, with commands separated by semicolons:

| Command | Effect and cost |
| --- | --- |
| `MOVE from to amount` | Move available units one graph step toward target along a shortest path; excess amount is clamped. No route means no movement. |
| `SPAWN a b c` | Consume owned triangle a/b/c, spawn one unit on a; no unit cost. |
| `ATTACK a b c target` | Consume triangle and one existing unit at each corner; kill all enemy units at target adjacent to a triangle corner. |
| `ADD_PATH a b c target` | Consume triangle and one unit per corner; connect a to target if length <=400 and it crosses no path. |
| `REMOVE_PATH a b c target` | Consume triangle and one unit per corner; disconnect a from target outside that triangle. |
| `WAIT` | Do nothing. |

Cost-paying units must remain available from the start of the turn; newly moved
or spawned units cannot pay. `Triangle.canUse` also requires both current and
initial ownership. Issuing multiple uses of one triangle does not create
multiple resources: later inapplicable actions are skipped.
[Sources: task classes](https://github.com/eulerscheZahl/TryAngle-Catch/tree/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/task),
[Triangle](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Triangle.java).

Resolution order: attack, movement, spawn, add paths, remove paths, surrounding,
triangle capture, scoring. Same-type actions from the players are checked in
pairs; a player's successive actions can invalidate later actions. Path additions
prioritize shorter Euclidean distances. TaskManager handles ordering and Board
rechecks applicability; source preserves visualization substeps internally, so
raw engine frames are not identical to bot decision turns.
[Sources: full statement](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/level4/statement_en.html),
[TaskManager](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/task/TaskManager.java),
[Board](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Board.java).

## Protocol and limits

Initialization: house count, then `id x y` for each house. Every decision:
`myScore opponentScore`; one `id myUnits opponentUnits` per house; path count and
pairs; triangle count and `a b c owner meCanCapture opponentCanCapture`; linkable
count and pairs. Owner values are relative to the reader: -1 neutral, 0 self,
1 opponent. Even lower leagues include the linkable count (zero). Parse all
fields before output. The API stub snapshot agrees with this structure.
[Sources: Board.getInput](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Board.java),
[stub](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/stub.txt).

Statement limits: <=50 houses; 0<=x<1920, 0<=y<1080; first response <=1000 ms,
later responses <=50 ms; 200 game turns. Referee starts with `setMaxTurns(200)`
and extends it for internal animation/resolution steps, rather than asking the
bot for 200 arbitrary engine frames. Do not use increased local timeouts as
submission limits.
[Sources: full statement](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/config/level4/statement_en.html),
[Referee](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/com/codingame/game/Referee.java).

## Outcomes and fault classification

Compare terminal scores for win/draw/loss. Normal scoring is cumulative triangle
points. `Referee.killPlayer` sets the losing player's score to **-1** and ends
the game for all these reasons:

- No units and no triangles.
- One unit, no triangles, and already behind in points.
- Opponent owns at least 80% of current triangles.
- Timeout.
- Critical input/command error.

Therefore **negative score alone is not a benchmark infrastructure failure**.
Retain summaries and terminal cause; natural elimination is a legitimate loss,
while timeout and invalid output are separate reliability metrics (and losses).
If both terminal scores are equal, record a draw; preserve exceptional outcomes
for inspection rather than silently dropping them.
[Source: Referee](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/com/codingame/game/Referee.java).

Unknown syntax or parse exceptions are critical. Unavailable league commands,
invalid node/triangle, and actions that cannot apply are noncritical warnings;
those actions are skipped. This differs from treating every invalid action as
an automatic disqualification.
[Sources: Task](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/task/Task.java),
[Referee](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/com/codingame/game/Referee.java).

## Local integration and remaining checks

The POM declares game engine 4.1.6 and Java source/target 1.8, artifact
`skeleton:1.0-SNAPSHOT`. Do not copy a game-specific artifact name from an older
course project. Referee seeds `java.util.Random` from `gameManager.getSeed()`;
Board also serializes/accepts `nodes`, `edges`, `units` game parameters.
Player registers both static player slots on initialization. These are source
observations, not runtime reproducibility guarantees.
[Sources: pom.xml](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/pom.xml),
[Referee](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/com/codingame/game/Referee.java),
[Board](https://github.com/eulerscheZahl/TryAngle-Catch/blob/b6913124a10de328316ff42906448a18cb948431/src/main/java/engine/Board.java).

Still verify by execution: build/toolchain compatibility, repeated seeds before
and after other matches, both player orders, correct completion counts, terminal
cause extraction and timeouts under intended concurrency. Memory/source-size
limits were not stated in the fetched game statement. No repository license file
was found; do not infer redistribution permission from public visibility.

For later online use, CodinGame's own event announcement explicitly invites
experimentation with the public API. Its official documentation requires human
browser approval for OAuth, respects changing rate limits and `Retry-After`,
and excludes Arcade. Read-only access is sufficient for snapshots; no test or
submission permission is implied by this research.
[Sources: official event announcement](https://bsky.app/profile/codingame.bsky.social/post/3mxyfcrrg6c2e),
[official API skill](https://www.codingame.com/api/v1/docs/skill).
