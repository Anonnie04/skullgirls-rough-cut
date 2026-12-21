# Combat regression audit against W31

Compared `build/roster-full31` (`b05a9b5a`) with `build/roster-full37` (`617a5a52c3939db64de77f18e1f037025f2f91257888016004e8c2c2f72845d2`).

Full roster audit.
Checked 19,544 inputs over 3,047,496 original ticks. The selection included 19,544 requested inputs and 0 additional controls.

Of 3,367 previously open inputs, 1,412 now match and 1,955 remain open. Retained 16,177 of 16,177 prior passes. Lost 0 passes.

Recorded 0 rollback differences, 0 earlier first differences, 0 new differences and 164 earlier differences that cleared but exposed an unsupported or missed outcome.

Audit findings total 0. A cleared difference earns a pass only when the original outcome and all required controls also succeed.

## Original point releases

Selected 72 corrected releases and 232 unchanged capture controls. Of the new passes, 38 use corrected original evidence and cannot be attributed to host changes alone. The correction advances the victim's timer once on unlink. Every earlier observation and each complete corrected trace must agree with the independent original probe.

## Grade transitions

| W31 | Inputs | Matched | Different | Unsupported | Unreached | Error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| matched | 16,177 | 16,177 | 0 | 0 | 0 | 0 |
| different | 2,190 | 1,404 | 622 | 30 | 134 | 0 |
| unsupported | 198 | 8 | 0 | 190 | 0 | 0 |
| unreached | 979 | 0 | 0 | 0 | 979 | 0 |
| Total | 19,544 | 17,589 | 622 | 220 | 1,113 | 0 |

## Fighters

| Fighter | Inputs | Previously open | Gained | Lost | Matched | Different | Unsupported | Unreached | Earlier | Rollback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parasoul | 1,360 | 98 | 38 | 0 | 1,300 | 0 | 0 | 60 | 0 | 0 |
| peacock | 1,224 | 104 | 16 | 0 | 1,136 | 0 | 0 | 88 | 0 | 0 |
| umbrella | 1,144 | 284 | 156 | 0 | 1,016 | 0 | 24 | 104 | 0 | 0 |
| cerebella | 1,144 | 128 | 36 | 0 | 1,052 | 24 | 16 | 52 | 0 | 0 |
| msfortune | 1,056 | 170 | 50 | 0 | 936 | 72 | 0 | 48 | 0 | 0 |
| painwheel | 1,080 | 236 | 36 | 0 | 880 | 92 | 16 | 92 | 0 | 0 |
| valentine | 1,168 | 218 | 58 | 0 | 1,008 | 88 | 24 | 48 | 0 | 0 |
| double | 1,080 | 144 | 96 | 0 | 1,032 | 28 | 0 | 20 | 0 | 0 |
| squigly | 1,184 | 184 | 120 | 0 | 1,120 | 0 | 8 | 56 | 0 | 0 |
| bigband | 1,072 | 188 | 108 | 0 | 992 | 68 | 8 | 4 | 0 | 0 |
| fukua | 1,136 | 176 | 152 | 0 | 1,112 | 0 | 0 | 24 | 0 | 0 |
| eliza | 1,112 | 304 | 96 | 0 | 904 | 56 | 104 | 48 | 0 | 0 |
| beowulf | 1,040 | 288 | 160 | 0 | 912 | 60 | 16 | 52 | 0 | 0 |
| robofortune | 1,096 | 257 | 92 | 0 | 931 | 40 | 4 | 121 | 0 | 0 |
| annie | 1,312 | 308 | 156 | 0 | 1,160 | 28 | 0 | 124 | 0 | 0 |
| blackdahlia | 1,216 | 192 | 28 | 0 | 1,052 | 16 | 0 | 148 | 0 | 0 |
| marie | 1,120 | 88 | 14 | 0 | 1,046 | 50 | 0 | 24 | 0 | 0 |
| Total | 19,544 | 3,367 | 1,412 | 0 | 17,589 | 622 | 220 | 1,113 | 0 | 0 |

## First differences

| Change | Inputs |
| --- | ---: |
| Cleared | 1,404 |
| Unchanged | 512 |
| Cleared, still open | 164 |
| Later | 88 |
| Same tick, fields changed | 22 |

## Changed cases

Ticks start at zero. Fields are relative to the tested fighter. A dash means no recorded mismatch.

