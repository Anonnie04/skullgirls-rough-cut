# Peacock airborne projectile diagnostics

The isolated 120-case comparison covers 21,272 ticks. It uses separate IDs and a private x86 cache. Every trial is present for both player slots and initial facings, against Peacock and Filia. The original roster survey and its grades remain unchanged.

| Host | Matched | Different | Rollback differences |
| --- | ---: | ---: | ---: |
| W34 `1d91efac` | 96 | 24 | 0 |
| W35 `407de262` | 96 | 24 | 0 |
| Isolated pilot `909877e1` | 120 | 0 | 0 |
| W36 `aeb3e782` | 120 | 0 | 0 |
| W37 `617a5a52` | 120 | 0 | 0 |

The comparison includes 64 airborne kick contacts, 16 standing HP projectile checks, eight launcher cancels and 32 meter trials. All 120 original streams reach their specified outcomes. The measured window is fixed. The 215-tick standing MK → HK sequence still shows the Peacock mirror victim in move 436 at the end. These results make no claim about subsequent recovery.

## First difference at tick 48

For example, `peacock.vs-filia.p1.extra-j-mk-n-hit.contact.r` uses a gap of 145. Both points jump at tick 4. Peacock presses MK at tick 26. The backward, neutral and forward selectors 137, 138 and 139 all display move 140. Its seventh record spawns child 8, whose ninth record in `OnlyState` inflicts 500 damage. Its airborne script writes reaction code 6 to slot `0x5d` and sets the defender's stop to 9.

The original and both hosts agree on the impact tick, defender height 82, remaining life 15,000 and upward velocity 12. The original immediately displays `j.Hit_HitstopFrame`, record 1 with zero ticks left, and holds it through tick 57. The host misses the initial reaction dispatch. Differences in position persist beyond the stop. All 24 equivalent guards match.

| Defender | Original at 48 | W34 and W35 at 48 | Original at 58 | Original at 60 |
| --- | --- | --- | --- | --- |
| Peacock | Move 252 | Move 98, two ticks left | 254 | 255 |
| Filia | Move 229 | Unmapped move and record | 231 | 232 |

In [main_menu.cpp](../src/main_menu.cpp), `reaction_type` classifies airborne code 6 as `air_launch`. The W35 `resolve_scripted_projectiles` branch admits only codes 0 and 4 for immediate dispatch in this group. The isolated pilot adds code 6 to this condition and calls the existing `enter_point_impact` path.

The pilot preserved the 96 matching trials and matched the other 24 over their full recorded durations, including rollback. Its change and case results are under `build/agent-coverage/p11/pc6.patch` and `build/agent-coverage/p11/pc6-extra.json`. This pilot covers only these 120 supplemental inputs. Broader verification belongs to the integrated build.

## Replay

The [generator](../scripts/peacock_outcomes.py) emits the original measured streams. The [offline test](../tests/peacock_outcomes_test.py) pins their SHA-256 to `a3bc707690bab220786c96f33b9caf25be30da680548ca2bccf8bdcfd3fa9127`. It checks original outcomes and all 24 airborne hit reactions. Passing `--originals-only` prints host differences while checking native evidence. Omit it for the strict host gate.

```powershell
$dir = "build/agent-coverage/p11"
python -B scripts/peacock_outcomes.py --out "$dir/peacock-extra.jsonl"
python -B scripts/compare-roster.py --jobs 1 --fast --build build/roster-w37 --cases "$dir/peacock-extra.jsonl" --cache "$dir/cache" --out build/roster-p10-dev/peacock-extra37
python -B tests/peacock_outcomes_test.py --reports build/roster-p10-dev/peacock-extra37 --cache "$dir/cache"
```

The comparator returns 1 for the W34 and W35 differences. The original reports are under `build/agent-coverage/p11/w34/peacock/report.json` and `build/agent-coverage/p11/w35/peacock/report.json`. The cache bank key is `0e583884569b230b1db2849c27a30b49431066cdcf1af114a7de4f3fdabe0aa2`.
