# Windows gameplay and reference changes

The two reports use byte-identical input logs for all 17 fighters, covering 19,544 cases. **13,145 matches were retained, 276 were gained and 0 were lost.**

| Run | Cases | Matched | Different | Unsupported | Unreached | Errors | Checked frames | Frames in matches | Rollback differences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 19,544 | 13,145 | 2,930 | 2,978 | 491 | 0 | 2,517,792 | 1,716,342 | 0 |
| After | 19,544 | 13,421 | 2,786 | 2,834 | 503 | 0 | 2,543,178 | 1,776,878 | 0 |

## Sources

- `build/roster-extended` used Windows trace `49669b5e88c2506f047c438a1435b8bef64b7ae7ecb655287f2654bff7e55200` and comparator `bef27e9c7c4858944c4bb2c43727068479b81a81f2bd6bdf00e6f78a482ce511`.
- `build/roster-full24` used Windows trace `643de77a7434cc7a0b10fe5b7f7e2f809969811d8359403f343947974d14fc70` and comparator `bef27e9c7c4858944c4bb2c43727068479b81a81f2bd6bdf00e6f78a482ce511`.

## Where the gains came from

| Evidence for a newly matching case | Cases |
| --- | ---: |
| Host now matches an already complete original | 172 |
| Original continued past a previously matching prefix | 104 |
| Host fixed a prior difference and the original continued | 0 |
| Previously missing meter control now passes | 0 |
| Unclassified gain | 0 |

Each newly matching input appears in one row. Multiple inputs can exercise the same fix. A host change is credited only when the older report already showed a discrepancy. On previously unmeasured ticks the two reports cannot tell whether the older host would have matched.

## Original replay checks

2,528 cases changed reference banks. The audit read both cached original traces for each of those inputs. 2,528 preserved all earlier observations, covering 417,640 of 417,640 prior frames. 232 original traces continued past the old stop and added 25,386 observations.

The audit checks the recorded fields on both fighters, the original stop tick, the requested move and contact outcome, and the first reported mismatch on changed rows. It also checks the paired meter controls. Counts describe the saved comparisons. This audit runs neither the original nor the Windows host.

### Longer original traces

| Earlier stop | Before | After | Cases |
| --- | --- | --- | ---: |
| Conditional or capture descriptor | different | different | 40 |
| Conditional or capture descriptor | unsupported | different | 24 |
| Conditional or capture descriptor | unsupported | matched | 32 |
| Conditional or capture descriptor | unsupported | unsupported | 16 |
| bigband child | unsupported | matched | 8 |
| bigband post-contact child 27 in move 127 | unsupported | different | 16 |
| bigband post-contact child 29 in move 170 | unsupported | matched | 48 |
| parasoul child | unsupported | matched | 16 |
| parasoul child | unsupported | unsupported | 32 |

## Changes by fighter

| Fighter | Before matches | After matches | Host gains | Longer original | Both | Control | Lost | New within prior frames | New beyond prior stop |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parasoul | 1,062 | 1,094 | 16 | 16 | 0 | 0 | 0 | 0 | 0 |
| peacock | 860 | 1,016 | 156 | 0 | 0 | 0 | 0 | 0 | 0 |
| umbrella | 700 | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| cerebella | 984 | 984 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| msfortune | 886 | 886 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| painwheel | 780 | 780 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| valentine | 790 | 790 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| double | 768 | 768 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| squigly | 872 | 872 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bigband | 788 | 844 | 0 | 56 | 0 | 0 | 0 | 0 | 16 |
| fukua | 728 | 728 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| eliza | 712 | 712 | 0 | 0 | 0 | 0 | 0 | 0 | 16 |
| beowulf | 540 | 548 | 0 | 8 | 0 | 0 | 0 | 0 | 8 |
| robofortune | 607 | 607 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| annie | 740 | 756 | 0 | 16 | 0 | 0 | 0 | 0 | 0 |
| blackdahlia | 648 | 648 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| marie | 680 | 688 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |

