# First differences and missing coverage

Windows trace SHA-256 `643de77a7434cc7a0b10fe5b7f7e2f809969811d8359403f343947974d14fc70`. The [roster ledger](../CHARACTER_PARITY.md) records acceptance status.

The comparison checked 3,047,496 frames. 2,083,996 belong to the 14,865 matching streams out of 19,544. 3,806 differed, 266 were unsupported, 607 missed their intended outcome and 0 had execution errors. The rollback replay differed in 0 streams.

Each section lists up to three groups of differences and one example for each other open status. Differences are grouped by action, opponent, tick and changed fields across both slots and facings. The displayed values come from the named case. Repeated symptoms can have different causes. An unsupported reason can span several actions. The full queue in `build/roster-issues.json` preserves every ID.

To replay one example, substitute its character and ID in the command below. The input log uses zero-based ticks. An at-threshold control is included automatically when the case specifies one.

```powershell
$id = 'parasoul.vs-filia.p1.j-b-wk-descent-hit.contact.r'
$name = $id.Split('.')[0]
$cases = Join-Path 'build/roster-spawns' "$name/inputs.jsonl"
python -B scripts/compare-roster.py --fast --build 'build/roster-w24' --cases $cases --filter ('^' + [regex]::Escape($id) + '$') --out build/roster-focus
```

## parasoul

1,190/1,360 matched. 100 differed, 0 had errors, 16 were unsupported and 54 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `parasoul.vs-filia.p1.j-b-wk-descent-hit.contact.r` | Tick 39, `p2_vx` 10.0 → -10, `p2_facing` 0 → 1 |
| different | 4 | `parasoul.vs-filia.p1.j-d-mk-descent-block.contact.r` | Tick 41, `stop` 10 → 0 |
| different | 4 | `parasoul.vs-filia.p1.j-d-mk-descent-hit.contact.r` | Tick 30, `stop` 10 → 0 |
| unsupported | 16 | `parasoul.vs-parasoul.p1.s-silentscope-below.meter.r` | missing successful at-threshold control |
| unreached | 20 | `parasoul.vs-parasoul.p1.j-b-wk.close.r` | expected an unblocked hit after move entry |

## peacock

1,088/1,224 matched. 78 differed, 0 had errors, 0 were unsupported and 58 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `peacock.vs-filia.p1.back-grab.throw.r` | Tick 105, `p2_stop` 9 → 8 |
| different | 4 | `peacock.vs-filia.p1.forward-grab.throw.r` | Tick 105, `p2_stop` 9 → 8 |
| different | 4 | `peacock.vs-filia.p1.goodfellas.super.r` | Tick 96, `p2_life` 15375 → 15200, `hits` 1 → 2 |
| unreached | 32 | `peacock.vs-peacock.p1.j-mk-f.close.r` | expected an unblocked hit after move entry |

## umbrella

748/1,144 matched. 362 differed, 0 had errors, 10 were unsupported and 24 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `umbrella.vs-filia.p1.air-grab.throw.r` | Tick 72, `p2_stop` 3 → 2 |
| different | 4 | `umbrella.vs-filia.p1.b-mp.close.r` | Tick 55, `move` 129 → 130, `record` 2 → -1 |
| different | 4 | `umbrella.vs-filia.p1.back-grab.throw.r` | Tick 43, `x` 1479.0 → 1480.66663, `p2_x` 1559.5 → 1561.16663 |
| unsupported | 6 | `umbrella.vs-filia.p1.s-hk.close.r` | tick 36, capture in s.HK_Loop |
| unreached | 8 | `umbrella.vs-umbrella.p1.bubble-jump.special.r` | did not enter 60 |

## cerebella

984/1,144 matched. 96 differed, 0 had errors, 24 were unsupported and 40 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `cerebella.vs-cerebella.p1.j-d-mp-ready-block.contact.r` | Tick 42, `eligible` 0 → 1 |
| different | 4 | `cerebella.vs-cerebella.p1.j-d-mp-ready-hit.contact.r` | Tick 42, `eligible` 0 → 1 |
| different | 4 | `cerebella.vs-cerebella.p1.j-d-mp.block.r` | Tick 42, `eligible` 0 → 1 |
| unsupported | 8 | `cerebella.vs-cerebella.p1.s-cerecopter.release.r` | tick 141, character callback in s.Cerecopter |
| unreached | 24 | `cerebella.vs-cerebella.p1.c-mk-to-c-hk.cancel.r` | expected an unblocked hit after move entry |

## msfortune

886/1,056 matched. 138 differed, 0 had errors, 0 were unsupported and 32 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `msfortune.vs-filia.p1.headsplosion-below.meter.r` | Tick 54, `p2_move` 20 → 213, `p2_pose` 15 → 702 |
| different | 4 | `msfortune.vs-filia.p1.headsplosion-min.meter.r` | Tick 100, `move` 211 → 212, `ticks_left` 76 → 19 |
| different | 4 | `msfortune.vs-filia.p1.headsplosion.super.r` | Tick 100, `move` 211 → 212, `ticks_left` 76 → 19 |
| unreached | 16 | `msfortune.vs-msfortune.p1.s-rekkaslide-standalone-hct.special.r` | did not enter 194 |

