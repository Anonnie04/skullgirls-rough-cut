# Deferred matchups

The first-pass pool contains Filia. Each unfinished character can face themselves or Filia in either slot and either direction. The comparison runner rejects other opponents. Add new opponents only after their pass is accepted and record the build in [Character parity](CHARACTER_PARITY.md).

## Incidents

These failures surfaced during Windows regression checks outside the accepted opponent pool. No ineligible matchup has been used to tune gameplay or counted as a combat pass.

| Actors | Observed failure | Reproduction and reopening condition |
| --- | --- | --- |
| Peacock and Parasoul | On W53, `peacock-interceptions` produced 750 samples against the expected 748 in the mixed test. The 584 eligible samples all matched the native evaluator. The source of the total count difference is unresolved. | See `build/roster-windows53.log` and `tests/peacock_moves_test.cpp`. Keep both directions and the original count. Revisit the mixed test once either character passes. |
| Valentine and Parasoul | The W46 standalone `valentine-moves-test --surgery` failed on move 187 facing left. It reported no capture, damage or release. The other direction captured and released for 1,200 damage. | See `build/roster-p10-dev/surgery46.log`. Reopen after either character completes the first pass. |
| Parasoul and Cerebella | `cerebella-moves` reported `Reflect 210 item=0 at 9 right=0 counter flag or life loss`. The 9 identifies the command delay. The assertion did not report the first divergent tick. | See `build/roster-bella-final.log` and `verify_deflector` in `tests/cerebella_moves_test.cpp`. Resume only when one of these actors may be used as a verified opponent. |

## Existing follow-up work

These are follow-up questions from the existing project queue. They are outside the new acceptance counts.

| Matchup | Check when eligible |
| --- | --- |
| Parasoul against Cerebella | Reflected shots and set tears |
| Peacock against Cerebella | Reflected projectiles, summons and owner interruption |
| Umbrella against Cerebella | Bubble reflection and release through team changes |

Previous cross-roster regressions remain separate from the first-pass comparison reports.
