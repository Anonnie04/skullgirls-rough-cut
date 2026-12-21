# Robo-Fortune s.HK wall impact

Robo-Fortune's standing heavy kick (move 115) launches the opponent into `Wallsplat_Fly`. The subsequent 20-tick pause comes from the victim's own `Wallsplat_Impact` record. The attacker has already cleared the strike descriptor. The hit counter stays at one after standing heavy kick and at two after the standing medium kick cancel.

## Native evidence

The earlier paired fixture evaluated motion on a temporary actor. Its world position included the camera clamp, but the next command scan on the live actor could not see the correction in slot `13`. The flight link can also react to crossing the viewport edge in slot `0D`, so the earlier scan eventually entered the impact late.

`scripts/roster_robo_wall.py` installs the existing live actor motion step only after an unblocked s.HK point contact. The SHA-256 check pins the shared function's source in `roster_wall_impact.py`. The step runs original routines on the victim, with its current velocity, support, bounds and facing. No timer, contact count or impact position is supplied by the adapter.

Run `python -B tests/roster_robo_wall_test.py -v` using the local reference prerequisites. The test watches the same victim's correction at `+4C` and stop at `+D0` over the following sequence.

1. The stage clips the submitted horizontal step at `0049C93F` or `0049C985` and writes the correction.
2. The next command predicate reads it at `0048C082`. The impact writes 20 at `0048C22B`, then the stage clears the correction at `0058C3CC`.
3. The following frozen visit decrements the stop to 19 at `00499A9E`. The victim remains at the impact position through the zero-timer visit.

The table shows P1 facing right at an initial gap of 95. Ticks are zero-based. Each first impact tick repeated across both player assignments and starting directions.

| Input | Victim | Earlier fixture tick | Live impact tick | Live X | Live height | Victim life |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| s.HK | Robo-Fortune | 72 | 70 | 2,730 | 447.000061 | 14,500 |
| s.HK | Filia | 74 | 71 | 2,751 | 479 | 14,500 |
| s.MK → s.HK | Robo-Fortune | 98 | 96 | 2,814 | 447.000061 | 14,025 |
| s.MK → s.HK | Filia | 98 | 96 | 2,817 | 466.5 | 14,025 |

## Comparison scope

Fresh replays of the 48 selected W38 streams covered 8,400 ticks. All 16 close and cancel timelines preserved their prefixes until the impact ticks above. All 32 other timelines stayed identical, including eight misses, eight guards and 16 button-release controls. In total 7,348 original ticks stayed identical. The W38 and pre39c host builds matched all 48 fresh timelines in both ordinary and restored runs. The investigation covered only the mirror and Filia. The test does not establish the behavior of unrelated launches or detached helpers.
