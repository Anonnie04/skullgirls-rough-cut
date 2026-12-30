# Local check 09 · Candidate withheld

The desktop shortcut stayed on [check 08](polish-08.md). The longer CPU
test exposed a reproducible access violation that also affects the archived
08 test program. The short roster check runs for 600 ticks. The final
partially written frame in the failing trace was 11,493.

## Training input

Tutorials 21 and 22 reached saved results on both data layouts. Combo
Stages credited 23 steps in 1,444 ticks and Infinite Prevention credited
25 in 1,235. The scripted input adapter now accepts the X direction
(index 9) in combinations such as `X+WP`. The supplied direction getter
and setter handle that index.

The keyboard handler used to drop a kick when the lesson unlocked during
the same tick. With the same inputs at tick 1,139, the old handler
finished with 24 of 25 steps. Keeping the physical state across the lock
and checking control after the script update gave 25 of 25. The lock still
prevents gameplay input while active. Throwing took 4,329 ticks, one more
than before. All other previously completed paths kept their frame counts.
The expanded 30 paths credited 222 steps per layout.

## Challenge timing

The [46-tick split](polish-08.md) first appeared in fresh Challenge 23
simulations at tick 263. Update callbacks keyed by function address ran
in different orders. A timer and a state handler could observe different
frames. A diagnostic build replayed the same input with seed 1.

| Callback order | Runs | Total ticks |
| --- | ---: | ---: |
| Previous traversal | 6 | 3 at 4,691 and 3 at 4,737 |
| Reverse registration | 5 | 4,691 |
| Registration | 5 | 4,737 |
| Repaired registration order | 8 | 4,737 |

The two baseline trace hashes reappeared under the two controlled orders.
The candidate applies the lesson callback ordering rule to Arcade AI.
This establishes repeatability in Rough Cut. The original game's
callback order still needs a separate comparison.

With the ordering change isolated on the previous build, each layout
completed the full sequence of 26 losses in 143,427 ticks. The CPU won
18 by KO and eight by timeout. Only Challenges 23 and 26 differed from
the older sequence. Challenge 26 ended at 5,715 ticks, down from 6,222.
The result screen still offered Rematch, Challenges and Main Menu.
Starting 23 directly with the recorded sequence seed produced 52 more
intro ticks and two fewer active ticks than entering it in sequence.
Investigate the preceding scene and intro state separately.

## Longer CPU test

Run `cpu-roster-test.exe runtime/data02 --full --case filia 5 0` from
the project root with the executable path for the relevant build.
The crash also occurred without telemetry. Archived 02 and 04 completed
the case. Archived 05, 07 and 08 and the 09 candidate produced matching
truncated traces. The failure was observed in the simulation harness.
A crash in the interactive game has not been established.

Workers finished 204 and 207 cases on data01 and data02 respectively.
Running the omitted cases individually brought both layouts to the same
215 complete results and byte-identical frame traces, leaving the same
one failing case. Windows reported `0xC0000005`. Debug symbols placed
the invalid read at `point_hit_reaction`, reached through a missing
scripted hit descriptor during contact resolution.

Local evidence under `build/polish-09` includes the keyboard A/B runs in
`keys`, callback traces and frame summaries in `trace23`, and the CPU
results in `cpu/incomplete.json` and `cpu/all-but-one.json`. The diagnostic
release map, source lines and failure log are under `crash`.

The local `investigation.json` identifies the withheld build. All 183
registered tests and ten extra data01 checks passed, including the
short CPU check. Both layouts reached 116 lesson starts and matched
129 Story and 26 Challenge starts against the supplied executable.
Both private application windows responded and exited normally. These
successes missed the late trade. The follow-up adds that full match to
the registered tests and four mirrored trade cases to the fixture.
