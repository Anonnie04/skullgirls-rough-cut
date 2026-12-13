# Presentation follow-up

This pass restores specific original presentation paths. It does not establish
complete visual or audio parity with the original game.

## Round-ending follow-up (13 December 2026)

KO, time-out, draw and double-KO now select their original localized captions,
render native label/font tracks and share one clock across recovery/results.
See [round-ending references, checks and remaining limits](round-end-presentation.md).

## Character resource displays

The HUD now draws Black Dahlia's six chambers and Umbrella's Hunger display
from the installed `InGame.gbs` hierarchy and texture atlases. It reads live
character state on each draw, so restoring a fight also restores its resource
art without a separate stale UI cache.

The original Windows executable's `FUN_0063d640`/`FUN_0063d990` bind Dahlia's
ammunition textures and interpret FOIT slot `0x63` as a decimal queue. The
millions digit supplies the chamber count; the units digit supplies the next
shot. The next shot uses the large icon, followed by five small icons, including
Standard, Shotgun, Rail, Fire, Ice, Lightning and Empty.

`FUN_0063bec0`, `FUN_0063c4b0` and `FUN_0063d390` bind Hunger levels, cover
timelines, full-gauge glow and teeth. The display reads slots `0x68`, `0x6a`
and `0x64`, preserves the original 111-unit transparent-cover steps and the
level-1 full-gauge exception, and selects the authored Ravenous texture
variants. Adjacent level transitions and glow clocks are part of the combat
snapshot and stop while the simulation is paused. P1's level-4 backing differs
from P2's in the installed scene; those authored layers are retained.

The renderer also handles Otter's reserved white texture (`0xe901ffff`), which
Hunger uses for its solid and translucent masks rather than an atlas image.

## Intros and results

Beowulf's immediate initialization previously evaluated Stand's falling/turning
links before the intro handoff published grounded state and facing. The handoff
now supplies those host inputs before evaluating his original initialization
records. It no longer enters JumpFall or TurnStanding during a neutral return.

Normal and Perfect results now load `PrePostHud.gbs`'s `Round Win` view and its
208-tick `Fight Win Animation`/`Fight Win Animation Perfect` timelines. The
Perfect path selects the original replacement header texture as in
`FUN_00636210`. Perfect selection considers all members of the winning team;
a draw cannot select it. The result clock and selection live in the existing
fight snapshot. Result controls remain available after the animation finishes.

## Verification

Build the app and focused regressions together:

```sh
cmake --build build-netplay-host --config Release --target presentation-preview-check -j 4
ctest --test-dir build-netplay-host -C Release --output-on-failure -R "^(resource-hud|hud-moves|intro-moves|match_start-moves|versus-moves|netplay-moves)$"
```

All six focused checks passed on the local Windows x64 build. The first grouped
run passed five checks; its HUD fixture used an outdated P1/P2 layer expectation.
The rebuilt HUD check passed after that reference expectation was corrected.
The normal/Perfect result artwork and integrated character resource HUD were
also rendered and visually inspected. No production change was required for
that fixture correction.

`resource-hud` is asset-independent. The other checks require the user's game
archives. HUD checks cover native encodings, both sides' scene composition,
all ammunition types, Hunger levels, masks, teeth, rendered pixels and restored
resource state. Intro checks exercise variants, authored child events, skips
and recovery. Match-start checks also cover normal/Perfect result assets,
selection, timeline completion and snapshot restoration. Optional output
arguments to the HUD and match-start executables write local PNG previews.

## Still required for presentation completion

- Validate full visual sequences against captured original matches, including
  character-specific resource/effect behavior, hitstop, camera and audio timing.
- Complete reserve ammunition indicators together with persistent reserve
  character resources; the current team host does not retain a full bench actor.
- Compare interrupted/repeated Hunger transitions, veins and resource visibility
  during assists, tags and super freezes against the original UI controller.
- Finish original text/font behavior outside the round-ending labels, and
  compare complete ending-event timing with captured original matches.
  The result-choice prompt still uses the reconstruction's text renderer.
- Validate the shared rendering path on Linux with original assets and on both
  platforms' actual graphics/audio devices.

These are acceptance requirements, not completed items inferred from loading
the corresponding assets. Combat verification remains separate from presentation work; the recorded
failures are addressed in the follow-up below.

## Combat follow-up

The previously recorded Beowulf/Umbrella combat failures are addressed in the
[13 December combat follow-up](combat-failures-2026-12-13.md). Those checks pass
locally; their scope remains distinct from full presentation or combat parity.