## painwheel

828/1,080 matched. 212 differed, 0 had errors, 16 were unsupported and 24 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `painwheel.vs-filia.p1.air-grab.throw.r` | Tick 49, `p2_y` 218.0 → 248 |
| different | 4 | `painwheel.vs-filia.p1.back-grab-reverse.contact.r` | Tick 59, `p2_stop` 9 → 8 |
| different | 4 | `painwheel.vs-filia.p1.back-grab.throw.r` | Tick 59, `p2_stop` 9 → 8 |
| unsupported | 16 | `painwheel.vs-painwheel.p1.s-hsf-below.meter.r` | missing successful at-threshold control |
| unreached | 16 | `painwheel.vs-painwheel.p1.s-hsf.super.r` | did not enter 233 |

## valentine

934/1,168 matched. 192 differed, 0 had errors, 16 were unsupported and 26 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `valentine.vs-filia.p1.air-grab.throw.r` | Tick 78, `p2_stop` 8 → 0 |
| different | 4 | `valentine.vs-filia.p1.c-hp.block.r` | Tick 71, `p2_move` 362 → 363, `p2_pose` 869 → 871 |
| different | 4 | `valentine.vs-filia.p1.c-mp.block.r` | Tick 56, `p2_move` 362 → 363, `p2_pose` 869 → 871 |
| unsupported | 16 | `valentine.vs-valentine.p1.s-operation.super.r` | tick 60, capture in Operation_GrabAttempt |
| unreached | 10 | `valentine.vs-valentine.p1.j-lk.block.r` | expected a block after move entry |

## double

914/1,080 matched. 146 differed, 0 had errors, 0 were unsupported and 20 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `double.vs-double.p1.air-grab.throw.r` | Tick 69, `stop` 24 → 25 |
| different | 4 | `double.vs-double.p1.j-hk.close.r` | Tick 39, `p2_move` 271 → 268, `p2_pose` 719 → 718 |
| different | 4 | `double.vs-double.p1.j-mk-to-j-hk.cancel.r` | Tick 53, `p2_stop` 3 → 5, `p2_life` 14300 → 13850 |
| unreached | 8 | `double.vs-double.p1.s-monster-below.meter.r` | accepted below the meter threshold |

## squigly

960/1,184 matched. 184 differed, 0 had errors, 16 were unsupported and 24 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `squigly.vs-filia.p1.back-grab.throw.r` | Tick 54, `p2_stop` 0 → 12 |
| different | 4 | `squigly.vs-filia.p1.c-hp.block.r` | Tick 94, `p2_move` 29 → 360, `p2_pose` 71 → 862 |
| different | 4 | `squigly.vs-filia.p1.dragonstance-dp-h.release.r` | Tick 129, `move` 243 → 242, `pose` 606 → 604 |
| unsupported | 16 | `squigly.vs-squigly.p1.s-flameball-below.meter.r` | missing successful at-threshold control |
| unreached | 8 | `squigly.vs-squigly.p1.dragonstance-quickcancel-lv2.special.r` | did not enter 220 |

## bigband

844/1,072 matched. 208 differed, 0 had errors, 16 were unsupported and 4 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `bigband.vs-bigband.p1.air-grab.throw.r` | Tick 34, `y` 307.5237731933594 → 299 |
| different | 4 | `bigband.vs-bigband.p1.back-grab.throw.r` | Tick 121, `p2_move` 259 → 258, `p2_pose` 632 → 631 |
| different | 4 | `bigband.vs-bigband.p1.c-hp.close.r` | Tick 24, `p2_y` 0.0 → 40 |
| unsupported | 16 | `bigband.vs-bigband.p1.s-jazzcombo-below.meter.r` | missing successful at-threshold control |
| unreached | 4 | `bigband.vs-bigband.p1.crouch-turn.movement.r` | did not enter 26 |

## fukua

832/1,136 matched. 288 differed, 0 had errors, 16 were unsupported and 0 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `fukua.vs-filia.p1.c-hk.block.r` | Tick 15, `x` 1488.0 → 1487.5, `vx` 0.5 → 0 |
| different | 4 | `fukua.vs-filia.p1.c-hk.whiff.r` | Tick 15, `x` 1204.0 → 1202.5, `vx` 0.5 → 0 |
| different | 4 | `fukua.vs-filia.p1.j-fireball-h.special.r` | Tick 14, `y` 178.5 → 186.75, `vy` 7.5 → 15.75 |
| unsupported | 16 | `fukua.vs-fukua.p1.s-twiceshy-below.meter.r` | missing successful at-threshold control |

## eliza

