# W57 character checkpoint

The December 26 character pass used one agent for each of the 17 remaining
fighters and integrated their fixes into one Windows Release build. The
[per-character report](roster-character-agents.md) links each fighter's
measurements. Wider character acceptance remains open in
[CHARACTER_PARITY.md](../CHARACTER_PARITY.md).

## Changes

The runtime reuses the existing ordered command selectors, authored animation
records, takeoff handoff and capture controller. It now preserves inputs on
the first airborne marker, incoming speed through authored crouch drag,
Cerebella's uncaught Showtime movement and owner-team throw-meter writes.
Held intros follow the installed selector and seeded fallback. The final
mobility correction admits the full original command order and applies one
timer update. The guard-counter correction rejects the final display tick
after the original command window has closed.

## Common build

The immutable snapshot is `build/roster-w57`. The playable executable is
`runtime/skullgirls-main-menu.exe` and matches the Release output. The 118
gameplay source hashes are recorded in `build/roster-source57.json`, aggregate
`45b3df9e9c538cc12070a960c19368b4121b1d290637d808ba1d487f5fc1ac42`.

| Artifact | SHA-256 |
| --- | --- |
| `filia-trace.exe` | `887b0298d5c28988de41a002efd70716d6e7bb0be0a84621b172702aba0bf391` |
| `intro-moves-test.exe` | `a4493e63f1acb0e34f1323af2fd7463103ba0d761e00610851efa667ee266ce3` |
| `skullgirls-main-menu.exe` | `6ff89d6226dc5305d959be7a234cedbda286f4d7b0bb4678ad9196683bae38f0` |
| Original-table exporter | `f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d` |

The installed original executable remains read-only, SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

## Verified results

| Panel | Result | Evidence under `build/` |
| --- | --- | --- |
| Frozen non-Filia combat | 19,544 equal replays; 3,074,736 ticks; zero rollback differences | `roster-full57/summary.json` |
| Filia combat and extra checks | 622 combat matches through 99,792 ticks; 176 additional checks pass | `filia-parity/roster-w57/summary.json` |
| Focused runtime suites | 18/18 pass, including guard-counter deadline and Circuit Breaker | `roster-focused57.log` |
| First-airborne commands and crouch drag | 1,000 equal replays; 108,592 ticks; all original hashes and grades retained | `roster-timing-w57-audit.json` |
| Unseeded double-jump boundary | 136 equal replays; 14,824 ticks; saved verification passes | `roster-mobility-w57/summary.json` |
| Authentic Circuit Breaker air dash | 128 equal replays; 55,040 ticks; saved verification passes | `robo-circuit57/report.json` |
| Live guard counters | 48 visible and 32 late replays; 128 deadline decisions; all validators pass | `agent-parasoul/common57/validation.json` |
| Ordinary throw meter | 408 equal replays; 70,888 ticks; 16 diagnostic controls and four bank tests pass | `roster-first57/resources/captures` |
| Cerebella branch matrix | 152 equal replays; 40,448 ticks; saved verification passes | `agent-cerebella/transition-w57/report.json` |
| Umbrella branch matrix | 176 equal replays; 33,936 ticks; independent replay validator passes | `umbrella-agent/transition-w57/report.json` |
| Umbrella resources | 368/368 passive, active, intro and reserve comparisons retain prior results | `umbrella-agent/final57-evidence.json` |
| Peacock held intros | Four overlapping 252-input panels agree; all saved verifiers pass | `agent-peacock/final-w57.json` |
| Peacock projectiles and items | 232 projectile comparisons and overlapping 72-item panel agree | `agent-peacock/final-w57.json` |
| Supplemental command-grab meter | 48 equal replays; 19,128 ticks and 38,256 settled team-meter samples | `agent-cerebella/command-meter57/summary.json` |
| Roster regression | 1,208 matches through 147,464 ticks | `roster-regression57` |
| Selected Windows suites | 30/30 pass; mixed interception suite remains separately deferred | `roster-windows57.log` |
| Original damage calculations | 10,824 comparisons; zero mismatches | `roster-p10-dev/damage57.json` |
| Original cancel decisions | 3,080 decisions plus 4,752 normal and 4,032 competing inputs; zero mismatches | `roster-p10-dev/w57-cancels.json` |
| Scoped helper interceptions | 584 samples across 38 trials; zero mismatches | `roster-p10-dev/guards57.json` |
| Common Windows evidence binding | Passes binary, suite, reference and full regression checks | `roster-first57/windows.json` |
| Historical native audit | Retains all prior matches and closes all 774 W37 open comparisons | `roster-native57.json` |
| Offline fixture and native cap tests | 23 offline tests and two native cap tests pass | `roster-offline57.log` |

The frozen non-Filia action grades remain 18,283 confirmed actions, 1,225
identical original misses and 36 identical missing-positive-control notes.
The new mobility panel retains 72 confirmed actions and 64 original misses;
Circuit Breaker retains 96 active paths and 32 inactive controls. Identical
frames do not turn a missed original action into a successful one. Input
identities, native banks and prior action grades are preserved.

The selected Windows checks and their independent native comparisons pass
against the common build. Earlier W56 results remain separately recorded in
the [character report](roster-character-agents.md).

`build/roster-checkpoint57.json` binds the final report and log hashes to the
source snapshot, playable executable and unchanged installed original.
The exact per-panel reproduction commands remain in the linked character
documents. The common focused suites and saved Windows proof can be checked
with:

```powershell
ctest --test-dir build/roster-current-release -R 'takeoff|annie-throw-meter|parasoul-counter-deadline|robofortune-circuit-dash' --output-on-failure
python -B tests/roster_windows_test.py --checkpoint 57 --release build/roster-current-release --roster-scope --out build/roster-first57/windows.json
```

## Remaining acceptance work

The combat survey and this implementation pass are bounded evidence. The
per-fighter inventory still has unmeasured team combinations, live recovery
and resource routes, asymmetric projectile interactions and presentation
checks. The original reference still cannot follow the complete point/tag
continuation of late guard-counter requests 33–35. Their measured native
deadline decisions pass separately. The historical mixed
`peacock-interceptions` test remains deferred; the scoped roster comparison
does not replace its result.

These overlapping panels are not added to the frozen 20,166 combat total.
