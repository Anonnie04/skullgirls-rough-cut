# Black Dahlia result animation and bomb sonar — 29 December 2026

This focused pass is now included in [Preview 13](releases/0.1.0-preview.13.md).
The later [release receipt](checkpoints/preview13.json) records the full 181-test
Windows rerun and public package checks; the focused evidence below is retained
with its own original build identity and scope.

The report was a repeating ding with a blue circle near the end of a Peacock
versus Black Dahlia Arcade fight, followed by Dahlia's tea-party result appearing
without her playing the animation. The empowered-state sound was ruled out by
the user. A deterministic bot match reproduced the bomb sonar continuing after KO.

## Repairs and original references

- Dahlia's combat animation adapter excludes result links. In the old host path,
  TeaTime remained in move 566, `WaitForSignal`, throughout a 1,500-tick test even
  with its timer expired. Results now use the existing authored playback engine,
  whose `004985C0`/`00498AE0` link handling advances the complete body/prop sequence.
- Root spawns now expose the root as both owner and spawner, as in `0049A260`.
  An empty owner bank previously gave the third bunny and nested props incorrect
  facing. Native default scale and world velocity during scripted turns are also
  preserved by the result bridge.
- `0058EFA0` constructs absolute layers in descending order and composites
  translucent sprites in reverse. The host's source-over result pass now uses
  ascending layer and birth order for Dahlia's absolute props. This places the
  chair behind her body. Relative props still use the spawner/opponent rules
  from `0058EAF0`/`0058ECA0`.
- Entering results retires suspended reaction, throw and super controllers.
  `0048BEC0` returns a live actor, and `0049CDF0` changes that actor's current
  move; the host must not leave an older controller shadowing its result move.
  In the reproducing match, the bomb's cached target still had 575 health and
  the grabbed flag after Peacock's actual health reached zero. The stale release
  dispatcher was never ticked during results. Related-actor reads now see the
  result actor and current health/capture state.
- A separate local presentation rule starts surviving `BLACKDAHLIA_SUPER_BOMB`
  objects on their authored `End` record at the result boundary. This is **not a
  claim of native round-transition equivalence**. The original bomb's floor
  record legitimately repeats event `4115016474` and spawns `VFX_Sonar`; fixing
  its stale attachment alone still left that floor warning running forever in
  the host's indefinite Retry/Main Menu screen. The original `0059C150` and
  `0058A190` proceed through result signals and a later screen handoff. The local
  rule lets the existing cleanup animation retire the bomb and its sonar while
  leaving combat warnings and newly spawned outro props intact.

## Verification

Evidence is in `build/dahlia-user-report-2026-12-29/`. Failed candidates and the
baseline are preserved, including the intermediate fix which detached the bomb
but did not stop its floor sonar.

- `scripts/check-dahlia-outros.py` compares 28 cases: both player sides, both
  facings, six win selectors and the lose selector. Each compares 360 frames of
  body and child move/record/timer/pose/position/facing/scale/opacity/signal state
  against the installed original executable. It also checks snapshot restoration.
- `tests/dahlia_presentation_moves_test.cpp` reproduces the actual KO path,
  requires the tea sequence to finish visibly, and checks chair placement.
  Its default run includes bot seed 1409, which reproduced the sound leak.
  The regression requires sonar during live combat, no late-result sonar, and
  no surviving bomb/sonar objects after their cleanup.
- `--bots` runs 12 original-Lua bot matches and 1,200 post-KO ticks per match.
  `--render` saves software-rendered result frames at ticks 100, 180 and 300.
  These reduced render fixtures omit some full encounter assets; they verify
  the body/chair composition, not whole-screen visual equivalence.
- Native comparison provenance records the original executable, exported move
  data and host executable hashes. A cached reference is accepted only if its
  executable/data hashes and trace digest match.

Final focused evidence: **28/28 original outro cases pass on each depot**
(20,160 compared frames across data01/data02), with snapshot restoration exact
in all 56 host cases. The data01 check reuses the freshly captured native trace
after verifying identical exported move data and original executable hashes.
**24/24 bot matches pass** (12 per depot), each followed by 1,200 result ticks.
The original bomb `End` record was also executed independently and reached its
destruction marker on the fourth evaluation. Software previews from both depots
show Dahlia seated in front of the chair.

The application and affected integration targets rebuilt successfully. **11/11
focused CTests passed:** Dahlia presentation, Dahlia moves/ammunition/takeoff,
roster intros, versus, Arcade, online replay, offline replay, replay format and
recording timeline. The online fixture additionally passed on data01, including
rollback, failed-save retry, spectator catch-up and abandoned-round checks.
These verify pending recorder changes included in the working-tree application;
they do not complete the paused online replay acceptance task. The previous
178-test suite and 216 replay rounds are not claimed as fresh patch validation.

The frozen build, sources and evidence are under `verified-final/` in the evidence
directory. Application SHA-256:
`974a1bfd2348d163c6c05d20ed0664ede6c76618494aff780df7c38d5d06d18b`.
The desktop shortcut continues to target `runtime/skullgirls-main-menu.exe`.

The application crossed MSVC's standard COFF section limit after these changes;
its target now uses `/bigobj`, as the existing movement test targets already do.
`SKULLGIRLS_STAGE_RUNTIME` now defaults to OFF: building no longer replaces the
human-testing application before validation. A prematurely auto-staged candidate
was preserved and the accepted application restored while final checks ran.

The original reference is the local installed `SkullGirls.exe`, SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

## Scope and counts

**New move destinations: 0.** This pass repairs host integration and adds a
bounded result-screen cleanup rule. The authored outro moves, prop scripts,
bomb sounds and bomb cleanup record were already present and are verified
separately from these changes.

Arcade still uses the existing Enter: Retry / Esc: Main Menu result controls.
The original “Is this how the story ends?” continue presentation remains missing.
This pass does not complete that UI, all roster result animations, native KO
timing, or the broader remake. Publication is recorded separately in Preview 13.
