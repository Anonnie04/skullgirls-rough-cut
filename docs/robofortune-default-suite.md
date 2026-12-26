# Robo-Fortune complete default fixture on C63

The sealed C63 default executable fails `Robo move damages opponent: 162`. Its combat and Headrone fixtures reset from the previous starts, then move the bodies by assigning `practice_x`. The left-facing bodies and the closer Spinny-L target consequently disagree with the facing and scripted context initialized by reset. Circuit recharge also inherits positions from the previous fixture.

The private correction declares both `practice_starts` before each reset, including the closer Spinny-L target, and initializes recharge starts for its requested facing. Every existing assertion is preserved. No runtime change is needed for this correction.

Built from sealed aggregate `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`, private executable `37d2dc92648dafff81e61d675e934a752516625c746d6a01e7fa164dd6012283` passes the **complete default suite**: all command, damage, recovery, head-slot, magnetic catch/slam, Circuit Breaker, recharge, pause/restore, beam-tier and rendered beam-range assertions in both facings. The separate eight-path `--circuit-dash` mode also passes. All 40 parsed `check` expressions remain identical to the sealed test source.

The fresh original QCF+LP control uses declared 700/1000 starts, reversed for the other facing, floor 64 and width 1700. Both original streams finish all 1,607 ticks. Each selects move 162 and lands one 650-damage hit on tick 24, leaving 14,850 victim life. These repeat the earlier original and hosted controls without overwriting them.

The minimal patch is `build/agent-robo-team/default63-test.patch`. Complete source, test, library, support-object, executable and log hashes are in `build/agent-robo-team/default63a/manifest.json` and `default63-final.json`. The original observations are in `beam162-original63.json`; the baseline failure remains in `default-c63.log`. Shared source and tests were not edited by this private verification.

This full-default result is finite test acceptance. The separate [team resource panel](robofortune-team-heads.md) retains its 24 matching resource round trips over 48,592 ordinary and 43,248 restored ticks, alongside 16 strict post-Ram object-timing differences. Those differences, full-stage team timing and wider character/presentation acceptance remain open.

```powershell
build/agent-robo-team/default63a/test.exe runtime/data02
build/agent-robo-team/default63a/test.exe runtime/data02 --circuit-dash
python -B build/agent-robo-team/beam162-native63.py
```