| Input | Change | Before | After | First fields before | First fields after |
| --- | --- | ---: | ---: | --- | --- |
| `parasoul.vs-parasoul.p1.j-b-wk.block.r` | Exposed unreached | 46 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-b-wk.block.l` | Exposed unreached | 46 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-b-wk.block.r` | Exposed unreached | 47 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-b-wk.block.l` | Exposed unreached | 47 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-d-mk.close.r` | Host match | 36 | — | owner.stop | — |
| `parasoul.vs-parasoul.p1.j-d-mk.close.l` | Host match | 36 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk.close.r` | Host match | 36 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk.close.l` | Host match | 36 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk.block.r` | Exposed unreached | 44 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `parasoul.vs-parasoul.p2.j-d-mk.block.l` | Exposed unreached | 44 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `parasoul.vs-parasoul.p1.j-hp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-hp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-hp.block.r` | Host match | 57 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p2.j-hp.block.l` | Host match | 57 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-filia.p2.j-hp.block.r` | Host match | 57 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-filia.p2.j-hp.block.l` | Host match | 57 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `parasoul.vs-parasoul.p1.j-b-wk-descent-hit.contact.r` | Host match | 38 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-parasoul.p1.j-b-wk-descent-hit.contact.l` | Host match | 38 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-parasoul.p2.j-b-wk-descent-hit.contact.r` | Host match | 38 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-parasoul.p2.j-b-wk-descent-hit.contact.l` | Host match | 38 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-filia.p1.j-b-wk-descent-hit.contact.r` | Host match | 39 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-filia.p1.j-b-wk-descent-hit.contact.l` | Host match | 39 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-filia.p2.j-b-wk-descent-hit.contact.r` | Host match | 39 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-filia.p2.j-b-wk-descent-hit.contact.l` | Host match | 39 | — | opponent.facing, opponent.vx | — |
| `parasoul.vs-parasoul.p1.j-d-mk-descent-hit.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p1.j-d-mk-descent-hit.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk-descent-hit.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk-descent-hit.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-filia.p1.j-d-mk-descent-hit.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-filia.p1.j-d-mk-descent-hit.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-filia.p2.j-d-mk-descent-hit.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-filia.p2.j-d-mk-descent-hit.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p1.j-d-mk-descent-block.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p1.j-d-mk-descent-block.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk-descent-block.contact.r` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-parasoul.p2.j-d-mk-descent-block.contact.l` | Host match | 30 | — | owner.stop | — |
| `parasoul.vs-filia.p1.j-d-mk-descent-block.contact.r` | Host match | 41 | — | owner.stop | — |
| `parasoul.vs-filia.p1.j-d-mk-descent-block.contact.l` | Host match | 41 | — | owner.stop | — |
| `parasoul.vs-filia.p2.j-d-mk-descent-block.contact.r` | Host match | 41 | — | owner.stop | — |
| `parasoul.vs-filia.p2.j-d-mk-descent-block.contact.l` | Host match | 41 | — | owner.stop | — |
| `peacock.vs-peacock.p2.j-lk.block.r` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `peacock.vs-peacock.p2.j-lk.block.l` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `peacock.vs-filia.p2.j-lk.block.r` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `peacock.vs-filia.p2.j-lk.block.l` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `peacock.vs-peacock.p1.j-mk-f.block.r` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.j-mk-f.block.l` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk-f.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk-f.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk-f.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk-f.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.j-mk-b.block.r` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.j-mk-b.block.l` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk-b.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk-b.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk-b.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk-b.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.j-mk.block.r` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.j-mk.block.l` | Exposed unreached | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p2.j-mk.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk.block.r` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-filia.p2.j-mk.block.l` | Exposed unreached | 67 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `peacock.vs-peacock.p1.forward-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p1.forward-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p2.forward-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p2.forward-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p1.forward-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p1.forward-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p2.forward-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p2.forward-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p1.back-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p1.back-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p2.back-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-peacock.p2.back-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p1.back-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p1.back-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p2.back-grab.throw.r` | Match with revised original | 105 | — | opponent.stop | — |
| `peacock.vs-filia.p2.back-grab.throw.l` | Match with revised original | 105 | — | opponent.stop | — |
| `umbrella.vs-umbrella.p1.j-hp.whiff.r` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.j-hp.whiff.l` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.j-hp.whiff.r` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.j-hp.whiff.l` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.j-hp.whiff.r` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.j-hp.whiff.l` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.j-hp.whiff.r` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.j-hp.whiff.l` | Host match | 50 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.j-hp.close.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p1.j-hp.close.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p2.j-hp.close.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p2.j-hp.close.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p1.j-hp.close.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p1.j-hp.close.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p2.j-hp.close.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p2.j-hp.close.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p1.j-hp.block.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p1.j-hp.block.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p2.j-hp.block.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p2.j-hp.block.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p1.j-hp.block.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p1.j-hp.block.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p2.j-hp.block.r` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-filia.p2.j-hp.block.l` | Host match | 50 | — | owner.eligible | — |
| `umbrella.vs-umbrella.p1.j-hk.block.r` | Host match | 65 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `umbrella.vs-umbrella.p1.j-hk.block.l` | Host match | 65 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `umbrella.vs-umbrella.p2.j-hk.block.r` | Host match | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `umbrella.vs-umbrella.p2.j-hk.block.l` | Host match | 66 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `umbrella.vs-umbrella.p1.s-lk.block.r` | Host match | 37 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-lk.block.l` | Host match | 37 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-lk.block.r` | Host match | 37 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-lk.block.l` | Host match | 37 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-filia.p1.s-lk.block.r` | Host match | 37 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-filia.p1.s-lk.block.l` | Host match | 37 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-filia.p2.s-lk.block.r` | Host match | 37 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-filia.p2.s-lk.block.l` | Host match | 37 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.b-mp.close.r` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.b-mp.close.l` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.b-mp.close.r` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.b-mp.close.l` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.b-mp.close.r` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.b-mp.close.l` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.b-mp.close.r` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.b-mp.close.l` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.b-mp.block.r` | Host match | 6 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.b-mp.block.l` | Host match | 6 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.b-mp.block.r` | Host match | 7 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.b-mp.block.l` | Host match | 7 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-filia.p1.b-mp.block.r` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.b-mp.block.l` | Host match | 55 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.b-mp.block.r` | Host match | 7 | — | opponent.move, opponent.pose, opponent.record | — |
| `umbrella.vs-filia.p2.b-mp.block.l` | Host match | 7 | — | opponent.move, opponent.pose, opponent.record | — |
| `umbrella.vs-umbrella.p1.c-hp.close.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-hp.close.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-hp.close.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-hp.close.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-hp.close.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-hp.close.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-hp.close.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-hp.close.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-hp.block.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-hp.block.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-hp.block.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-hp.block.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-hp.block.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-hp.block.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-hp.block.r` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-hp.block.l` | Host match | 30 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-f-hp.close.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p1.s-f-hp.close.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp.close.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp.close.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p1.s-f-hp.close.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p1.s-f-hp.close.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p2.s-f-hp.close.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p2.s-f-hp.close.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p1.s-f-hp.block.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p1.s-f-hp.block.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp.block.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp.block.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p1.s-f-hp.block.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p1.s-f-hp.block.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p2.s-f-hp.block.r` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-filia.p2.s-f-hp.block.l` | Host match | 20 | — | opponent.life, opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `umbrella.vs-umbrella.p1.c-hk.close.r` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p1.c-hk.close.l` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p2.c-hk.close.r` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p2.c-hk.close.l` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-filia.p1.c-hk.close.r` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-filia.p1.c-hk.close.l` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-filia.p2.c-hk.close.r` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-filia.p2.c-hk.close.l` | Host match | 21 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p1.s-hk.close.r` | Exposed unsupported | 28 | — | opponent.move, opponent.pose, opponent.record | — |
| `umbrella.vs-umbrella.p1.s-hk.close.l` | Exposed unsupported | 28 | — | opponent.move, opponent.pose, opponent.record | — |
| `umbrella.vs-umbrella.p2.s-hk.close.r` | Exposed unsupported | 28 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-hk.close.l` | Exposed unsupported | 28 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-hk.block.r` | Exposed unsupported | 21 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-hk.block.l` | Exposed unsupported | 21 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-hk.block.r` | Exposed unsupported | 22 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-hk.block.l` | Exposed unsupported | 22 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-filia.p2.s-hk.block.r` | Exposed unsupported | 22 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-filia.p2.s-hk.block.l` | Exposed unsupported | 22 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-hungernrush.special.r` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p1.s-hungernrush.special.l` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p2.s-hungernrush.special.r` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p2.s-hungernrush.special.l` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p1.s-hungernrush.special.r` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p1.s-hungernrush.special.l` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p2.s-hungernrush.special.r` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p2.s-hungernrush.special.l` | Host match | 51 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p1.s-hungernrush.release.r` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p1.s-hungernrush.release.l` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p2.s-hungernrush.release.r` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p2.s-hungernrush.release.l` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p1.s-hungernrush.release.r` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p1.s-hungernrush.release.l` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p2.s-hungernrush.release.r` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-filia.p2.s-hungernrush.release.l` | Host match | 141 | — | owner.vy, owner.x, owner.y | — |
| `umbrella.vs-umbrella.p1.s-slurpnslide.special.r` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p1.s-slurpnslide.special.l` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p2.s-slurpnslide.special.r` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p2.s-slurpnslide.special.l` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p1.s-slurpnslide.special.r` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p1.s-slurpnslide.special.l` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p2.s-slurpnslide.special.r` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p2.s-slurpnslide.special.l` | Host match | 60 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p1.s-slurpnslide.release.r` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p1.s-slurpnslide.release.l` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p2.s-slurpnslide.release.r` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p2.s-slurpnslide.release.l` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p1.s-slurpnslide.release.r` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p1.s-slurpnslide.release.l` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p2.s-slurpnslide.release.r` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-filia.p2.s-slurpnslide.release.l` | Host match | 150 | — | owner.vx, owner.x | — |
| `umbrella.vs-umbrella.p1.s-mk-to-s-hk.cancel.r` | Exposed unsupported | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.s-mk-to-s-hk.cancel.l` | Exposed unsupported | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-mk-to-s-hk.cancel.r` | Exposed unsupported | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p2.s-mk-to-s-hk.cancel.l` | Exposed unsupported | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-mp-to-c-hp.cancel.r` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-mp-to-c-hp.cancel.l` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-mp-to-c-hp.cancel.r` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.c-mp-to-c-hp.cancel.l` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-mp-to-c-hp.cancel.r` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p1.c-mp-to-c-hp.cancel.l` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-mp-to-c-hp.cancel.r` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-filia.p2.c-mp-to-c-hp.cancel.l` | Host match | 53 | — | owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p1.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p2.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p2.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-filia.p1.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-filia.p1.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-filia.p2.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-filia.p2.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.facing | — |
| `umbrella.vs-umbrella.p1.j-mp-to-j-hp.cancel.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.j-mp-to-j-hp.cancel.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.j-mp-to-j-hp.cancel.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p2.j-mp-to-j-hp.cancel.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.j-mp-to-j-hp.cancel.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p1.j-mp-to-j-hp.cancel.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.j-mp-to-j-hp.cancel.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-filia.p2.j-mp-to-j-hp.cancel.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `umbrella.vs-umbrella.p1.j-mk-to-j-hk.cancel.r` | Host match | 70 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.vy | — |
| `umbrella.vs-umbrella.p1.j-mk-to-j-hk.cancel.l` | Host match | 70 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.vy | — |
| `umbrella.vs-umbrella.p2.j-mk-to-j-hk.cancel.r` | Host match | 70 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.vy | — |
| `umbrella.vs-umbrella.p2.j-mk-to-j-hk.cancel.l` | Host match | 70 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.vy | — |
| `umbrella.vs-umbrella.p1.s-f-hp-early.contact.r` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop | — |
| `umbrella.vs-umbrella.p1.s-f-hp-early.contact.l` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp-early.contact.r` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop | — |
| `umbrella.vs-umbrella.p2.s-f-hp-early.contact.l` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop | — |
| `cerebella.vs-filia.p1.j-lp.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `cerebella.vs-filia.p1.j-lp.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `cerebella.vs-filia.p2.j-lp.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `cerebella.vs-filia.p2.j-lp.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `cerebella.vs-cerebella.p1.j-d-mp.close.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp.close.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp.close.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp.close.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p1.j-d-mp.close.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p1.j-d-mp.close.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p2.j-d-mp.close.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p2.j-d-mp.close.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp.block.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp.block.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp.block.r` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp.block.l` | Exposed unreached | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-hp.block.r` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p1.j-hp.block.l` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p2.j-hp.block.r` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p2.j-hp.block.l` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-filia.p1.j-hp.block.r` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-filia.p1.j-hp.block.l` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-filia.p2.j-hp.block.r` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-filia.p2.j-hp.block.l` | Host match | 13 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p1.s-mp.close.r` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p1.s-mp.close.l` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p2.s-mp.close.r` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p2.s-mp.close.l` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p1.s-f-hp.close.r` | Host match | 25 | — | opponent.move, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p1.s-f-hp.close.l` | Host match | 25 | — | opponent.move, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p2.s-f-hp.close.r` | Host match | 25 | — | opponent.move, opponent.record | — |
| `cerebella.vs-cerebella.p2.s-f-hp.close.l` | Host match | 25 | — | opponent.move, opponent.record | — |
| `cerebella.vs-cerebella.p1.s-mp-to-s-hp.cancel.r` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p1.s-mp-to-s-hp.cancel.l` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record | — |
| `cerebella.vs-cerebella.p2.s-mp-to-s-hp.cancel.r` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p2.s-mp-to-s-hp.cancel.l` | Host match | 16 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `cerebella.vs-cerebella.p1.j-d-mp-ready-hit.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp-ready-hit.contact.l` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp-ready-hit.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp-ready-hit.contact.l` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p1.j-d-mp-ready-hit.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p1.j-d-mp-ready-hit.contact.l` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p2.j-d-mp-ready-hit.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-filia.p2.j-d-mp-ready-hit.contact.l` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp-ready-block.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p1.j-d-mp-ready-block.contact.l` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp-ready-block.contact.r` | Host match | 42 | — | owner.eligible | — |
| `cerebella.vs-cerebella.p2.j-d-mp-ready-block.contact.l` | Host match | 42 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p1.j-mk.close.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p1.j-mk.close.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p2.j-mk.close.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p2.j-mk.close.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p1.j-mk.close.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p1.j-mk.close.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p2.j-mk.close.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p2.j-mk.close.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p1.j-mk.block.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p1.j-mk.block.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p2.j-mk.block.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-msfortune.p2.j-mk.block.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p1.j-mk.block.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p1.j-mk.block.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p2.j-mk.block.r` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p2.j-mk.block.l` | Host match | 30 | — | owner.vy, owner.y | — |
| `msfortune.vs-filia.p1.s-hp.block.l` | Host match | 50 | — | opponent.move, opponent.pose | — |
| `msfortune.vs-filia.p2.s-hp.block.r` | Host match | 50 | — | opponent.move, opponent.pose | — |
| `msfortune.vs-msfortune.p1.j-taildive.super.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p1.j-taildive.super.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p2.j-taildive.super.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p2.j-taildive.super.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p1.j-taildive.super.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p1.j-taildive.super.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p2.j-taildive.super.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p2.j-taildive.super.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p1.s-bbx.super.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p1.s-bbx.super.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p2.s-bbx.super.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p2.s-bbx.super.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p1.s-bbx.super.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p1.s-bbx.super.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p2.s-bbx.super.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p2.s-bbx.super.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p1.j-taildive-min.meter.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p1.j-taildive-min.meter.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p2.j-taildive-min.meter.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p2.j-taildive-min.meter.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p1.j-taildive-min.meter.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p1.j-taildive-min.meter.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p2.j-taildive-min.meter.r` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-filia.p2.j-taildive-min.meter.l` | Host match | 60 | — | owner.move, owner.record | — |
| `msfortune.vs-msfortune.p1.j-taildive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-msfortune.p1.j-taildive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-msfortune.p2.j-taildive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-msfortune.p2.j-taildive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-filia.p1.j-taildive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-filia.p1.j-taildive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-filia.p2.j-taildive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-filia.p2.j-taildive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left | — |
| `msfortune.vs-msfortune.p1.s-bbx-min.meter.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p1.s-bbx-min.meter.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p2.s-bbx-min.meter.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p2.s-bbx-min.meter.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p1.s-bbx-min.meter.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p1.s-bbx-min.meter.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p2.s-bbx-min.meter.r` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-filia.p2.s-bbx-min.meter.l` | Host match | 101 | — | owner.eligible | — |
| `msfortune.vs-msfortune.p1.s-bbx-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-msfortune.p1.s-bbx-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-msfortune.p2.s-bbx-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-msfortune.p2.s-bbx-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-filia.p1.s-bbx-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-filia.p1.s-bbx-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-filia.p2.s-bbx-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `msfortune.vs-filia.p2.s-bbx-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.ticks_left | — |
| `painwheel.vs-painwheel.p1.forward-grab.throw.r` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p1.forward-grab.throw.l` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.forward-grab.throw.r` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.forward-grab.throw.l` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.forward-grab.throw.r` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.forward-grab.throw.l` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.forward-grab.throw.r` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.forward-grab.throw.l` | Match with revised original | 61 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p1.back-grab.throw.r` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p1.back-grab.throw.l` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.back-grab.throw.r` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.back-grab.throw.l` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.back-grab.throw.r` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.back-grab.throw.l` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.back-grab.throw.r` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.back-grab.throw.l` | Exposed unreached | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p1.j-gaebolga.super.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p1.j-gaebolga.super.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga.super.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga.super.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga.super.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga.super.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga.super.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga.super.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p1.s-crawl.super.r` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p1.s-crawl.super.l` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl.super.r` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl.super.l` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl.super.r` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl.super.l` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl.super.r` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl.super.l` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p1.s-superspindash.super.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p1.s-superspindash.super.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p2.s-superspindash.super.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p2.s-superspindash.super.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p1.s-superspindash.super.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p1.s-superspindash.super.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p2.s-superspindash.super.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p2.s-superspindash.super.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p1.j-gaebolga-min.meter.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p1.j-gaebolga-min.meter.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga-min.meter.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga-min.meter.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga-min.meter.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga-min.meter.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga-min.meter.r` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga-min.meter.l` | Host match | 85 | — | owner.y | — |
| `painwheel.vs-painwheel.p1.j-gaebolga-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-painwheel.p1.j-gaebolga-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-painwheel.p2.j-gaebolga-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-filia.p1.j-gaebolga-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-filia.p2.j-gaebolga-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy, owner.y | — |
| `painwheel.vs-painwheel.p1.s-crawl-min.meter.r` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p1.s-crawl-min.meter.l` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl-min.meter.r` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl-min.meter.l` | Later | 95 | 106 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl-min.meter.r` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl-min.meter.l` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl-min.meter.r` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl-min.meter.l` | Later | 95 | 106 | opponent.vy | owner.eligible |
| `painwheel.vs-painwheel.p1.s-crawl-below.meter.r` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-painwheel.p1.s-crawl-below.meter.l` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl-below.meter.r` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-painwheel.p2.s-crawl-below.meter.l` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl-below.meter.r` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-filia.p1.s-crawl-below.meter.l` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl-below.meter.r` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-filia.p2.s-crawl-below.meter.l` | Later | 6 | 106 | owner.move, owner.pose, owner.ticks_left | owner.eligible |
| `painwheel.vs-painwheel.p1.s-superspindash-min.meter.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p1.s-superspindash-min.meter.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p2.s-superspindash-min.meter.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-painwheel.p2.s-superspindash-min.meter.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p1.s-superspindash-min.meter.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p1.s-superspindash-min.meter.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p2.s-superspindash-min.meter.r` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p2.s-superspindash-min.meter.l` | Later | 16 | 125 | owner.pose, owner.record, owner.ticks_left | opponent.x |
| `painwheel.vs-filia.p1.j-lk-to-j-mk.cancel.r` | Host match | 81 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `painwheel.vs-filia.p1.j-lk-to-j-mk.cancel.l` | Host match | 81 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `painwheel.vs-filia.p2.j-lk-to-j-mk.cancel.r` | Host match | 81 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `painwheel.vs-filia.p2.j-lk-to-j-mk.cancel.l` | Host match | 81 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `painwheel.vs-painwheel.p1.back-grab-reverse.contact.r` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p1.back-grab-reverse.contact.l` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.back-grab-reverse.contact.r` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-painwheel.p2.back-grab-reverse.contact.l` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.back-grab-reverse.contact.r` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p1.back-grab-reverse.contact.l` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.back-grab-reverse.contact.r` | Match with revised original | 59 | — | opponent.stop | — |
| `painwheel.vs-filia.p2.back-grab-reverse.contact.l` | Match with revised original | 59 | — | opponent.stop | — |
| `valentine.vs-filia.p1.j-mp.close.r` | Host match | 87 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `valentine.vs-filia.p1.j-mp.close.l` | Host match | 87 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `valentine.vs-filia.p2.j-mp.close.r` | Host match | 87 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `valentine.vs-filia.p2.j-mp.close.l` | Host match | 87 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `valentine.vs-valentine.p1.j-mk.block.r` | Host match | 71 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-valentine.p1.j-mk.block.l` | Host match | 71 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-valentine.p1.c-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `valentine.vs-valentine.p1.c-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `valentine.vs-valentine.p2.c-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `valentine.vs-valentine.p2.c-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `valentine.vs-filia.p1.c-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p1.c-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p2.c-mp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p2.c-mp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-valentine.p1.s-mk.close.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p1.s-mk.close.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-mk.close.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-mk.close.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-mk.close.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-mk.close.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-mk.close.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-mk.close.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p1.s-mk.block.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p1.s-mk.block.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-mk.block.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-mk.block.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-mk.block.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-mk.block.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-mk.block.r` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-mk.block.l` | Host match | 33 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.c-hp.block.r` | Host match | 71 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p1.c-hp.block.l` | Host match | 71 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p2.c-hp.block.r` | Host match | 71 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-filia.p2.c-hp.block.l` | Host match | 71 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `valentine.vs-valentine.p1.j-alphablade-l.special.r` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p1.j-alphablade-l.special.l` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p2.j-alphablade-l.special.r` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p2.j-alphablade-l.special.l` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p1.j-alphablade-l.special.r` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p1.j-alphablade-l.special.l` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p2.j-alphablade-l.special.r` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p2.j-alphablade-l.special.l` | Host match | 74 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p1.j-alphablade-m.special.r` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p1.j-alphablade-m.special.l` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p2.j-alphablade-m.special.r` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p2.j-alphablade-m.special.l` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p1.j-alphablade-m.special.r` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p1.j-alphablade-m.special.l` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p2.j-alphablade-m.special.r` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-filia.p2.j-alphablade-m.special.l` | Host match | 83 | — | owner.move, owner.record, owner.ticks_left | — |
| `valentine.vs-valentine.p1.s-lk-to-s-mk.cancel.r` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p1.s-lk-to-s-mk.cancel.l` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-lk-to-s-mk.cancel.r` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p2.s-lk-to-s-mk.cancel.l` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-lk-to-s-mk.cancel.r` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-filia.p1.s-lk-to-s-mk.cancel.l` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-lk-to-s-mk.cancel.r` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-filia.p2.s-lk-to-s-mk.cancel.l` | Host match | 52 | — | owner.ticks_left | — |
| `valentine.vs-valentine.p1.j-wk-descent-block.contact.r` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-valentine.p1.j-wk-descent-block.contact.l` | Exposed unreached | 52 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-valentine.p2.j-wk-descent-block.contact.r` | Exposed unreached | 53 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-valentine.p2.j-wk-descent-block.contact.l` | Exposed unreached | 53 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `valentine.vs-filia.p2.j-wk-descent-block.contact.r` | Exposed unreached | 53 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `valentine.vs-filia.p2.j-wk-descent-block.contact.l` | Exposed unreached | 53 | — | opponent.move, opponent.pose, opponent.record, opponent.vx, opponent.x | — |
| `double.vs-filia.p1.j-lk.block.r` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `double.vs-filia.p1.j-lk.block.l` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `double.vs-filia.p2.j-lk.block.r` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `double.vs-filia.p2.j-lk.block.l` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx | — |
| `double.vs-double.p1.s-lp.block.r` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-double.p1.s-lp.block.l` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-double.p2.s-lp.block.r` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-double.p2.s-lp.block.l` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-filia.p1.s-lp.block.r` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-filia.p1.s-lp.block.l` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-filia.p2.s-lp.block.r` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-filia.p2.s-lp.block.l` | Host match | 40 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `double.vs-double.p1.s-mp.close.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-mp.close.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-mp.close.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-mp.close.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-mp.close.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-mp.close.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-mp.close.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-mp.close.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-mp.block.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-mp.block.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-mp.block.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-mp.block.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-mp.block.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-mp.block.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-mp.block.r` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-mp.block.l` | Host match | 26 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-hp.close.r` | Host match | 25 | — | opponent.move, opponent.record, opponent.ticks_left | — |
| `double.vs-double.p1.s-hp.close.l` | Host match | 25 | — | opponent.move, opponent.record, opponent.ticks_left | — |
| `double.vs-double.p2.s-hp.close.r` | Host match | 25 | — | opponent.move, opponent.record | — |
| `double.vs-double.p2.s-hp.close.l` | Host match | 25 | — | opponent.move, opponent.record | — |
| `double.vs-double.p1.air-grab.throw.r` | Host match | 69 | — | owner.stop | — |
| `double.vs-double.p1.air-grab.throw.l` | Host match | 69 | — | owner.stop | — |
| `double.vs-double.p2.air-grab.throw.r` | Host match | 69 | — | owner.stop | — |
| `double.vs-double.p2.air-grab.throw.l` | Host match | 69 | — | owner.stop | — |
| `double.vs-filia.p1.air-grab.throw.r` | Host match | 69 | — | owner.stop | — |
| `double.vs-filia.p1.air-grab.throw.l` | Host match | 69 | — | owner.stop | — |
| `double.vs-filia.p2.air-grab.throw.r` | Host match | 69 | — | owner.stop | — |
| `double.vs-filia.p2.air-grab.throw.l` | Host match | 69 | — | owner.stop | — |
| `double.vs-double.p1.s-rushhour.super.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p1.s-rushhour.super.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p2.s-rushhour.super.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p2.s-rushhour.super.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p1.s-rushhour.super.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p1.s-rushhour.super.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p2.s-rushhour.super.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p2.s-rushhour.super.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p1.s-snapout-a1.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p1.s-snapout-a1.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p2.s-snapout-a1.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p2.s-snapout-a1.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p1.s-snapout-a1.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p1.s-snapout-a1.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p2.s-snapout-a1.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p2.s-snapout-a1.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p1.s-snapout-a2.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p1.s-snapout-a2.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p2.s-snapout-a2.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p2.s-snapout-a2.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p1.s-snapout-a2.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p1.s-snapout-a2.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p2.s-snapout-a2.special.r` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-filia.p2.s-snapout-a2.special.l` | Host match | 84 | — | owner.move, owner.record | — |
| `double.vs-double.p1.s-stabbingpeach-m.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-stabbingpeach-m.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-m.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-m.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-m.special.r` | Host match | 58 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-m.special.l` | Host match | 58 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-m.special.r` | Host match | 58 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-m.special.l` | Host match | 58 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-stabbingpeach-m.release.r` | Host match | 148 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-stabbingpeach-m.release.l` | Host match | 148 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-m.release.r` | Host match | 148 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-m.release.l` | Host match | 148 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-m.release.r` | Host match | 148 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-m.release.l` | Host match | 148 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-m.release.r` | Host match | 148 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-m.release.l` | Host match | 148 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-stabbingpeach-h.special.r` | Host match | 64 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-stabbingpeach-h.special.l` | Host match | 64 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-h.special.r` | Host match | 64 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p2.s-stabbingpeach-h.special.l` | Host match | 64 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-h.special.r` | Host match | 64 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-h.special.l` | Host match | 64 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-h.special.r` | Host match | 64 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-h.special.l` | Host match | 64 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-h.release.r` | Host match | 154 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p1.s-stabbingpeach-h.release.l` | Host match | 154 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-h.release.r` | Host match | 154 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-filia.p2.s-stabbingpeach-h.release.l` | Host match | 154 | — | opponent.life, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, owner.hits, owner.stop | — |
| `double.vs-double.p1.s-rushhour-min.meter.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p1.s-rushhour-min.meter.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p2.s-rushhour-min.meter.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p2.s-rushhour-min.meter.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p1.s-rushhour-min.meter.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p1.s-rushhour-min.meter.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p2.s-rushhour-min.meter.r` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-filia.p2.s-rushhour-min.meter.l` | Later | 141 | 223 | opponent.vx, opponent.vy | opponent.x |
| `double.vs-double.p1.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p2.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p1.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-filia.p2.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.active, owner.damage, owner.pose, owner.record, owner.ticks_left | — |
| `double.vs-double.p1.s-mp-to-s-hp.cancel.r` | Host match | 47 | — | opponent.move, opponent.record | — |
| `double.vs-double.p1.s-mp-to-s-hp.cancel.l` | Host match | 47 | — | opponent.move, opponent.record | — |
| `double.vs-double.p2.s-mp-to-s-hp.cancel.r` | Host match | 47 | — | opponent.move, opponent.record | — |
| `double.vs-double.p2.s-mp-to-s-hp.cancel.l` | Host match | 47 | — | opponent.move, opponent.record | — |
| `squigly.vs-squigly.p1.j-mk.close.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p1.j-mk.close.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-mk.close.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-mk.close.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-mk.close.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-mk.close.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-mk.close.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-mk.close.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p1.j-mk.block.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p1.j-mk.block.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-mk.block.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-mk.block.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-mk.block.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-mk.block.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-mk.block.r` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-mk.block.l` | Host match | 34 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p1.s-lk.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `squigly.vs-squigly.p1.s-lk.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `squigly.vs-squigly.p2.s-lk.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `squigly.vs-squigly.p2.s-lk.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `squigly.vs-filia.p1.s-lk.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.record | — |
| `squigly.vs-filia.p1.s-lk.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.record | — |
| `squigly.vs-filia.p2.s-lk.block.r` | Host match | 45 | — | opponent.move, opponent.pose, opponent.record | — |
| `squigly.vs-filia.p2.s-lk.block.l` | Host match | 45 | — | opponent.move, opponent.pose, opponent.record | — |
| `squigly.vs-squigly.p1.forward-grab.throw.r` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-squigly.p1.forward-grab.throw.l` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-squigly.p2.forward-grab.throw.r` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-squigly.p2.forward-grab.throw.l` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-filia.p1.forward-grab.throw.r` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-filia.p1.forward-grab.throw.l` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-filia.p2.forward-grab.throw.r` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-filia.p2.forward-grab.throw.l` | Host match | 62 | — | opponent.stop | — |
| `squigly.vs-squigly.p1.back-grab.throw.r` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-squigly.p1.back-grab.throw.l` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-squigly.p2.back-grab.throw.r` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-squigly.p2.back-grab.throw.l` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-filia.p1.back-grab.throw.r` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-filia.p1.back-grab.throw.l` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-filia.p2.back-grab.throw.r` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-filia.p2.back-grab.throw.l` | Host match | 54 | — | opponent.stop | — |
| `squigly.vs-squigly.p1.j-divekick-l.special.r` | Host match | 22 | — | owner.y | — |
| `squigly.vs-squigly.p1.j-divekick-l.special.l` | Host match | 22 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-l.special.r` | Host match | 22 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-l.special.l` | Host match | 22 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-l.special.r` | Host match | 22 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-l.special.l` | Host match | 22 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-l.special.r` | Host match | 22 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-l.special.l` | Host match | 22 | — | owner.y | — |
| `squigly.vs-squigly.p1.j-divekick-m.special.r` | Host match | 24 | — | owner.y | — |
| `squigly.vs-squigly.p1.j-divekick-m.special.l` | Host match | 24 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-m.special.r` | Host match | 24 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-m.special.l` | Host match | 24 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-m.special.r` | Host match | 24 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-m.special.l` | Host match | 24 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-m.special.r` | Host match | 24 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-m.special.l` | Host match | 24 | — | owner.y | — |
| `squigly.vs-squigly.p1.j-divekick-h.special.r` | Host match | 26 | — | owner.y | — |
| `squigly.vs-squigly.p1.j-divekick-h.special.l` | Host match | 26 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-h.special.r` | Host match | 26 | — | owner.y | — |
| `squigly.vs-squigly.p2.j-divekick-h.special.l` | Host match | 26 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-h.special.r` | Host match | 26 | — | owner.y | — |
| `squigly.vs-filia.p1.j-divekick-h.special.l` | Host match | 26 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-h.special.r` | Host match | 26 | — | owner.y | — |
| `squigly.vs-filia.p2.j-divekick-h.special.l` | Host match | 26 | — | owner.y | — |
| `squigly.vs-squigly.p1.dragonstance-dp-l.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-l.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-l.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-l.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-l.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-l.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-l.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-l.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-l.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-l.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-l.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-l.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-l.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-l.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-l.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-l.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-m.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-m.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-m.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-m.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-m.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-m.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-m.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-m.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-m.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-m.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-m.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-m.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-m.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-m.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-m.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-m.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-h.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-h.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-h.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-h.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-h.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-h.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-h.special.r` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-h.special.l` | Host match | 39 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-h.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.dragonstance-dp-h.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-h.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p2.dragonstance-dp-h.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-h.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p1.dragonstance-dp-h.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-h.release.r` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-filia.p2.dragonstance-dp-h.release.l` | Host match | 129 | — | owner.active, owner.damage, owner.eligible, owner.move, owner.pose, owner.record, owner.ticks_left, owner.vy | — |
| `squigly.vs-squigly.p1.j-lk-to-j-mk.cancel.r` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p1.j-lk-to-j-mk.cancel.l` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-lk-to-j-mk.cancel.r` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-squigly.p2.j-lk-to-j-mk.cancel.l` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-lk-to-j-mk.cancel.r` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p1.j-lk-to-j-mk.cancel.l` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-lk-to-j-mk.cancel.r` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `squigly.vs-filia.p2.j-lk-to-j-mk.cancel.l` | Host match | 51 | — | owner.ticks_left, owner.vy, owner.y | — |
| `bigband.vs-bigband.p1.s-lp.block.r` | Host match | 36 | — | opponent.move, opponent.pose | — |
| `bigband.vs-bigband.p1.s-lp.block.l` | Host match | 36 | — | opponent.move, opponent.pose | — |
| `bigband.vs-bigband.p2.s-lp.block.r` | Host match | 36 | — | opponent.move, opponent.pose | — |
| `bigband.vs-bigband.p2.s-lp.block.l` | Host match | 36 | — | opponent.move, opponent.pose | — |
| `bigband.vs-filia.p1.s-lp.block.r` | Host match | 36 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p1.s-lp.block.l` | Host match | 36 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p2.s-lp.block.r` | Host match | 36 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p2.s-lp.block.l` | Host match | 36 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p1.s-hp.block.r` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p1.s-hp.block.l` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p2.s-hp.block.r` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p2.s-hp.block.l` | Host match | 66 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `bigband.vs-filia.p1.s-hk.close.r` | Host match | 91 | — | opponent.x | — |
| `bigband.vs-filia.p1.s-hk.close.l` | Host match | 91 | — | opponent.x | — |
| `bigband.vs-filia.p2.s-hk.close.r` | Host match | 91 | — | opponent.x | — |
| `bigband.vs-filia.p2.s-hk.close.l` | Host match | 91 | — | opponent.x | — |
| `bigband.vs-bigband.p1.s-tambourine-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p1.s-tambourine-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p2.s-tambourine-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p2.s-tambourine-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p1.s-tambourine-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p1.s-tambourine-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p2.s-tambourine-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p2.s-tambourine-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p1.s-brassknuckles-l.special.r` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-l.special.l` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-l.special.r` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-l.special.l` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-l.special.r` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-l.special.l` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-l.special.r` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-l.special.l` | Host match | 54 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-l.release.r` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-l.release.l` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-l.release.r` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-l.release.l` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-l.release.r` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-l.release.l` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-l.release.r` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-l.release.l` | Host match | 144 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-m.special.r` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-m.special.l` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-m.special.r` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-m.special.l` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-m.special.r` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-m.special.l` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-m.special.r` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-m.special.l` | Host match | 58 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p1.s-brassknuckles-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p2.s-brassknuckles-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p2.s-brassknuckles-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p1.s-brassknuckles-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p1.s-brassknuckles-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p2.s-brassknuckles-m.release.r` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-filia.p2.s-brassknuckles-m.release.l` | Host match | 28 | — | owner.move, owner.record, owner.ticks_left | — |
| `bigband.vs-bigband.p1.s-brassknuckles-h.special.r` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-h.special.l` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-h.special.r` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-h.special.l` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-h.special.r` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-h.special.l` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-h.special.r` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-h.special.l` | Host match | 62 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-h.release.r` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-brassknuckles-h.release.l` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-h.release.r` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-brassknuckles-h.release.l` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-h.release.r` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-brassknuckles-h.release.l` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-h.release.r` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-brassknuckles-h.release.l` | Host match | 152 | — | owner.move, owner.pose, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-m.special.r` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-m.special.l` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-m.special.r` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-m.special.l` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-m.special.r` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-m.special.l` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-m.special.r` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-m.special.l` | Host match | 55 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-m.release.r` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-m.release.l` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-m.release.r` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-m.release.l` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-m.release.r` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-m.release.l` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-m.release.r` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-m.release.l` | Host match | 145 | — | owner.move, owner.pose, owner.record, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-h.special.r` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-h.special.l` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-h.special.r` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-h.special.l` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-h.special.r` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-h.special.l` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-h.special.r` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-h.special.l` | Host match | 59 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-h.release.r` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-taketheatrain-h.release.l` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-h.release.r` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p2.s-taketheatrain-h.release.l` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-h.release.r` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p1.s-taketheatrain-h.release.l` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-h.release.r` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-filia.p2.s-taketheatrain-h.release.l` | Host match | 149 | — | owner.move, owner.pose, owner.record, owner.ticks_left, owner.vx, owner.x | — |
| `bigband.vs-bigband.p1.s-mk-to-s-hk.cancel.r` | Host match | 115 | — | opponent.x | — |
| `bigband.vs-bigband.p1.s-mk-to-s-hk.cancel.l` | Host match | 115 | — | opponent.x | — |
| `bigband.vs-bigband.p2.s-mk-to-s-hk.cancel.r` | Host match | 115 | — | opponent.x | — |
| `bigband.vs-bigband.p2.s-mk-to-s-hk.cancel.l` | Host match | 115 | — | opponent.x | — |
| `fukua.vs-fukua.p1.j-hk.close.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p1.j-hk.close.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-hk.close.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-hk.close.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-hk.close.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-hk.close.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-hk.close.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-hk.close.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p1.j-hk.block.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p1.j-hk.block.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-hk.block.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-hk.block.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-hk.block.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-hk.block.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-hk.block.r` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-hk.block.l` | Host match | 22 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p1.s-lk.block.r` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-fukua.p1.s-lk.block.l` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-fukua.p2.s-lk.block.r` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-fukua.p2.s-lk.block.l` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-filia.p1.s-lk.block.r` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-filia.p1.s-lk.block.l` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-filia.p2.s-lk.block.r` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-filia.p2.s-lk.block.l` | Host match | 42 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `fukua.vs-fukua.p1.c-hk.whiff.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-hk.whiff.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.whiff.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.whiff.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.whiff.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.whiff.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.whiff.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.whiff.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-hk.close.r` | Host match | 15 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-hk.close.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.close.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.close.l` | Host match | 15 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.close.r` | Host match | 15 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.close.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.close.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.close.l` | Host match | 15 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-hk.block.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-hk.block.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.block.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-hk.block.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.block.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-hk.block.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.block.r` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-hk.block.l` | Host match | 15 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.j-superdrillkick.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.j-superdrillkick.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.s-twiceshy.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.s-twiceshy.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.s-twiceshy.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.s-twiceshy.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.s-twiceshy.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.s-twiceshy.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.s-twiceshy.super.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.s-twiceshy.super.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.s-superdrillkick.super.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-superdrillkick.super.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-superdrillkick.super.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-superdrillkick.super.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-superdrillkick.super.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-superdrillkick.super.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-superdrillkick.super.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-superdrillkick.super.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-drillrush-m.special.r` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-drillrush-m.special.l` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-drillrush-m.special.r` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-drillrush-m.special.l` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-drillrush-m.special.r` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-drillrush-m.special.l` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-drillrush-m.special.r` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-drillrush-m.special.l` | Host match | 35 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-drillrush-m.release.r` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-drillrush-m.release.l` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-drillrush-m.release.r` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-drillrush-m.release.l` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-drillrush-m.release.r` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-drillrush-m.release.l` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-drillrush-m.release.r` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-drillrush-m.release.l` | Host match | 125 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-drillrush-h.special.r` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-fukua.p1.s-drillrush-h.special.l` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-fukua.p2.s-drillrush-h.special.r` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-fukua.p2.s-drillrush-h.special.l` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-filia.p1.s-drillrush-h.special.r` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-filia.p1.s-drillrush-h.special.l` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-filia.p2.s-drillrush-h.special.r` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-filia.p2.s-drillrush-h.special.l` | Host match | 45 | — | owner.damage, owner.eligible | — |
| `fukua.vs-fukua.p1.s-drillrush-h.release.r` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-fukua.p1.s-drillrush-h.release.l` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-fukua.p2.s-drillrush-h.release.r` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-fukua.p2.s-drillrush-h.release.l` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-filia.p1.s-drillrush-h.release.r` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-filia.p1.s-drillrush-h.release.l` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-filia.p2.s-drillrush-h.release.r` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-filia.p2.s-drillrush-h.release.l` | Host match | 120 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vx, owner.eligible, owner.hits, owner.stop | — |
| `fukua.vs-fukua.p1.j-superdrillkick-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.j-superdrillkick-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.j-superdrillkick-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-fukua.p1.j-superdrillkick-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-fukua.p2.j-superdrillkick-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-filia.p1.j-superdrillkick-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-filia.p2.j-superdrillkick-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `fukua.vs-fukua.p1.s-twiceshy-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.s-twiceshy-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.s-twiceshy-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p2.s-twiceshy-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.s-twiceshy-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p1.s-twiceshy-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.s-twiceshy-min.meter.r` | Host match | 14 | — | owner.y | — |
| `fukua.vs-filia.p2.s-twiceshy-min.meter.l` | Host match | 14 | — | owner.y | — |
| `fukua.vs-fukua.p1.s-twiceshy-below.meter.r` | Control restored | — | — | — | — |
| `fukua.vs-fukua.p1.s-twiceshy-below.meter.l` | Control restored | — | — | — | — |
| `fukua.vs-fukua.p2.s-twiceshy-below.meter.r` | Control restored | — | — | — | — |
| `fukua.vs-fukua.p2.s-twiceshy-below.meter.l` | Control restored | — | — | — | — |
| `fukua.vs-filia.p1.s-twiceshy-below.meter.r` | Control restored | — | — | — | — |
| `fukua.vs-filia.p1.s-twiceshy-below.meter.l` | Control restored | — | — | — | — |
| `fukua.vs-filia.p2.s-twiceshy-below.meter.r` | Control restored | — | — | — | — |
| `fukua.vs-filia.p2.s-twiceshy-below.meter.l` | Control restored | — | — | — | — |
| `fukua.vs-fukua.p1.s-superdrillkick-min.meter.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-superdrillkick-min.meter.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-superdrillkick-min.meter.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p2.s-superdrillkick-min.meter.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-superdrillkick-min.meter.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p1.s-superdrillkick-min.meter.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-superdrillkick-min.meter.r` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-filia.p2.s-superdrillkick-min.meter.l` | Host match | 72 | — | owner.damage | — |
| `fukua.vs-fukua.p1.s-superdrillkick-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-fukua.p1.s-superdrillkick-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-fukua.p2.s-superdrillkick-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-fukua.p2.s-superdrillkick-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-filia.p1.s-superdrillkick-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-filia.p1.s-superdrillkick-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-filia.p2.s-superdrillkick-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-filia.p2.s-superdrillkick-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `fukua.vs-fukua.p1.c-mk-to-c-hk.cancel.r` | Host match | 30 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.c-mk-to-c-hk.cancel.l` | Host match | 30 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-mk-to-c-hk.cancel.r` | Host match | 30 | — | owner.vx, owner.x | — |
| `fukua.vs-fukua.p2.c-mk-to-c-hk.cancel.l` | Host match | 30 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-mk-to-c-hk.cancel.r` | Host match | 30 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-filia.p1.c-mk-to-c-hk.cancel.l` | Host match | 30 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-mk-to-c-hk.cancel.r` | Host match | 30 | — | owner.vx, owner.x | — |
| `fukua.vs-filia.p2.c-mk-to-c-hk.cancel.l` | Host match | 30 | — | opponent.x, owner.vx, owner.x | — |
| `fukua.vs-fukua.p1.j-mk-to-j-hk.cancel.r` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p1.j-mk-to-j-hk.cancel.l` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-mk-to-j-hk.cancel.r` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-fukua.p2.j-mk-to-j-hk.cancel.l` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-mk-to-j-hk.cancel.r` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p1.j-mk-to-j-hk.cancel.l` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-mk-to-j-hk.cancel.r` | Host match | 41 | — | owner.stop, owner.y | — |
| `fukua.vs-filia.p2.j-mk-to-j-hk.cancel.l` | Host match | 41 | — | owner.stop, owner.y | — |
| `eliza.vs-eliza.p1.s-mk.close.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-mk.close.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk.close.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk.close.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk.close.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk.close.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk.close.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk.close.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-mk.block.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-mk.block.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk.block.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk.block.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk.block.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk.block.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk.block.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk.block.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.c-hk.whiff.r` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-hk.whiff.l` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.whiff.r` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.whiff.l` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.whiff.r` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.whiff.l` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.whiff.r` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.whiff.l` | Host match | 23 | — | owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-hk.close.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-hk.close.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.close.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.close.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.close.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.close.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.close.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.close.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-hk.block.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-hk.block.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.block.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-hk.block.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.block.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-hk.block.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.block.r` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-hk.block.l` | Host match | 23 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.j-birddive.super.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p1.j-birddive.super.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p2.j-birddive.super.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p2.j-birddive.super.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p1.j-birddive.super.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p1.j-birddive.super.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p2.j-birddive.super.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p2.j-birddive.super.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p1.s-scarabsuper.super.r` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p1.s-scarabsuper.super.l` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p2.s-scarabsuper.super.r` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p2.s-scarabsuper.super.l` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza.super.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza.super.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza.super.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza.super.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza.super.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza.super.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza.super.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza.super.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p1.j-sek-summon-l.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p1.j-sek-summon-l.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p2.j-sek-summon-l.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p2.j-sek-summon-l.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p1.j-sek-summon-l.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p1.j-sek-summon-l.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p2.j-sek-summon-l.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p2.j-sek-summon-l.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p1.j-sek-summon-h.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p1.j-sek-summon-h.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p2.j-sek-summon-h.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p2.j-sek-summon-h.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p1.j-sek-summon-h.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p1.j-sek-summon-h.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p2.j-sek-summon-h.special.r` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-filia.p2.j-sek-summon-h.special.l` | Same tick, fields changed | 31 | 31 | owner.life, owner.y | owner.life |
| `eliza.vs-eliza.p1.j-birddive-min.meter.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p1.j-birddive-min.meter.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p2.j-birddive-min.meter.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p2.j-birddive-min.meter.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p1.j-birddive-min.meter.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p1.j-birddive-min.meter.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p2.j-birddive-min.meter.r` | Host match | 72 | — | owner.y | — |
| `eliza.vs-filia.p2.j-birddive-min.meter.l` | Host match | 72 | — | owner.y | — |
| `eliza.vs-eliza.p1.j-birddive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-eliza.p1.j-birddive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-eliza.p2.j-birddive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-eliza.p2.j-birddive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-filia.p1.j-birddive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-filia.p1.j-birddive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-filia.p2.j-birddive-below.meter.r` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-filia.p2.j-birddive-below.meter.l` | Exposed unreached | 14 | — | owner.move, owner.pose, owner.ticks_left, owner.vy, owner.y | — |
| `eliza.vs-eliza.p1.s-scarabsuper-min.meter.r` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p1.s-scarabsuper-min.meter.l` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p2.s-scarabsuper-min.meter.r` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p2.s-scarabsuper-min.meter.l` | Host match | 130 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza-min.meter.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza-min.meter.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza-min.meter.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza-min.meter.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza-min.meter.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza-min.meter.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza-min.meter.r` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza-min.meter.l` | Exposed unsupported | 94 | — | owner.y | — |
| `eliza.vs-eliza.p1.s-lk-to-s-mk.cancel.r` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-lk-to-s-mk.cancel.l` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-lk-to-s-mk.cancel.r` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-lk-to-s-mk.cancel.l` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-lk-to-s-mk.cancel.r` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-lk-to-s-mk.cancel.l` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-lk-to-s-mk.cancel.r` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-lk-to-s-mk.cancel.l` | Host match | 36 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-mk-to-s-hk.cancel.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.s-mk-to-s-hk.cancel.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk-to-s-hk.cancel.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p2.s-mk-to-s-hk.cancel.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk-to-s-hk.cancel.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p1.s-mk-to-s-hk.cancel.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk-to-s-hk.cancel.r` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-filia.p2.s-mk-to-s-hk.cancel.l` | Host match | 20 | — | owner.stop | — |
| `eliza.vs-eliza.p1.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p2.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p1.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-mk-to-c-hk.cancel.r` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-filia.p2.c-mk-to-c-hk.cancel.l` | Host match | 42 | — | opponent.x, owner.vx, owner.x | — |
| `eliza.vs-eliza.p1.back-grab-full.contact.r` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-eliza.p1.back-grab-full.contact.l` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-eliza.p2.back-grab-full.contact.r` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-eliza.p2.back-grab-full.contact.l` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-filia.p1.back-grab-full.contact.r` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-filia.p1.back-grab-full.contact.l` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-filia.p2.back-grab-full.contact.r` | Host match | 181 | — | opponent.stop | — |
| `eliza.vs-filia.p2.back-grab-full.contact.l` | Host match | 181 | — | opponent.stop | — |
| `beowulf.vs-beowulf.p1.j-mk.whiff.r` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-mk.whiff.l` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.whiff.r` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.whiff.l` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.whiff.r` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.whiff.l` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.whiff.r` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.whiff.l` | Host match | 49 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-mk.close.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-mk.close.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.close.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.close.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.close.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.close.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.close.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.close.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-mk.block.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-mk.block.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.block.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-mk.block.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.block.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-mk.block.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.block.r` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-mk.block.l` | Host match | 58 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-hp.block.r` | Host match | 60 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `beowulf.vs-filia.p2.j-hp.block.l` | Host match | 60 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `beowulf.vs-filia.p2.j-hk.block.r` | Host match | 63 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `beowulf.vs-filia.p2.j-hk.block.l` | Host match | 63 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx, opponent.x | — |
| `beowulf.vs-beowulf.p1.s-hk.close.r` | Same tick, fields changed | 24 | 24 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | opponent.move, opponent.pose, opponent.ticks_left, opponent.vy |
| `beowulf.vs-beowulf.p1.s-hk.close.l` | Same tick, fields changed | 24 | 24 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | opponent.move, opponent.pose, opponent.ticks_left, opponent.vy |
| `beowulf.vs-beowulf.p2.s-hk.close.r` | Same tick, fields changed | 24 | 24 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | opponent.move, opponent.pose, opponent.ticks_left, opponent.vy |
| `beowulf.vs-beowulf.p2.s-hk.close.l` | Same tick, fields changed | 24 | 24 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vy | opponent.move, opponent.pose, opponent.ticks_left, opponent.vy |
| `beowulf.vs-beowulf.p1.forward-grab.throw.r` | Later | 11 | 26 | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.forward-grab.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.forward-grab.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.forward-grab.throw.l` | Later | 11 | 26 | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.forward-grab.throw.r` | Later | 11 | 26 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.forward-grab.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.forward-grab.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.forward-grab.throw.l` | Later | 11 | 26 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.forward-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.forward-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.forward-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.forward-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.forward-tech.throw.r` | Host match | 11 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.forward-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.forward-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.forward-tech.throw.l` | Host match | 11 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.back-grab.throw.r` | Later | 11 | 26 | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.back-grab.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.back-grab.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.back-grab.throw.l` | Later | 11 | 26 | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.back-grab.throw.r` | Later | 11 | 26 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.back-grab.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.back-grab.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.back-grab.throw.l` | Later | 11 | 26 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.back-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.back-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.back-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.back-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.back-tech.throw.r` | Host match | 11 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.back-tech.throw.l` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.back-tech.throw.r` | Host match | 11 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.back-tech.throw.l` | Host match | 11 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.air-grab.throw.r` | Later | 19 | 34 | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.air-grab.throw.l` | Later | 19 | 51 | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.y |
| `beowulf.vs-beowulf.p2.air-grab.throw.r` | Later | 19 | 51 | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.y |
| `beowulf.vs-beowulf.p2.air-grab.throw.l` | Later | 19 | 34 | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.air-grab.throw.r` | Later | 19 | 34 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-filia.p1.air-grab.throw.l` | Later | 19 | 36 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.y |
| `beowulf.vs-filia.p2.air-grab.throw.r` | Later | 19 | 36 | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.y |
| `beowulf.vs-filia.p2.air-grab.throw.l` | Later | 19 | 34 | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | opponent.x, owner.x |
| `beowulf.vs-beowulf.p1.air-tech.throw.r` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.air-tech.throw.l` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.air-tech.throw.r` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.air-tech.throw.l` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.air-tech.throw.r` | Host match | 19 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.air-tech.throw.l` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.air-tech.throw.r` | Host match | 19 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.air-tech.throw.l` | Host match | 19 | — | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.x, opponent.y, owner.active, owner.eligible, owner.hits, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-organicarm.super.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p1.s-organicarm.super.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p2.s-organicarm.super.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p2.s-organicarm.super.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p1.s-organicarm.super.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p1.s-organicarm.super.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p2.s-organicarm.super.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p2.s-organicarm.super.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster.super.r` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster.super.l` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster.super.r` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster.super.l` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p1.j-tackle-l.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.j-tackle-l.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.j-tackle-l.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.j-tackle-l.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.j-tackle-l.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.j-tackle-l.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.j-tackle-l.special.r` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.j-tackle-l.special.l` | Host match | 58 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.j-tackle-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.j-tackle-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.j-tackle-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.j-tackle-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.j-tackle-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.j-tackle-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.j-tackle-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.j-tackle-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.j-tackle-h.special.r` | Host match | 76 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p1.j-tackle-h.special.l` | Host match | 76 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.j-tackle-h.special.r` | Host match | 76 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.j-tackle-h.special.l` | Host match | 76 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-filia.p1.j-tackle-h.special.r` | Host match | 98 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p1.j-tackle-h.special.l` | Host match | 98 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.j-tackle-h.special.r` | Host match | 98 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-filia.p2.j-tackle-h.special.l` | Host match | 98 | — | owner.move, owner.record, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-tackle-l.special.r` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.s-tackle-l.special.l` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.s-tackle-l.special.r` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.s-tackle-l.special.l` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.s-tackle-l.special.r` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.s-tackle-l.special.l` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.s-tackle-l.special.r` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.s-tackle-l.special.l` | Host match | 52 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.s-tackle-l.release.r` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.s-tackle-l.release.l` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.s-tackle-l.release.r` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p2.s-tackle-l.release.l` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.s-tackle-l.release.r` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p1.s-tackle-l.release.l` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.s-tackle-l.release.r` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-filia.p2.s-tackle-l.release.l` | Host match | 142 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.ticks_left, opponent.vy, owner.hits, owner.stop | — |
| `beowulf.vs-beowulf.p1.s-tackle-m.special.r` | Host match | 70 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-tackle-m.special.l` | Host match | 70 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-tackle-m.special.r` | Host match | 70 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-tackle-m.special.l` | Host match | 70 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-filia.p1.s-tackle-m.special.r` | Host match | 89 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p1.s-tackle-m.special.l` | Host match | 89 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-m.special.r` | Host match | 89 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-m.special.l` | Host match | 89 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-tackle-m.release.r` | Same tick, fields changed | 147 | 147 | opponent.facing | opponent.facing, opponent.move, opponent.pose, opponent.record |
| `beowulf.vs-beowulf.p1.s-tackle-m.release.l` | Host match | 147 | — | opponent.move, opponent.pose, opponent.record | — |
| `beowulf.vs-beowulf.p2.s-tackle-m.release.r` | Host match | 147 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-tackle-m.release.l` | Same tick, fields changed | 147 | 147 | opponent.facing | opponent.facing, opponent.move, opponent.pose, opponent.record, opponent.ticks_left |
| `beowulf.vs-filia.p1.s-tackle-m.release.l` | Host match | 179 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-m.release.r` | Host match | 179 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-tackle-h.special.r` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-tackle-h.special.l` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p2.s-tackle-h.special.r` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p2.s-tackle-h.special.l` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p1.s-tackle-h.special.r` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p1.s-tackle-h.special.l` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-h.special.r` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-h.special.l` | Host match | 97 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-tackle-h.release.r` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-tackle-h.release.l` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p2.s-tackle-h.release.r` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p2.s-tackle-h.release.l` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p1.s-tackle-h.release.r` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p1.s-tackle-h.release.l` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-h.release.r` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-filia.p2.s-tackle-h.release.l` | Host match | 187 | — | owner.move, owner.record | — |
| `beowulf.vs-beowulf.p1.s-organicarm-min.meter.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p1.s-organicarm-min.meter.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p2.s-organicarm-min.meter.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p2.s-organicarm-min.meter.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p1.s-organicarm-min.meter.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p1.s-organicarm-min.meter.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p2.s-organicarm-min.meter.r` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-filia.p2.s-organicarm-min.meter.l` | Host match | 134 | — | owner.vx, owner.x | — |
| `beowulf.vs-beowulf.p1.s-organicarm-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-organicarm-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-organicarm-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-organicarm-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p1.s-organicarm-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p1.s-organicarm-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p2.s-organicarm-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p2.s-organicarm-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-min.meter.r` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-min.meter.l` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-min.meter.r` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-min.meter.l` | Host match | 97 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p1.s-heavenlybuster-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p1.s-heavenlybuster-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p2.s-heavenlybuster-below.meter.r` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-filia.p2.s-heavenlybuster-below.meter.l` | Exposed unreached | 6 | — | owner.move, owner.pose, owner.ticks_left | — |
| `beowulf.vs-beowulf.p1.j-lk-to-j-mk.cancel.r` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p1.j-lk-to-j-mk.cancel.l` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-lk-to-j-mk.cancel.r` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-beowulf.p2.j-lk-to-j-mk.cancel.l` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-lk-to-j-mk.cancel.r` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p1.j-lk-to-j-mk.cancel.l` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-lk-to-j-mk.cancel.r` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `beowulf.vs-filia.p2.j-lk-to-j-mk.cancel.l` | Host match | 65 | — | owner.active, owner.damage, owner.move, owner.pose | — |
| `robofortune.vs-filia.p1.j-mp.close.r` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `robofortune.vs-filia.p1.j-mp.close.l` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `robofortune.vs-filia.p2.j-mp.close.r` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `robofortune.vs-filia.p2.j-mp.close.l` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `robofortune.vs-robofortune.p1.j-mp.block.r` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-robofortune.p1.j-mp.block.l` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-robofortune.p2.j-mp.block.r` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-robofortune.p2.j-mp.block.l` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-filia.p1.j-mp.block.r` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-filia.p1.j-mp.block.l` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-filia.p2.j-mp.block.r` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-filia.p2.j-mp.block.l` | Host match | 28 | — | opponent.vy | — |
| `robofortune.vs-robofortune.p1.j-hk.whiff.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.j-hk.whiff.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.whiff.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.whiff.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.whiff.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.whiff.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.whiff.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.whiff.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.j-hk.close.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.j-hk.close.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.close.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.close.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.close.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.close.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.close.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.close.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.j-hk.block.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.j-hk.block.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.block.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p2.j-hk.block.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.block.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p1.j-hk.block.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.block.r` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-filia.p2.j-hk.block.l` | Host match | 12 | — | owner.active, owner.damage | — |
| `robofortune.vs-robofortune.p1.s-lp.block.r` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-lp.block.l` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-lp.block.r` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-lp.block.l` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-filia.p1.s-lp.block.r` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-filia.p1.s-lp.block.l` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-filia.p2.s-lp.block.r` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-filia.p2.s-lp.block.l` | Host match | 35 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.whiff.r` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.whiff.l` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.whiff.r` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.whiff.l` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.whiff.r` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.whiff.l` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.whiff.r` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.whiff.l` | Host match | 17 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.close.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.close.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.close.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.close.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.close.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.close.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.close.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.close.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.block.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mp.block.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.block.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-mp.block.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.block.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-mp.block.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.block.r` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-mp.block.l` | Host match | 26 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-hk.close.r` | Later | 45 | 70 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p1.s-hk.close.l` | Later | 45 | 70 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p2.s-hk.close.r` | Later | 45 | 70 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p2.s-hk.close.l` | Later | 45 | 70 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p1.s-hk.close.r` | Later | 45 | 71 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p1.s-hk.close.l` | Later | 45 | 71 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p2.s-hk.close.r` | Later | 45 | 71 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p2.s-hk.close.l` | Later | 45 | 71 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p1.s-spinny-l.special.r` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-robofortune.p1.s-spinny-l.special.l` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-robofortune.p2.s-spinny-l.special.r` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-robofortune.p2.s-spinny-l.special.l` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-filia.p1.s-spinny-l.special.r` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-filia.p1.s-spinny-l.special.l` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-filia.p2.s-spinny-l.special.r` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-filia.p2.s-spinny-l.special.l` | Host match | 23 | — | owner.damage | — |
| `robofortune.vs-robofortune.p1.s-spinny-l.release.r` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-robofortune.p1.s-spinny-l.release.l` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-robofortune.p2.s-spinny-l.release.r` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-robofortune.p2.s-spinny-l.release.l` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-filia.p1.s-spinny-l.release.r` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-filia.p1.s-spinny-l.release.l` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-filia.p2.s-spinny-l.release.r` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-filia.p2.s-spinny-l.release.l` | Host match | 113 | — | owner.damage | — |
| `robofortune.vs-robofortune.p1.s-detmode-recharge-m.special.r` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-detmode-recharge-m.special.l` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-detmode-recharge-m.special.r` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-detmode-recharge-m.special.l` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-detmode-recharge-m.special.r` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-detmode-recharge-m.special.l` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-detmode-recharge-m.special.r` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-detmode-recharge-m.special.l` | Exposed unreached | 19 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p2.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p1.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-lp-to-s-mp.cancel.r` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-filia.p2.s-lp-to-s-mp.cancel.l` | Host match | 40 | — | owner.record, owner.ticks_left | — |
| `robofortune.vs-robofortune.p1.s-mk-to-s-hk.cancel.r` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p1.s-mk-to-s-hk.cancel.l` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p2.s-mk-to-s-hk.cancel.r` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-robofortune.p2.s-mk-to-s-hk.cancel.l` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p1.s-mk-to-s-hk.cancel.r` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p1.s-mk-to-s-hk.cancel.l` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p2.s-mk-to-s-hk.cancel.r` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `robofortune.vs-filia.p2.s-mk-to-s-hk.cancel.l` | Later | 71 | 96 | owner.ticks_left | opponent.move, opponent.pose, opponent.record, opponent.stop, opponent.ticks_left, opponent.vx, opponent.vy, opponent.x, opponent.y |
| `annie.vs-annie.p1.j-mk.block.r` | Host match | 59 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `annie.vs-annie.p1.j-mk.block.l` | Host match | 59 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `annie.vs-annie.p1.j-hp.block.r` | Host match | 64 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `annie.vs-annie.p1.j-hp.block.l` | Host match | 64 | — | opponent.move, opponent.pose, opponent.ticks_left, opponent.vx, opponent.x | — |
| `annie.vs-annie.p2.j-hp.block.r` | Host match | 65 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `annie.vs-annie.p2.j-hp.block.l` | Host match | 65 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `annie.vs-filia.p1.j-hp.block.r` | Host match | 65 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `annie.vs-filia.p1.j-hp.block.l` | Host match | 65 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `annie.vs-annie.p1.j-hk.whiff.r` | Host match | 41 | — | owner.vy | — |
| `annie.vs-annie.p1.j-hk.whiff.l` | Host match | 41 | — | owner.vy | — |
| `annie.vs-annie.p2.j-hk.whiff.r` | Host match | 41 | — | owner.vy | — |
| `annie.vs-annie.p2.j-hk.whiff.l` | Host match | 41 | — | owner.vy | — |
| `annie.vs-filia.p1.j-hk.whiff.r` | Host match | 41 | — | owner.vy | — |
| `annie.vs-filia.p1.j-hk.whiff.l` | Host match | 41 | — | owner.vy | — |
| `annie.vs-filia.p2.j-hk.whiff.r` | Host match | 41 | — | owner.vy | — |
| `annie.vs-filia.p2.j-hk.whiff.l` | Host match | 41 | — | owner.vy | — |
| `annie.vs-annie.p1.j-hk.close.r` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-annie.p1.j-hk.close.l` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-annie.p2.j-hk.close.r` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-annie.p2.j-hk.close.l` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-filia.p1.j-hk.close.r` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-filia.p1.j-hk.close.l` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-filia.p2.j-hk.close.r` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-filia.p2.j-hk.close.l` | Host match | 47 | — | opponent.life, opponent.move, opponent.pose, opponent.stop, opponent.vy, owner.hits, owner.stop | — |
| `annie.vs-annie.p1.j-hk.block.r` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-annie.p1.j-hk.block.l` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-annie.p2.j-hk.block.r` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-annie.p2.j-hk.block.l` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-filia.p1.j-hk.block.r` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-filia.p1.j-hk.block.l` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-filia.p2.j-hk.block.r` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-filia.p2.j-hk.block.l` | Host match | 47 | — | owner.eligible | — |
| `annie.vs-annie.p1.s-f-mp.close.r` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx | — |
| `annie.vs-annie.p1.s-f-mp.close.l` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx | — |
| `annie.vs-annie.p2.s-f-mp.close.r` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx | — |
| `annie.vs-annie.p2.s-f-mp.close.l` | Host match | 20 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left, opponent.vx | — |
| `annie.vs-filia.p1.s-f-mp.close.r` | Host match | 20 | — | opponent.vx | — |
| `annie.vs-filia.p1.s-f-mp.close.l` | Host match | 20 | — | opponent.vx | — |
| `annie.vs-filia.p2.s-f-mp.close.r` | Host match | 20 | — | opponent.vx | — |
| `annie.vs-filia.p2.s-f-mp.close.l` | Host match | 20 | — | opponent.vx | — |
| `annie.vs-annie.p1.c-hp.close.r` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-hp.close.l` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-hp.close.r` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-hp.close.l` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-hp.close.r` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-hp.close.l` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-hp.close.r` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-hp.close.l` | Host match | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-hp.block.r` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-hp.block.l` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-hp.block.r` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-hp.block.l` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-hp.block.r` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-hp.block.l` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-hp.block.r` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-hp.block.l` | Exposed unreached | 16 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-hk.close.r` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p1.c-hk.close.l` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-hk.close.r` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-hk.close.l` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-hk.close.r` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-hk.close.l` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-hk.close.r` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-hk.close.l` | Host match | 24 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p1.c-hk.block.r` | Host match | 24 | — | opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p1.c-hk.block.l` | Host match | 24 | — | opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-hk.block.r` | Host match | 24 | — | opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-hk.block.l` | Host match | 24 | — | opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-hk.block.r` | Host match | 24 | — | opponent.move, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-hk.block.l` | Host match | 24 | — | opponent.move, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-hk.block.r` | Host match | 24 | — | opponent.move, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-hk.block.l` | Host match | 24 | — | opponent.move, opponent.stop, opponent.ticks_left, opponent.vx, owner.blocked, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-h.special.r` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-h.special.l` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-h.special.r` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-h.special.l` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-h.special.r` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-h.special.l` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-h.special.r` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-h.special.l` | Host match | 42 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-m.special.r` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-m.special.l` | Host match | 39 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-l.special.r` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.j-reentry-l.special.l` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-l.special.r` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.j-reentry-l.special.l` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-l.special.r` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.j-reentry-l.special.l` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-l.special.r` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.j-reentry-l.special.l` | Host match | 37 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-h.special.r` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-h.special.l` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-h.special.r` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-h.special.l` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-h.special.r` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-h.special.l` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-h.special.r` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-h.special.l` | Host match | 69 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-h.release.r` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-h.release.l` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-h.release.r` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-h.release.l` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-h.release.r` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-h.release.l` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-h.release.r` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-h.release.l` | Host match | 159 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-m.special.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-m.special.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-m.special.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-m.special.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-m.special.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-m.special.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-m.special.r` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-m.special.l` | Host match | 61 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-m.release.r` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-m.release.l` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-m.release.r` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-m.release.l` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-m.release.r` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-m.release.l` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-m.release.r` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-m.release.l` | Host match | 151 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-l.special.r` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-l.special.l` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-l.special.r` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-l.special.l` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-l.special.r` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-l.special.l` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-l.special.r` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-l.special.l` | Host match | 54 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-l.release.r` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.s-destructionpillar-l.release.l` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-l.release.r` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p2.s-destructionpillar-l.release.l` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-l.release.r` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p1.s-destructionpillar-l.release.l` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-l.release.r` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-filia.p2.s-destructionpillar-l.release.l` | Host match | 144 | — | owner.move, owner.record, owner.ticks_left | — |
| `annie.vs-annie.p1.c-mp-to-c-hp.cancel.r` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-mp-to-c-hp.cancel.l` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-mp-to-c-hp.cancel.r` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p2.c-mp-to-c-hp.cancel.l` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-mp-to-c-hp.cancel.r` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.c-mp-to-c-hp.cancel.l` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-mp-to-c-hp.cancel.r` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.c-mp-to-c-hp.cancel.l` | Host match | 37 | — | opponent.vx, opponent.vy | — |
| `annie.vs-annie.p1.c-mk-to-c-hk.cancel.r` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p1.c-mk-to-c-hk.cancel.l` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-mk-to-c-hk.cancel.r` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-annie.p2.c-mk-to-c-hk.cancel.l` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-mk-to-c-hk.cancel.r` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.c-mk-to-c-hk.cancel.l` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-mk-to-c-hk.cancel.r` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p2.c-mk-to-c-hk.cancel.l` | Host match | 48 | — | opponent.life, opponent.stop, opponent.ticks_left, owner.hits, owner.stop, owner.ticks_left | — |
| `annie.vs-filia.p1.j-lk-to-j-mk.cancel.r` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `annie.vs-filia.p1.j-lk-to-j-mk.cancel.l` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.j-lk-to-j-mk.cancel.r` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `annie.vs-filia.p2.j-lk-to-j-mk.cancel.l` | Host match | 78 | — | opponent.move, opponent.pose, opponent.vx, opponent.vy | — |
| `blackdahlia.vs-blackdahlia.p1.j-hp.block.r` | Host match | 56 | — | opponent.move | — |
| `blackdahlia.vs-blackdahlia.p1.j-hp.block.l` | Host match | 56 | — | opponent.move | — |
| `blackdahlia.vs-blackdahlia.p2.j-hp.block.r` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `blackdahlia.vs-blackdahlia.p2.j-hp.block.l` | Host match | 56 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `blackdahlia.vs-blackdahlia.p1.s-hp.close.r` | Host match | 24 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `blackdahlia.vs-blackdahlia.p1.s-hp.close.l` | Host match | 24 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `blackdahlia.vs-blackdahlia.p2.s-hp.close.r` | Host match | 24 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-blackdahlia.p2.s-hp.close.l` | Host match | 24 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-filia.p1.s-hp.close.r` | Host match | 24 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p1.s-hp.close.l` | Host match | 24 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p2.s-hp.close.r` | Host match | 24 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p2.s-hp.close.l` | Host match | 24 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-blackdahlia.p1.forward-grab.throw.l` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-blackdahlia.p2.forward-grab.throw.r` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-filia.p1.forward-grab.throw.l` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-filia.p2.forward-grab.throw.r` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-blackdahlia.p1.back-grab.throw.l` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-blackdahlia.p2.back-grab.throw.r` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-filia.p1.back-grab.throw.l` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-filia.p2.back-grab.throw.r` | Host match | 59 | — | opponent.stop | — |
| `blackdahlia.vs-blackdahlia.p1.s-mp-to-s-hp.cancel.r` | Host match | 50 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-blackdahlia.p1.s-mp-to-s-hp.cancel.l` | Host match | 50 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-blackdahlia.p2.s-mp-to-s-hp.cancel.r` | Host match | 50 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-blackdahlia.p2.s-mp-to-s-hp.cancel.l` | Host match | 50 | — | opponent.move, opponent.pose, opponent.record | — |
| `blackdahlia.vs-filia.p1.s-mp-to-s-hp.cancel.r` | Host match | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p1.s-mp-to-s-hp.cancel.l` | Host match | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p2.s-mp-to-s-hp.cancel.r` | Host match | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `blackdahlia.vs-filia.p2.s-mp-to-s-hp.cancel.l` | Host match | 50 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `marie.vs-marie.p1.s-lp.block.r` | Host match | 38 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `marie.vs-marie.p1.s-lp.block.l` | Host match | 38 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `marie.vs-marie.p2.s-lp.block.r` | Host match | 38 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `marie.vs-marie.p2.s-lp.block.l` | Host match | 38 | — | opponent.move, opponent.pose, opponent.ticks_left | — |
| `marie.vs-filia.p1.s-lp.block.r` | Host match | 38 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `marie.vs-filia.p1.s-lp.block.l` | Host match | 38 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `marie.vs-filia.p2.s-lp.block.r` | Host match | 38 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `marie.vs-filia.p2.s-lp.block.l` | Host match | 38 | — | opponent.move, opponent.pose, opponent.record, opponent.ticks_left | — |
| `marie.vs-marie.p1.forward-grab.throw.r` | Match with revised original | 75 | — | opponent.stop | — |
| `marie.vs-marie.p2.forward-grab.throw.r` | Match with revised original | 75 | — | opponent.stop | — |
| `marie.vs-marie.p2.forward-grab.throw.l` | Match with revised original | 75 | — | opponent.stop | — |
| `marie.vs-filia.p1.forward-grab.throw.r` | Match with revised original | 75 | — | opponent.stop | — |
| `marie.vs-filia.p2.forward-grab.throw.r` | Match with revised original | 75 | — | opponent.stop | — |
| `marie.vs-filia.p2.forward-grab.throw.l` | Match with revised original | 75 | — | opponent.stop | — |
