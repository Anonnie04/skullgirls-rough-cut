# Deferred matchups

The first-pass pool contains Filia. Each unfinished character can face themselves or Filia in either slot and either direction. The comparison runner rejects other opponents. Add new opponents only after their pass is accepted and record the build in [Character parity](CHARACTER_PARITY.md).

## Incidents

The following failure surfaced during the existing Windows regression run. It is outside the accepted opponent pool. No ineligible matchup has been used to tune gameplay or counted as a combat pass.

| Actors | Observed failure | Reproduction and reopening condition |
| --- | --- | --- |
| Parasoul and Cerebella | `cerebella-moves` reported `Reflect 210 item=0 at 9 right=0 counter flag or life loss`. The 9 identifies the command delay. The assertion did not report the first divergent tick. | See `build/roster-bella-final.log` and `verify_deflector` in `tests/cerebella_moves_test.cpp`. Resume only when one of these actors may be used as a verified opponent. |

## Existing follow-up work

These are follow-up questions from the existing project queue. They are outside the new acceptance counts.

| Matchup | Check when eligible |
| --- | --- |
| Parasoul against Cerebella | Reflected shots and set tears |
| Peacock against Cerebella | Reflected projectiles, summons and owner interruption |
| Umbrella against Cerebella | Bubble reflection and release through team changes |

Previous cross-roster regressions remain separate from the first-pass comparison reports.