776/1,112 matched. 216 differed, 0 had errors, 88 were unsupported and 32 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `eliza.vs-eliza.p1.back-grab-full.contact.r` | Tick 181, `p2_stop` 0 → 10 |
| different | 4 | `eliza.vs-eliza.p1.c-hk.block.r` | Tick 23, `x` 1505.0 → 1503, `p2_x` 1600.0 → 1598 |
| different | 4 | `eliza.vs-eliza.p1.c-hk.close.r` | Tick 23, `x` 1505.0 → 1503, `p2_x` 1600.0 → 1598 |
| unsupported | 32 | `eliza.vs-eliza.p1.s-sek-summon-l.special.r` | tick 17, character callback in s.Sek_Summon |
| unreached | 16 | `eliza.vs-eliza.p1.s-sekhvampiresuper-from-eliza.super.r` | did not enter 203 |

## beowulf

660/1,040 matched. 332 differed, 0 had errors, 16 were unsupported and 32 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `beowulf.vs-beowulf.p1.air-grab.throw.r` | Tick 19, `p2_move` 482 → 73, `p2_pose` 880 → 87 |
| different | 4 | `beowulf.vs-beowulf.p1.air-tech.throw.r` | Tick 19, `p2_move` 482 → 73, `p2_pose` 880 → 87 |
| different | 4 | `beowulf.vs-beowulf.p1.back-grab.throw.r` | Tick 11, `p2_move` 482 → 21, `p2_pose` 750 → 3 |
| unsupported | 16 | `beowulf.vs-beowulf.p1.s-threewolfmoonsault-below.meter.r` | missing successful at-threshold control |
| unreached | 16 | `beowulf.vs-beowulf.p1.s-lv3-grab.super.r` | did not enter 254 |

## robofortune

727/1,096 matched. 288 differed, 0 had errors, 0 were unsupported and 81 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `robofortune.vs-filia.p1.c-hk.block.r` | Tick 5, `p2_move` 360 → 29, `p2_pose` 862 → 71 |
| different | 4 | `robofortune.vs-filia.p1.j-hk.block.r` | Tick 12, `active` 1 → 0, `damage` 100 → 0 |
| different | 4 | `robofortune.vs-filia.p1.j-hk.close.r` | Tick 12, `active` 1 → 0, `damage` 100 → 0 |
| unreached | 40 | `robofortune.vs-robofortune.p1.s-detmode-recharge-l.special.r` | did not enter 209 |

## annie

804/1,312 matched. 428 differed, 0 had errors, 24 were unsupported and 56 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `annie.vs-annie.p1.c-hk.block.r` | Tick 24, `stop` 0 → 7, `p2_stop` 0 → 7 |
| different | 4 | `annie.vs-annie.p1.c-hk.close.r` | Tick 24, `stop` 0 → 7, `p2_stop` 0 → 7 |
| different | 4 | `annie.vs-annie.p1.c-hp.block.r` | Tick 16, `p2_vx` -0.0 → 6, `p2_vy` 0.0 → -30 |
| unsupported | 24 | `annie.vs-annie.p1.j-saganbeam-below.meter.r` | missing successful at-threshold control |
| unreached | 24 | `annie.vs-annie.p1.j-destructionpillar-h.special.r` | did not enter 191 |

## blackdahlia

810/1,216 matched. 306 differed, 0 had errors, 0 were unsupported and 100 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `blackdahlia.vs-blackdahlia.p1.air-grab.throw.r` | Tick 32, `y` 250.80001831054688 → 250.800049, `p2_y` 218.80001831054688 → 218.800049 |
| different | 4 | `blackdahlia.vs-blackdahlia.p1.c-hp.block.r` | Tick 21, `p2_move` 414 → 431, `p2_pose` 1791 → 1861 |
| different | 4 | `blackdahlia.vs-blackdahlia.p1.c-hp.close.r` | Tick 21, `p2_move` 21 → 267, `p2_pose` 4 → 1483 |
| unreached | 16 | `blackdahlia.vs-blackdahlia.p1.j-hk.close.r` | expected an unblocked hit after move entry |

## marie

880/1,120 matched. 232 differed, 0 had errors, 8 were unsupported and 0 missed their requested outcome.

| Status | Cases in group | Reproduction ID | Original → build or reason |
| --- | ---: | --- | --- |
| different | 4 | `marie.vs-filia.p1.air-grab.throw.r` | Tick 156, `p2_move` 293 → 272, `p2_pose` 770 → 757 |
| different | 4 | `marie.vs-filia.p1.back-grab.throw.r` | Tick 28, `x` 1516.0 → 1459, `p2_x` 1417.0 → 1360 |
| different | 4 | `marie.vs-filia.p1.j-giganlaser-h.special.r` | Tick 115, `p2_move` 229 → 20, `p2_pose` 729 → 10 |
| unsupported | 8 | `marie.vs-marie.p1.j-skeletonorb-below.meter.r` | missing successful at-threshold control |
