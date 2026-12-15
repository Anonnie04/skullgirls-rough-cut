# Original reference extensions

Compared `build/roster-full24` and `build/roster-spawns` on Windows trace `643de77a7434cc7a0b10fe5b7f7e2f809969811d8359403f343947974d14fc70`. The input logs are byte-identical for all 17 fighters.

**1,444 additional matches and 0 lost matches.** Of the prior matches, 13,421 stayed matched. Longer original traces exposed 1,020 new differences at or beyond the prior stop. Those cases remain open.

| Run | Cases | Matched | Different | Unsupported | Unreached | Errors | Checked frames | Frames in matches | Rollback differences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 19,544 | 13,421 | 2,786 | 2,834 | 503 | 0 | 2,543,178 | 1,776,878 | 0 |
| After | 19,544 | 14,865 | 3,806 | 266 | 607 | 0 | 3,047,496 | 2,083,996 | 0 |

## Original observations

2,896 result records changed, including 2,872 with new reference keys. For every changed record the audit decompresses both original traces and compares every previously measured field on both players. It checks zero-based tick order, stop boundaries, the requested move and contact outcome, and the first reported difference against the recorded original.

2,896 changed records preserved their entire original prefix (175,702 earlier frames). 2,872 reached later ticks. The net change was +504,318 checked frames. 2,896 changed records have complete original timelines. A complete timeline can still miss its intended action or differ from the Windows trace.

## Status changes

| Before | After | Cases |
| --- | --- | ---: |
| different | different | 2,786 |
| matched | matched | 13,421 |
| unreached | unreached | 503 |
| unsupported | different | 1,020 |
| unsupported | matched | 1,444 |
| unsupported | unreached | 104 |
| unsupported | unsupported | 266 |

## Changed records by earlier stop

The last five columns give the new grades. A reference that stops again stays incomplete. A disagreement in an observed prefix still counts as a difference.

| Earlier stop | Changed | Added frames | Matched | Different | Unsupported | Unreached | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meter control | 24 | 0 | 24 | 0 | 0 | 0 | 0 |
| annie child | 232 | 47,248 | 40 | 192 | 0 | 0 | 0 |
| annie post-contact child 35 in move 207 | 16 | 1,950 | 0 | 16 | 0 | 0 | 0 |
| beowulf child | 144 | 16,392 | 112 | 32 | 0 | 0 | 0 |
| bigband child | 16 | 3,744 | 0 | 16 | 0 | 0 | 0 |
| blackdahlia child | 456 | 81,312 | 162 | 238 | 0 | 56 | 0 |
| cerebella child | 24 | 5,040 | 0 | 24 | 0 | 0 | 0 |
| double child | 168 | 28,584 | 138 | 22 | 0 | 8 | 0 |
| eliza child | 120 | 20,712 | 64 | 32 | 8 | 16 | 0 |
| fukua child | 240 | 50,744 | 104 | 128 | 8 | 0 | 0 |
| live tear contact requires child 66 | 88 | 6,488 | 80 | 8 | 0 | 0 | 0 |
| marie child | 360 | 65,336 | 192 | 168 | 0 | 0 | 0 |
| msfortune child | 16 | 4,160 | 0 | 16 | 0 | 0 | 0 |
| nested item child 39 | 8 | 1,752 | 0 | 8 | 0 | 0 | 0 |
| painwheel child | 64 | 9,424 | 48 | 16 | 0 | 0 | 0 |
| parasoul child | 64 | 13,776 | 16 | 48 | 0 | 0 | 0 |
| peacock child | 112 | 21,848 | 72 | 32 | 0 | 8 | 0 |
| robofortune child | 224 | 31,168 | 112 | 104 | 0 | 8 | 0 |
| squigly child | 120 | 26,512 | 64 | 56 | 0 | 0 | 0 |
| squigly post-contact child 89 in move 125 | 8 | 648 | 8 | 0 | 0 | 0 | 0 |
| squigly post-contact child 89 in move 132 | 24 | 2,928 | 16 | 8 | 0 | 0 | 0 |
| umbrella child | 192 | 34,768 | 48 | 136 | 0 | 8 | 0 |
| valentine child | 176 | 29,784 | 144 | 32 | 0 | 0 | 0 |

## By fighter