## Status transitions

| Before | After | Cases |
| --- | --- | ---: |
| different | different | 2,746 |
| different | matched | 172 |
| different | unreached | 12 |
| matched | matched | 13,145 |
| unreached | unreached | 491 |
| unsupported | different | 40 |
| unsupported | matched | 104 |
| unsupported | unsupported | 2,834 |

## First differences

0 cases first diverged on previously matching frames. 40 first diverged only where the new reference could continue. The latter are newly visible problems. Earlier and later refer to cases that differed in both runs. A cleared difference can still leave an unsupported or unreached case open.

| Change to first difference | Cases |
| --- | ---: |
| Cleared | 172 |
| Cleared, still open | 12 |
| New beyond prior stop | 40 |
| Same tick, fields changed | 32 |
| Same tick, values changed | 8 |
| Unchanged | 2,706 |

## Regression and evidence checks

No lost match, earlier divergence, new mismatch on previously matching frames, rollback error or inconsistent original evidence was found.

<details>
<summary>Changed first differences by input (264)</summary>

Ticks are zero-based. Each cell lists the first tick and the differing Windows values. A dash means no frame discrepancy was recorded in that run. The final status still determines credit.

| Reproduction ID | Change | Status | Earlier host | Later host |
| --- | --- | --- | --- | --- |
| `parasoul.vs-parasoul.p1.s-phalanx.super.r` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.s-phalanx.super.l` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx.super.r` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx.super.l` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.brigade-1600.corner.r` | Cleared | different → matched | 219 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.brigade-1600.corner.l` | Cleared | different → matched | 219 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.brigade-1600.corner.r` | Cleared | different → matched | 219 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.brigade-1600.corner.l` | Cleared | different → matched | 219 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.brigade-3100.corner.r` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.brigade-3100.corner.l` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.brigade-3100.corner.r` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.brigade-3100.corner.l` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.s-phalanx-min.meter.r` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.s-phalanx-min.meter.l` | Cleared | different → matched | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx-min.meter.r` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx-min.meter.l` | Cleared | different → matched | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.s-phalanx-below.meter.r` | Cleared, still open | different → unreached | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p1.s-phalanx-below.meter.l` | Cleared, still open | different → unreached | 222 · `p2_record` -1, `p2_ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx-below.meter.r` | Cleared, still open | different → unreached | 222 · `record` -1, `ticks_left` 0 | — |
| `parasoul.vs-parasoul.p2.s-phalanx-below.meter.l` | Cleared, still open | different → unreached | 222 · `record` -1, `ticks_left` 0 | — |
| `peacock.vs-peacock.p1.j-hk.close.r` | Cleared | different → matched | 42 · `p2_move` 255 | — |
| `peacock.vs-peacock.p1.j-hk.close.l` | Cleared | different → matched | 42 · `p2_move` 255 | — |
| `peacock.vs-peacock.p2.j-hk.close.r` | Cleared | different → matched | 42 · `move` 255 | — |
| `peacock.vs-peacock.p2.j-hk.close.l` | Cleared | different → matched | 42 · `move` 255 | — |
| `peacock.vs-filia.p1.j-hk.close.r` | Cleared | different → matched | 42 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.j-hk.close.l` | Cleared | different → matched | 42 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-hk.close.r` | Cleared | different → matched | 42 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-hk.close.l` | Cleared | different → matched | 42 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-hp.whiff.r` | Cleared, still open | different → unreached | 58 · `p2_move` 20, `p2_record` 16, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.s-hp.whiff.l` | Cleared, still open | different → unreached | 58 · `p2_move` 20, `p2_record` 16, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-hp.whiff.r` | Cleared, still open | different → unreached | 58 · `move` 20, `record` 15, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-hp.whiff.l` | Cleared, still open | different → unreached | 58 · `move` 20, `record` 15, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-hp.whiff.r` | Cleared, still open | different → unreached | 61 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-hp.whiff.l` | Cleared, still open | different → unreached | 61 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-hp.whiff.r` | Cleared, still open | different → unreached | 61 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-hp.whiff.l` | Cleared, still open | different → unreached | 61 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-hp.close.r` | Cleared | different → matched | 47 · `p2_move` 237, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p1.s-hp.close.l` | Cleared | different → matched | 47 · `p2_move` 237, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-hp.close.r` | Cleared | different → matched | 47 · `move` 237, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-hp.close.l` | Cleared | different → matched | 47 · `move` 237, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-hp.close.r` | Cleared | different → matched | 47 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-hp.close.l` | Cleared | different → matched | 47 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-hp.close.r` | Cleared | different → matched | 47 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-hp.close.l` | Cleared | different → matched | 47 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-itemdrop-m-hold-185.projectile.r` | Cleared | different → matched | 204 · `p2_move` 20, `p2_record` 53 | — |
| `peacock.vs-peacock.p1.s-itemdrop-m-hold-185.projectile.l` | Cleared | different → matched | 204 · `p2_move` 20, `p2_record` 53 | — |
| `peacock.vs-peacock.p2.s-itemdrop-m-hold-185.projectile.r` | Cleared | different → matched | 204 · `move` 20, `record` 52, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-itemdrop-m-hold-185.projectile.l` | Cleared | different → matched | 204 · `move` 20, `record` 52, `ticks_left` 0 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h.special.r` | Cleared | different → matched | 42 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h.special.l` | Cleared | different → matched | 42 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h.special.r` | Cleared | different → matched | 42 · `move` 20, `record` 11, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h.special.l` | Cleared | different → matched | 42 · `move` 20, `record` 11, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-itemdrop-h.special.r` | Cleared | different → matched | 42 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-itemdrop-h.special.l` | Cleared | different → matched | 42 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h.special.r` | Cleared | different → matched | 42 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h.special.l` | Cleared | different → matched | 42 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h-hold-72.projectile.r` | Cleared | different → matched | 89 · `p2_move` 20, `p2_record` 23, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h-hold-72.projectile.l` | Cleared | different → matched | 89 · `p2_move` 20, `p2_record` 23, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h-hold-72.projectile.r` | Cleared | different → matched | 89 · `move` 20, `record` 23, `ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h-hold-72.projectile.l` | Cleared | different → matched | 89 · `move` 20, `record` 23, `ticks_left` 3 | — |
| `peacock.vs-filia.p1.s-itemdrop-h-hold-72.projectile.r` | Cleared | different → matched | 89 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-itemdrop-h-hold-72.projectile.l` | Cleared | different → matched | 89 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h-hold-72.projectile.r` | Cleared | different → matched | 89 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h-hold-72.projectile.l` | Cleared | different → matched | 89 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h-hold-185.projectile.r` | Cleared | different → matched | 201 · `p2_move` 20, `p2_record` 52, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h-hold-185.projectile.l` | Cleared | different → matched | 201 · `p2_move` 20, `p2_record` 52, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h-hold-185.projectile.r` | Cleared | different → matched | 201 · `move` 20, `record` 52, `ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h-hold-185.projectile.l` | Cleared | different → matched | 201 · `move` 20, `record` 52, `ticks_left` 3 | — |
| `peacock.vs-filia.p1.s-itemdrop-h-hold-185.projectile.r` | Cleared | different → matched | 201 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-itemdrop-h-hold-185.projectile.l` | Cleared | different → matched | 201 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h-hold-185.projectile.r` | Cleared | different → matched | 201 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h-hold-185.projectile.l` | Cleared | different → matched | 201 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h.release.r` | Cleared | different → matched | 43 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p1.s-itemdrop-h.release.l` | Cleared | different → matched | 43 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h.release.r` | Cleared | different → matched | 43 · `move` 20, `record` 12, `ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-itemdrop-h.release.l` | Cleared | different → matched | 43 · `move` 20, `record` 12, `ticks_left` 3 | — |
| `peacock.vs-filia.p1.s-itemdrop-h.release.r` | Cleared | different → matched | 46 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-itemdrop-h.release.l` | Cleared | different → matched | 46 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h.release.r` | Cleared | different → matched | 46 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-itemdrop-h.release.l` | Cleared | different → matched | 46 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-bangbullet.special.r` | Cleared | different → matched | 32 · `p2_move` 20, `p2_record` 9 | — |
| `peacock.vs-peacock.p1.s-bangbullet.special.l` | Cleared | different → matched | 32 · `p2_move` 20, `p2_record` 9 | — |
| `peacock.vs-peacock.p2.s-bangbullet.special.r` | Cleared | different → matched | 32 · `move` 20, `record` 9, `ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-bangbullet.special.l` | Cleared | different → matched | 32 · `move` 20, `record` 9, `ticks_left` 2 | — |
| `peacock.vs-filia.p1.s-bangbullet.special.r` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-bangbullet.special.l` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-bangbullet.special.r` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-bangbullet.special.l` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-bangbullet.release.r` | Cleared | different → matched | 43 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p1.s-bangbullet.release.l` | Cleared | different → matched | 43 · `p2_move` 20, `p2_record` 12, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-bangbullet.release.r` | Cleared | different → matched | 43 · `move` 20, `record` 12, `ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-bangbullet.release.l` | Cleared | different → matched | 43 · `move` 20, `record` 12, `ticks_left` 3 | — |
| `peacock.vs-filia.p1.s-bangbullet.release.r` | Cleared | different → matched | 46 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-bangbullet.release.l` | Cleared | different → matched | 46 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-bangbullet.release.r` | Cleared | different → matched | 46 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-bangbullet.release.l` | Cleared | different → matched | 46 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-l.special.r` | Cleared | different → matched | 114 · `p2_move` 20, `p2_record` 30 | — |
| `peacock.vs-peacock.p1.s-littleboy-l.special.l` | Cleared | different → matched | 114 · `p2_move` 20, `p2_record` 30 | — |
| `peacock.vs-peacock.p2.s-littleboy-l.special.r` | Cleared | different → matched | 112 · `move` 20, `record` 29 | — |
| `peacock.vs-peacock.p2.s-littleboy-l.special.l` | Cleared | different → matched | 113 · `move` 20, `record` 29, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-littleboy-l.special.r` | Cleared | different → matched | 119 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-l.special.l` | Cleared | different → matched | 118 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-l.special.r` | Cleared | different → matched | 118 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-l.special.l` | Cleared | different → matched | 119 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-l.release.r` | Cleared | different → matched | 194 · `p2_move` 20, `p2_record` 51, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.s-littleboy-l.release.l` | Cleared | different → matched | 194 · `p2_move` 20, `p2_record` 51, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-littleboy-l.release.r` | Cleared | different → matched | 195 · `move` 20, `record` 50 | — |
| `peacock.vs-peacock.p2.s-littleboy-l.release.l` | Cleared | different → matched | 196 · `move` 20, `record` 50, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-littleboy-l.release.r` | Cleared | different → matched | 209 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-l.release.l` | Cleared | different → matched | 208 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-l.release.r` | Cleared | different → matched | 208 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-l.release.l` | Cleared | different → matched | 209 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-m.special.r` | Cleared | different → matched | 69 · `p2_move` 20, `p2_record` 18, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p1.s-littleboy-m.special.l` | Cleared | different → matched | 69 · `p2_move` 20, `p2_record` 18, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-littleboy-m.special.r` | Cleared | different → matched | 69 · `move` 20, `record` 18 | — |
| `peacock.vs-peacock.p2.s-littleboy-m.special.l` | Cleared | different → matched | 69 · `move` 20, `record` 18 | — |
| `peacock.vs-filia.p1.s-littleboy-m.special.r` | Cleared | different → matched | 69 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-m.special.l` | Cleared | different → matched | 69 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-m.special.r` | Cleared | different → matched | 69 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-m.special.l` | Cleared | different → matched | 69 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-m.release.r` | Cleared | different → matched | 159 · `p2_move` 20, `p2_record` 41, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p1.s-littleboy-m.release.l` | Cleared | different → matched | 159 · `p2_move` 20, `p2_record` 41, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-littleboy-m.release.r` | Cleared | different → matched | 159 · `move` 20, `record` 40, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-littleboy-m.release.l` | Cleared | different → matched | 159 · `move` 20, `record` 40, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-littleboy-m.release.r` | Cleared | different → matched | 159 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-m.release.l` | Cleared | different → matched | 159 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-m.release.r` | Cleared | different → matched | 159 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-m.release.l` | Cleared | different → matched | 159 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-h.special.r` | Cleared | different → matched | 70 · `p2_move` 20, `p2_record` 19, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.s-littleboy-h.special.l` | Cleared | different → matched | 70 · `p2_move` 20, `p2_record` 19, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-littleboy-h.special.r` | Cleared | different → matched | 70 · `move` 20, `record` 18, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-littleboy-h.special.l` | Cleared | different → matched | 70 · `move` 20, `record` 18, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-littleboy-h.special.r` | Cleared | different → matched | 70 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-h.special.l` | Cleared | different → matched | 70 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-h.special.r` | Cleared | different → matched | 70 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-h.special.l` | Cleared | different → matched | 70 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-littleboy-h.release.r` | Cleared | different → matched | 159 · `p2_move` 20, `p2_record` 41, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p1.s-littleboy-h.release.l` | Cleared | different → matched | 159 · `p2_move` 20, `p2_record` 41, `p2_ticks_left` 2 | — |
| `peacock.vs-peacock.p2.s-littleboy-h.release.r` | Cleared | different → matched | 160 · `move` 20, `record` 41, `ticks_left` 3 | — |
| `peacock.vs-peacock.p2.s-littleboy-h.release.l` | Cleared | different → matched | 160 · `move` 20, `record` 41, `ticks_left` 3 | — |
| `peacock.vs-filia.p1.s-littleboy-h.release.r` | Cleared | different → matched | 160 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-littleboy-h.release.l` | Cleared | different → matched | 160 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-h.release.r` | Cleared | different → matched | 160 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-littleboy-h.release.l` | Cleared | different → matched | 160 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.s-mp-to-s-hp.cancel.r` | Cleared | different → matched | 71 · `p2_move` 237, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p1.s-mp-to-s-hp.cancel.l` | Cleared | different → matched | 71 · `p2_move` 237, `p2_ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-mp-to-s-hp.cancel.r` | Cleared | different → matched | 71 · `move` 237, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.s-mp-to-s-hp.cancel.l` | Cleared | different → matched | 71 · `move` 237, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.s-mp-to-s-hp.cancel.r` | Cleared | different → matched | 71 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.s-mp-to-s-hp.cancel.l` | Cleared | different → matched | 71 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-mp-to-s-hp.cancel.r` | Cleared | different → matched | 71 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.s-mp-to-s-hp.cancel.l` | Cleared | different → matched | 71 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.bang-triple.projectile.r` | Cleared | different → matched | 32 · `p2_move` 20, `p2_record` 9 | — |
| `peacock.vs-peacock.p1.bang-triple.projectile.l` | Cleared | different → matched | 32 · `p2_move` 20, `p2_record` 9 | — |
| `peacock.vs-peacock.p2.bang-triple.projectile.r` | Cleared | different → matched | 32 · `move` 20, `record` 9, `ticks_left` 2 | — |
| `peacock.vs-peacock.p2.bang-triple.projectile.l` | Cleared | different → matched | 32 · `move` 20, `record` 9, `ticks_left` 2 | — |
| `peacock.vs-filia.p1.bang-triple.projectile.r` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.bang-triple.projectile.l` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.bang-triple.projectile.r` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.bang-triple.projectile.l` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.j-mk-f-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.j-mk-f-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.j-mk-f-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.j-mk-f-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.j-mk-f-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.j-mk-f-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-f-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-f-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.j-mk-n-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.j-mk-n-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.j-mk-n-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.j-mk-n-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.j-mk-n-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.j-mk-n-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-n-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-n-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-peacock.p1.j-mk-b-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p1.j-mk-b-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` 20, `p2_record` 10, `p2_ticks_left` 3 | — |
| `peacock.vs-peacock.p2.j-mk-b-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-peacock.p2.j-mk-b-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` 20, `record` 9, `ticks_left` 0 | — |
| `peacock.vs-filia.p1.j-mk-b-descent-hit.contact.r` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p1.j-mk-b-descent-hit.contact.l` | Cleared | different → matched | 34 · `p2_move` -1, `p2_record` -1, `p2_ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-b-descent-hit.contact.r` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `peacock.vs-filia.p2.j-mk-b-descent-hit.contact.l` | Cleared | different → matched | 34 · `move` -1, `record` -1, `ticks_left` -1 | — |
| `msfortune.vs-msfortune.p1.s-headbowlorrecall.special.r` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` 15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-msfortune.p1.s-headbowlorrecall.special.l` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` -15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-msfortune.p2.s-headbowlorrecall.special.r` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` -15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-msfortune.p2.s-headbowlorrecall.special.l` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` 15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` 15 |
| `msfortune.vs-filia.p1.s-headbowlorrecall.special.r` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` 15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` 15 |
| `msfortune.vs-filia.p1.s-headbowlorrecall.special.l` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` -15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` -15 |
| `msfortune.vs-filia.p2.s-headbowlorrecall.special.r` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` -15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-filia.p2.s-headbowlorrecall.special.l` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` 15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` 15 |
| `msfortune.vs-msfortune.p1.s-headbowlorrecall.release.r` | Same tick, fields changed | different → different | 143 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` 15 | 143 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-msfortune.p1.s-headbowlorrecall.release.l` | Same tick, fields changed | different → different | 143 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` -15 | 143 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-msfortune.p2.s-headbowlorrecall.release.r` | Same tick, fields changed | different → different | 143 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` -15 | 143 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `ticks_left` 1, `vx` -15 |
| `msfortune.vs-msfortune.p2.s-headbowlorrecall.release.l` | Same tick, fields changed | different → different | 143 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` 15 | 143 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `ticks_left` 1, `vx` 15 |
| `msfortune.vs-filia.p1.s-headbowlorrecall.release.r` | Same tick, values changed | different → different | 144 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` 15 | 144 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-filia.p1.s-headbowlorrecall.release.l` | Same tick, values changed | different → different | 144 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` -15 | 144 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-filia.p2.s-headbowlorrecall.release.r` | Same tick, values changed | different → different | 144 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` -15 | 144 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `ticks_left` 1, `vx` -15 |
| `msfortune.vs-filia.p2.s-headbowlorrecall.release.l` | Same tick, values changed | different → different | 144 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` 15 | 144 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `ticks_left` 1, `vx` 15 |
| `msfortune.vs-msfortune.p1.s-headrecall-betweendowns.special.r` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` 15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-msfortune.p1.s-headrecall-betweendowns.special.l` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` -15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-msfortune.p2.s-headrecall-betweendowns.special.r` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` -15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-msfortune.p2.s-headrecall-betweendowns.special.l` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` 15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` 15 |
| `msfortune.vs-filia.p1.s-headrecall-betweendowns.special.r` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` 15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` 15 |
| `msfortune.vs-filia.p1.s-headrecall-betweendowns.special.l` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` -15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` -15 |
| `msfortune.vs-filia.p2.s-headrecall-betweendowns.special.r` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` -15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-filia.p2.s-headrecall-betweendowns.special.l` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` 15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` 15 |
| `msfortune.vs-msfortune.p1.s-headrecall-betweendowns.release.r` | Same tick, fields changed | different → different | 143 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` 15 | 143 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-msfortune.p1.s-headrecall-betweendowns.release.l` | Same tick, fields changed | different → different | 143 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` -15 | 143 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-msfortune.p2.s-headrecall-betweendowns.release.r` | Same tick, fields changed | different → different | 143 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` -15 | 143 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `ticks_left` 1, `vx` -15 |
| `msfortune.vs-msfortune.p2.s-headrecall-betweendowns.release.l` | Same tick, fields changed | different → different | 143 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` 15 | 143 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `ticks_left` 1, `vx` 15 |
| `msfortune.vs-filia.p1.s-headrecall-betweendowns.release.r` | Same tick, values changed | different → different | 144 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` 15 | 144 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-filia.p1.s-headrecall-betweendowns.release.l` | Same tick, values changed | different → different | 144 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` -15 | 144 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-filia.p2.s-headrecall-betweendowns.release.r` | Same tick, values changed | different → different | 144 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` -15 | 144 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `ticks_left` 1, `vx` -15 |
| `msfortune.vs-filia.p2.s-headrecall-betweendowns.release.l` | Same tick, values changed | different → different | 144 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` 15 | 144 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `ticks_left` 1, `vx` 15 |
| `msfortune.vs-msfortune.p1.headsplosion-below.meter.r` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` 15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` 15 |
| `msfortune.vs-msfortune.p1.headsplosion-below.meter.l` | Same tick, fields changed | different → different | 53 · `hits` 1, `p2_life` 14750, `p2_pose` 668, `p2_stop` 9, `p2_vx` -15 | 53 · `hits` 1, `p2_life` 14750, `p2_move` 235, `p2_pose` 668, `p2_record` 1, `p2_stop` 9, `p2_ticks_left` 1, `p2_vx` -15 |
| `msfortune.vs-msfortune.p2.headsplosion-below.meter.r` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` -15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-msfortune.p2.headsplosion-below.meter.l` | Same tick, fields changed | different → different | 53 · `life` 14750, `p2_hits` 1, `pose` 668, `stop` 9, `vx` 15 | 53 · `life` 14750, `move` 235, `p2_hits` 1, `pose` 668, `record` 1, `stop` 9, `vx` 15 |
| `msfortune.vs-filia.p1.headsplosion-below.meter.r` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` 15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` 15 |
| `msfortune.vs-filia.p1.headsplosion-below.meter.l` | Same tick, fields changed | different → different | 54 · `hits` 1, `p2_life` 14750, `p2_move` -1, `p2_pose` 702, `p2_record` -1, `p2_stop` 9, `p2_ticks_left` -1, `p2_vx` -15 | 54 · `hits` 1, `p2_life` 14750, `p2_move` 213, `p2_pose` 702, `p2_record` 1, `p2_stop` 9, `p2_vx` -15 |
| `msfortune.vs-filia.p2.headsplosion-below.meter.r` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` -15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` -15 |
| `msfortune.vs-filia.p2.headsplosion-below.meter.l` | Same tick, fields changed | different → different | 54 · `life` 14750, `move` -1, `p2_hits` 1, `pose` 702, `record` -1, `stop` 9, `ticks_left` -1, `vx` 15 | 54 · `life` 14750, `move` 213, `p2_hits` 1, `pose` 702, `record` 1, `stop` 9, `vx` 15 |
| `bigband.vs-bigband.p1.c-hp.close.r` | New beyond prior stop | unsupported → different | — | 24 · `p2_y` 40 |
| `bigband.vs-bigband.p1.c-hp.close.l` | New beyond prior stop | unsupported → different | — | 24 · `p2_y` 40 |
| `bigband.vs-bigband.p2.c-hp.close.r` | New beyond prior stop | unsupported → different | — | 24 · `y` 40 |
| `bigband.vs-bigband.p2.c-hp.close.l` | New beyond prior stop | unsupported → different | — | 24 · `y` 40 |
| `bigband.vs-filia.p1.c-hp.close.r` | New beyond prior stop | unsupported → different | — | 24 · `p2_y` 40 |
| `bigband.vs-filia.p1.c-hp.close.l` | New beyond prior stop | unsupported → different | — | 24 · `p2_y` 40 |
| `bigband.vs-filia.p2.c-hp.close.r` | New beyond prior stop | unsupported → different | — | 24 · `y` 40 |
| `bigband.vs-filia.p2.c-hp.close.l` | New beyond prior stop | unsupported → different | — | 24 · `y` 40 |
| `bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.r` | New beyond prior stop | unsupported → different | — | 46 · `p2_y` 40 |
| `bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.l` | New beyond prior stop | unsupported → different | — | 46 · `p2_y` 40 |
| `bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.r` | New beyond prior stop | unsupported → different | — | 46 · `y` 40 |
| `bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.l` | New beyond prior stop | unsupported → different | — | 46 · `y` 40 |
| `bigband.vs-filia.p1.c-mp-to-c-hp.cancel.r` | New beyond prior stop | unsupported → different | — | 46 · `p2_y` 40 |
| `bigband.vs-filia.p1.c-mp-to-c-hp.cancel.l` | New beyond prior stop | unsupported → different | — | 46 · `p2_y` 40 |
| `bigband.vs-filia.p2.c-mp-to-c-hp.cancel.r` | New beyond prior stop | unsupported → different | — | 46 · `y` 40 |
| `bigband.vs-filia.p2.c-mp-to-c-hp.cancel.l` | New beyond prior stop | unsupported → different | — | 46 · `y` 40 |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza.super.r` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza.super.l` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza.super.r` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza.super.l` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza.super.r` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza.super.l` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza.super.r` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza.super.l` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza-min.meter.r` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-eliza.p1.s-sekhsuper-from-eliza-min.meter.l` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza-min.meter.r` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-eliza.p2.s-sekhsuper-from-eliza-min.meter.l` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza-min.meter.r` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-filia.p1.s-sekhsuper-from-eliza-min.meter.l` | New beyond prior stop | unsupported → different | — | 94 · `y` 0 |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza-min.meter.r` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `eliza.vs-filia.p2.s-sekhsuper-from-eliza-min.meter.l` | New beyond prior stop | unsupported → different | — | 94 · `p2_y` 0 |
| `beowulf.vs-beowulf.p1.s-heavenlybuster.super.r` | New beyond prior stop | unsupported → different | — | 97 · `p2_move` 21, `p2_pose` 9, `p2_record` 10 |
| `beowulf.vs-beowulf.p1.s-heavenlybuster.super.l` | New beyond prior stop | unsupported → different | — | 97 · `p2_move` 21, `p2_pose` 9, `p2_record` 10 |
| `beowulf.vs-beowulf.p2.s-heavenlybuster.super.r` | New beyond prior stop | unsupported → different | — | 97 · `move` 21, `pose` 9, `record` 10, `ticks_left` 4 |
| `beowulf.vs-beowulf.p2.s-heavenlybuster.super.l` | New beyond prior stop | unsupported → different | — | 97 · `move` 21, `pose` 9, `record` 10, `ticks_left` 4 |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-min.meter.r` | New beyond prior stop | unsupported → different | — | 97 · `p2_move` 21, `p2_pose` 9, `p2_record` 10 |
| `beowulf.vs-beowulf.p1.s-heavenlybuster-min.meter.l` | New beyond prior stop | unsupported → different | — | 97 · `p2_move` 21, `p2_pose` 9, `p2_record` 10 |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-min.meter.r` | New beyond prior stop | unsupported → different | — | 97 · `move` 21, `pose` 9, `record` 10, `ticks_left` 4 |
| `beowulf.vs-beowulf.p2.s-heavenlybuster-min.meter.l` | New beyond prior stop | unsupported → different | — | 97 · `move` 21, `pose` 9, `record` 10, `ticks_left` 4 |

</details>
