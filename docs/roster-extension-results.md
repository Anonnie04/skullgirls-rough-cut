# Original reference extensions

Compared `build/roster-full21` and `build/roster-extended` on Windows trace `49669b5e88c2506f047c438a1435b8bef64b7ae7ecb655287f2654bff7e55200`. The input logs are byte-identical for all 17 fighters.

**1,396 additional matches and 0 lost matches.** Of the prior matches, 11,749 stayed matched. Longer original traces exposed 506 new differences at or beyond the prior stop. Those cases remain open.

| Run | Cases | Matched | Different | Unsupported | Unreached | Errors | Checked frames | Frames in matches | Rollback differences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 19,544 | 11,749 | 2,424 | 4,962 | 409 | 0 | 2,203,452 | 1,486,546 | 0 |
| After | 19,544 | 13,145 | 2,930 | 2,978 | 491 | 0 | 2,517,792 | 1,716,342 | 0 |

## Original observations

2,480 result records changed, including 2,472 with new reference keys. For every changed record the audit decompresses both original traces and compares every previously measured field on both players. It checks zero-based tick order, stop boundaries, the requested move and contact outcome, and the first reported difference against the recorded original.

2,480 changed records preserved their entire original prefix (100,028 earlier frames). 2,312 reached later ticks. The net change was +314,340 checked frames. 2,088 changed records have complete original timelines. A complete timeline can still miss its intended action or differ from the Windows trace.

In each of the 136 complete mirror trades, both attacks dealt unblocked damage on the same tick. Impacts fell between ticks 9 and 14. The fighters returned to their starting move between ticks 33 and 66. See [the contact-order checks](roster-simultaneous.md).

## Status changes

| Before | After | Cases |
| --- | --- | ---: |
| different | different | 2,424 |
| matched | matched | 11,749 |
| unreached | unreached | 409 |
| unsupported | different | 506 |
| unsupported | matched | 1,396 |
| unsupported | unreached | 82 |
| unsupported | unsupported | 2,978 |

## Changed records by earlier stop

The last five columns give the new grades. A reference that stops again stays incomplete. A disagreement in an observed prefix still counts as a difference.

| Earlier stop | Changed | Added frames | Matched | Different | Unsupported | Unreached | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conditional or capture descriptor | 720 | 85,632 | 340 | 242 | 130 | 8 | 0 |
| Meter control | 8 | 0 | 8 | 0 | 0 | 0 | 0 |
| Simultaneous strikes | 136 | 16,868 | 136 | 0 | 0 | 0 | 0 |
| annie child | 104 | 11,320 | 24 | 40 | 40 | 0 | 0 |
| beowulf child | 128 | 15,136 | 28 | 52 | 32 | 16 | 0 |
| blackdahlia child | 48 | 5,520 | 24 | 0 | 0 | 24 | 0 |
| eliza child | 80 | 5,544 | 32 | 32 | 16 | 0 | 0 |
| fukua child | 96 | 11,328 | 64 | 32 | 0 | 0 | 0 |
| marie child | 264 | 29,760 | 208 | 16 | 40 | 0 | 0 |
| msfortune child | 48 | 4,592 | 48 | 0 | 0 | 0 | 0 |
| parasoul child | 264 | 46,280 | 168 | 20 | 72 | 4 | 0 |
| peacock child | 416 | 62,888 | 172 | 206 | 8 | 30 | 0 |
| squigly child | 64 | 8,504 | 64 | 0 | 0 | 0 | 0 |
| umbrella child | 16 | 208 | 0 | 16 | 0 | 0 | 0 |
| valentine child | 88 | 10,760 | 80 | 8 | 0 | 0 | 0 |

## By fighter

| Fighter | Changed records | Before matches | After matches | Lost matches | Added frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| parasoul | 272 | 886 | 1,062 | 0 | 47,268 |
| peacock | 424 | 680 | 860 | 0 | 63,884 |
| umbrella | 64 | 676 | 700 | 0 | 3,364 |
| cerebella | 48 | 960 | 984 | 0 | 9,568 |
| msfortune | 56 | 830 | 886 | 0 | 5,588 |
| painwheel | 48 | 756 | 780 | 0 | 8,856 |
| valentine | 184 | 686 | 790 | 0 | 25,140 |
| double | 16 | 760 | 768 | 0 | 1,864 |
| squigly | 184 | 720 | 872 | 0 | 18,992 |
| bigband | 192 | 700 | 788 | 0 | 16,864 |
| fukua | 104 | 656 | 728 | 0 | 12,324 |
| eliza | 88 | 672 | 712 | 0 | 6,540 |
| beowulf | 176 | 468 | 540 | 0 | 20,096 |
| robofortune | 104 | 543 | 607 | 0 | 13,576 |
| annie | 160 | 708 | 740 | 0 | 19,276 |
| blackdahlia | 88 | 584 | 648 | 0 | 10,396 |
| marie | 272 | 464 | 680 | 0 | 30,744 |

## Newly observed differences

Each example is the earliest new difference for that fighter. Values run from original to host.

| Fighter | Cases | Tick | Reproduction ID | Example fields |
| --- | ---: | ---: | --- | --- |
| parasoul | 20 | 219 | `parasoul.vs-parasoul.p1.brigade-1600.corner.l` | `p2_record` 1 → -1, `p2_ticks_left` 4 → 0 |
| peacock | 206 | 32 | `peacock.vs-peacock.p1.bang-triple.projectile.l` | `p2_move` 236 → 20, `p2_record` 1 → 9 |
| umbrella | 16 | 51 | `umbrella.vs-filia.p1.s-hungernrush.special.l` | `vy` 22.0 → 21.5, `x` 2210.0 → 2201, `y` 0.0 → 22 |
| valentine | 40 | 78 | `valentine.vs-filia.p1.s-flatline-min.meter.l` | `active` 1 → 0, `damage` 275 → 0, `record` 11 → 13 |
| double | 8 | 69 | `double.vs-double.p1.air-grab.throw.l` | `stop` 24 → 25 |
| fukua | 32 | 35 | `fukua.vs-filia.p1.s-drillrush-m.special.l` | `damage` 500 → 300 |
| eliza | 32 | 31 | `eliza.vs-eliza.p1.j-sek-summon-h.special.l` | `life` 15138 → 15498, `y` 310.5833435058594 → 210.583344 |
| beowulf | 24 | 24 | `beowulf.vs-beowulf.p1.s-hk.close.l` | `p2_move` 463 → 21, `p2_pose` 856 → 6, `p2_record` 1 → 6 |
| robofortune | 24 | 24 | `robofortune.vs-robofortune.p1.c-hp.close.l` | `p2_move` 250 → 21, `p2_record` 1 → 6 |
| annie | 88 | 12 | `annie.vs-annie.p1.s-lk.block.l` | `p2_vx` 3.125 → -5 |
| marie | 16 | 44 | `marie.vs-filia.p1.j-lk-to-j-mk.cancel.l` | `p2_y` 289.0 → 360.5 |

## Audit checks

No changed record failed the prefix, timing, grade or retained-match checks.

The audit uses the two saved reports and their local original banks. It does not replay the host or establish equality for unobserved child states, rendering or other matchups.