| Fighter | Changed records | Before matches | After matches | Lost matches | Added frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| parasoul | 152 | 1,094 | 1,190 | 0 | 20,264 |
| peacock | 120 | 1,016 | 1,088 | 0 | 23,600 |
| umbrella | 192 | 700 | 748 | 0 | 34,768 |
| cerebella | 24 | 984 | 984 | 0 | 5,040 |
| msfortune | 16 | 886 | 886 | 0 | 4,160 |
| painwheel | 64 | 780 | 828 | 0 | 9,424 |
| valentine | 176 | 790 | 934 | 0 | 29,784 |
| double | 176 | 768 | 914 | 0 | 28,584 |
| squigly | 152 | 872 | 960 | 0 | 30,088 |
| bigband | 16 | 844 | 844 | 0 | 3,744 |
| fukua | 240 | 728 | 832 | 0 | 50,744 |
| eliza | 120 | 712 | 776 | 0 | 20,712 |
| beowulf | 144 | 548 | 660 | 0 | 16,392 |
| robofortune | 232 | 607 | 727 | 0 | 31,168 |
| annie | 256 | 756 | 804 | 0 | 49,198 |
| blackdahlia | 456 | 648 | 810 | 0 | 81,312 |
| marie | 360 | 688 | 880 | 0 | 65,336 |

## Newly observed differences

Each example is the earliest new difference for that fighter. Values run from original to host.

| Fighter | Cases | Tick | Reproduction ID | Example fields |
| --- | ---: | ---: | --- | --- |
| parasoul | 56 | 62 | `parasoul.vs-parasoul.p1.s-crimsonhunting-min.meter.l` | `hits` 1 → 0, `p2_life` 15380 → 15500, `p2_move` 262 → 20 |
| peacock | 32 | 96 | `peacock.vs-filia.p1.goodfellas.super.l` | `hits` 1 → 2, `p2_life` 15375 → 15200 |
| umbrella | 96 | 72 | `umbrella.vs-filia.p1.air-grab.throw.l` | `p2_stop` 3 → 2 |
| cerebella | 16 | 177 | `cerebella.vs-cerebella.p2.s-girlsbestfriend-min.meter.l` | `life` 12700 → 15500, `move` 326 → 20, `p2_hits` 1 → 0 |
| msfortune | 16 | 100 | `msfortune.vs-filia.p1.headsplosion-min.meter.l` | `move` 211 → 212, `ticks_left` 76 → 19 |
| painwheel | 16 | 146 | `painwheel.vs-filia.p1.s-hatredinstall-min.meter.l` | `p2_stop` 1 → 0 |
| valentine | 16 | 78 | `valentine.vs-filia.p1.s-dioscalpels-min.meter.l` | `hits` 1 → 0, `p2_life` 15050 → 15500, `p2_move` 229 → 20 |
| double | 22 | 39 | `double.vs-double.p1.j-hk.close.l` | `hits` 1 → 2, `p2_life` 14600 → 14150, `p2_move` 271 → 268 |
| squigly | 40 | 41 | `squigly.vs-filia.p1.whipstance-m.special.l` | `p2_move` 20 → -1, `p2_record` 12 → -1, `p2_ticks_left` 2 → -1 |
| bigband | 16 | 90 | `bigband.vs-bigband.p1.s-jazzcombo-min.meter.l` | `p2_vx` 7.800000190734863 → -5.19999981 |
| fukua | 72 | 43 | `fukua.vs-filia.p1.s-shadowclone-l.special.l` | `hits` 1 → 0, `p2_life` 14900 → 15500, `p2_move` 272 → 20 |
| eliza | 32 | 22 | `eliza.vs-eliza.p1.s-blooddp-h.special.l` | `hits` 0 → 1, `p2_life` 15500 → 14750, `p2_move` 21 → 351 |
| beowulf | 32 | 29 | `beowulf.vs-beowulf.p1.j-d-hk.block.l` | `p2_move` 516 → 518, `p2_pose` 924 → 925, `p2_ticks_left` 1 → 2 |
| robofortune | 72 | 24 | `robofortune.vs-filia.p1.s-laser-l.special.l` | `hits` 0 → 1, `p2_life` 15500 → 14850, `p2_move` 20 → 217 |
| annie | 184 | 42 | `annie.vs-annie.p1.s-northknuckle-h.special.l` | `p2_y` 0.0 → 120 |
| blackdahlia | 182 | 21 | `blackdahlia.vs-blackdahlia.p1.c-hp.block.l` | `blocked` 0 → 1, `p2_move` 414 → 431, `p2_pose` 1791 → 1861 |
| marie | 120 | 6 | `marie.vs-filia.p1.s-supergrab-below.meter.l` | `move` 192 → 178, `pose` 515 → 460 |

## Audit checks

No changed record failed the prefix, timing, grade or retained-match checks.

The audit uses the two saved reports and their local original banks. It does not replay the host or establish equality for unobserved child states, rendering or other matchups.
