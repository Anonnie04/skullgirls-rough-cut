# Eliza Sekhmet return and regular tags

The private C60 candidate fixes an early anchor-return transition and passes a 24-case resource roundtrip. All three legal grounded summons are checked in both player slots and facings, against Eliza and Filia. Each starts with declared health 15,500, meter 500, floor 64 and a gap of 1,300. Inputs summon Sekhmet, request the manual anchor return, tag to Filia, tag back, submit a fresh light punch and recover to Eliza's Stand. No successful destination, health cost, anchor or tag state is supplied to either execution.

The original actor and child engines confirm 24 outcomes across 21,408 owner ticks and 48 stage handoffs. The original stage consumes each real outgoing request at ticks 190 and 440. The same Eliza actor survives both handoffs. Her anchor is created, follows its authored return logic and disappears; the incoming Horace helper also runs to expiry. The owner ends with 15,095, 15,045 or 14,795 health for the three input strengths. These balances are retained offscreen and on return. All cases accept the post-return light punch and recover.

The standalone host observer executes the full match tick, including incoming travel, departure, cooldown and effect updates. It saves before the first tag and repeats the complete subsequent timeline after restoration. All 24 ordinary/restored host roundtrips agree, and their earned and final owner health match the native outcomes. The host's 702 post-save observations per case remain in its log. This establishes the selected resource and lifecycle milestones; the native fixture advances three actor clocks and the real stage handoff prefix, rather than the complete collision-stage controller. It supplies no full-stage contact, rendered-pixel, audio or general interruption credit.

## Anchor correction

C60 exits `Sekh_ReturnToAnchor_Loop` 296 one tick early. In the independent heavy-summon point control, tick 108 should still display return record 4 at X 1,215 and horizontal speed −20.5. C60 has already entered transform 214 at X 1,222 with speed zero. The skipped return update also skips its authored three-health cost: C60 ends at 14,798 rather than 14,795.

`Anchor_Loop` reads owner slot `9:A0` before the point's movement is committed. The existing reserve-owner path already binds this stored script position. The candidate applies that same binding to the active point. The original proximity flag then reaches the return selector on the correct update. It changes neither the health expression nor the move's authored duration.

The independent point comparison passes all 24 complete 190-tick inputs: 4,560 ticks, including ordinary and restored playback. The candidate also retains every one of the 1,112 frozen Eliza result rows across 170,688 ticks, with identical inputs, reference dependencies, reference bank, comparator and original grades. Those grades remain 1,056 matched, 48 unreached and eight missing-control annotations. All complete observations agree and no restoration differs; the notes receive no successful-action credit.

The point-return panel overlaps the first 190 ticks of the resource inputs, so their tick totals must remain separate. The frozen survey runner retains exit code 2 for its original annotations; the separate identity audit verifies that no grade, input, original observation or earlier result changed.

## Pinned evidence and reproduction

`build/agent-eliza/acceptance60` contains the immutable C60 source and support-library snapshot. Its initial source aggregate is `1c4a44b3e22b0dff0f019a65da173dbe5c009808b08f50826521c9381ff81f66`. The only private runtime change is `anchor-point.patch`; `candidate-source.json` records its digest and normalized resulting source digest. `candidate-pins.json` records source, test and library bytes. The proposal has not been applied to the shared C61 source.

- `native-final/original.json`: complete positive original actor/child timelines and stage handoffs.
- `validated/comparison.json` and `validated/host.log`: the independently validated host milestones, executable identity and complete saved host observations.
- `point24-fixed/eliza/report.json`: exact point comparisons through the entire summon and return.
- `frozen1112/eliza/report.json`: unchanged frozen Eliza gameplay observations and grades.
- `validation.json`: hashes and identity checks tying these artifacts to the candidate.

```powershell
python -B tests/eliza_sekhmet_team_test.py
python -B tests/eliza_move_coverage_test.py
python -B scripts/eliza_sekhmet_team.py --build build/roster-c60 --out build/agent-eliza/replay --reference build/agent-eliza/acceptance60/native-final/original.json --host build/agent-eliza/acceptance60/bin/eliza-sekhmet-team-test.exe --host-manifest build/agent-eliza/acceptance60/candidate-pins.json
```

Omit `--reference` to remeasure the original. The script hashes its scoped category, child and handoff helpers explicitly and adds no global `original_*.py` adapter. Four grader regressions reject fabricated entry/return outcomes, missing team-role transitions, incomplete matrices, truncated or un-restored host timelines and hidden resource disagreements. Three coverage-audit regressions preserve separate ordinals for identical conditions, withhold immediate-dispatch credit from visible successors and withhold positive coverage from identical original misses.

## Finite move queue

`scripts/eliza_move_coverage.py` generates `move-coverage.json`, preserving every authored source index and input-link ordinal. Its reusable `audit(table, cases, report, residual, native_panels=())` accepts another fighter's exported table and evidence; `key(condition)` identifies exact serialized condition duplicates. Eliza's CLI supplies her existing residual classification separately.

The installed table has 645 root moves, 168 input destinations and 11,298 ordered input links. Those links contain 895 distinct complete condition encodings and 10,403 duplicate sites. Identical encodings share interpreter semantics; they do not prove different source states, ordinal priority or cancel windows. The frozen combat campaign provides 51 positive target destinations and 45 positively displayed input destinations. A target whose visible successor appeared still requires native immediate-dispatch evidence. The new panel supplies 168 raw native selection examples across nine input destinations as additional context evidence, without claiming a particular ordered predicate merely from its destination.

The earlier review's 104 residual destinations are finite and individually listed: 32 stance, 20 movement, 18 recovery/burst, ten defense, nine team, six other follow-ups, four kara/snap, three intro, one normal dispatcher and one assist dispatcher. These are not 104 newly discovered playable commands. Existing reserve, recovery, command and intro panels supply bounded context evidence; the audit retains their prior classification and sample IDs. No row is declared disabled solely because its name looks internal or it missed a survey request. Native ties, disabled predicates and individual ordered windows remain explicit review work.

```powershell
python -B scripts/eliza_move_coverage.py --build build/roster-c60 --reports build/roster-full60/eliza --review build/roster-first53/review --native-panel build/agent-eliza/acceptance60/native-final/original.json --out build/agent-eliza/acceptance60/move-coverage.json
```

The next queue includes those remaining ordered routes, positive blood creation and collection through team changes, legal Sekhmet and Vampire contacts/cancels, full assist entry/contact/interruption/departure, DHC recovery and repeated team handoffs. Native full-stage collision and availability timing, additional character interactions, resource HUD, automatic entrances, camera/effects and audio/pixel comparisons remain open. This milestone does not complete Eliza's wider acceptance.
