# Linked test failure repair

This resumption resolves all 19 failures from the coherent 144/163 CTest run in `build/destination-completion/build-test-foundation-team-resumed.log`. The final full build succeeded and **all 163/163 tests passed**, including online netplay.

## Shared groups

| Shared area | Original failing tests | Repair or verified expectation |
| --- | --- | --- |
| Actor clocks and ground control | `bigband-parry-contacts`, `movement-moves`, `movement-landings`, `movement-pushblock` | Synchronize slot34 with hitstop consumption; rescan commands on authored landing handback. Original impact and movement traces establish post-stop stun, wall separation, and standing pushblock offsets. |
| Team handoff and retained state | `versus-moves`, `parasoul-counter-deadline`, `blackdahlia-ammunition`, `beowulf-hype-team` | Use the reserve's authored facing for command selection. Bind reset queries after both teams initialize. Observe actual regular-tag handoff and wait for authored entry completion. Tag-in attacks can contact without spending Hype. |
| Assist startup and action | `movement-filia-assists`, `movement-assist-projectiles`, `movement-assist-attacks`, `movement-assist-strikes` | Let the original reserve startup finish before issuing commands. These share the team handoff and actor-clock foundations above. |
| Child lifetime, owner writes, and contacts | `robofortune-head-team`, `projectile-owners`, `projectile-counters`, `movement-bubble-return` | Advance combat children through authored destruction records, preserve final writes in the retained owner, and carry writes through assist exit. Follow both held-item shadow and dropped item. Measure projectile contacts separately from tag-in contacts; preserve counter-hit damage and meter checks. |
| Command and collision reference fixtures | `movement-charges`, `movement-beam-scaling`, `peacock-interceptions` | Initialize facing before the first input record; use complete original beam traces for hit totals; include all 750 original interception samples. |

## Original evidence

The supplied executable has SHA-256 `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

- `00499980` consumes actor hitstop; `00498AE0` performs immediate link rescans; `004985C0` passes the actor's stored facing to `0046DC00`.
- `0048BEC0` resolves a child's owner to the same actor across team roles. The host's temporary owner banks must preserve final writes in that retained actor.
- `0058CB3A` retires children by their destruction state. A change in owner attack state or an offscreen position does not itself destroy an authored combat child.
- `005A6A90` performs regular-tag handoff in the stage update. Saved reserve state alone is not evidence that handoff has occurred.
- Peacock child32's `WaitAndGrow` checks the owner's role and selects `EndState_NoDrop` when a held shadow is cancelled by a tag. Child33 owns the dropped item's later release of flag23; cosmetic landing frames can continue after release.
- Original `0049E470` accepts Parasoul's friendly tag-in helper contact with Umbrella's bubble. Its next child record selects move7 and clears the bubble restriction.

Reports under `build/destination-completion/`:

| Report | Scope |
| --- | --- |
| `linked-charge-original.json` | 1,944 original input-window samples; diagnoses the old fixture's initial-facing mismatch. |
| `linked-landing-actions-original.json` | 18 legal jump/action cases, including first-ground-tick normal and throw selection. |
| `linked-beam-original.json` | Six complete original beam traces, both facings and three levels. |
| `linked-impact-original.json` | Six complete original hit/recovery traces for Double, Big Band, and Umbrella. |
| `linked-interceptions-original.json` | 750 helper samples and 812 projectile pairs / 1,624 ordered checks, zero differences. |
| `linked-robo-original/` | Original head earning, tag round trip, and Ram consumption evidence. |
| `linked-team-projectiles-original.json` | Full Peacock projectile/tag observations; a separately bounded original friendly-bubble contact and next-record proof. The bubble portion is not a full timeline comparison. |
| `linked-item-tag-original.json` | Held-item shadow cancellation on the same-stage regular tag. |
| `linked-item-drop-tag-original.json` | Item emitted before tag190, item contact195, and later tag-in contact247. |

The native observation adapter initializes the executable's original helper-name hashes and allocates distinct child storage for retained actors. The bubble probe runs the original contact function and then the helper's own clock, avoiding the fighter-only reaction adapter. These observer corrections do not replace original function behavior.

## Validation and accounting

The full build succeeded and the coherent CTest run passed **163/163 tests, zero failures**, in 185.63 seconds: [full build/test log](../build/destination-completion/build-test-linked-final.log). All 19 original failures passed in this run. Final executable pin: `linked-final-build/filia-trace.exe`, SHA-256 `dfeaa9418900c577c7e8249300042f6defb1b5af618dde95623a846a024ef833`. The built and pinned trace executables have identical hashes.

- [160-case combat regression](../build/destination-completion/linked-final-regression/combat/summary.json): zero gameplay differences across nine characters. The report observes 40 distinct requested destinations; this is verification coverage, not new-implementation credit.
- [Umbrella regular tags](../build/destination-completion/linked-final-tags/umbrella/report.json) and [Marie regular tags](../build/destination-completion/linked-final-tags/marie/report.json): all eight cases match, including restored replays.
- [Validation checkpoint](../build/destination-completion/linked-final-validation.json) records the final pin and acceptance state. Temporary per-frame debugging output has been removed from the tests.

**New move destinations implemented during this resumption: 0.** These are correctness repairs and checks of existing paths, not newly written moves. The destination ledger remains **1,630/1,644 qualifying proofs: 290 historical + 106 new paths + 1,234 existing verified**. The remaining 14 have matching prepared-body diagnostics but no qualifying legal-entry proof. Passing integration tests does not change those classifications.
