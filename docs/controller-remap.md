# Controller Remap

This development pass connects Help & Options → Controller Remap to the
original `Controller_Choice` view in `ui/Win/Main.gbs`. It stages two keyboard
banks and five physical controller slots, publishes assignments on confirmation,
and returns to the same Help entry after the authored outro. Menus, Controls,
loading, offline gameplay and the local online-input consumer share the same
two-player device routing. Physical device assignments are session state;
this pass does not invent persistent SDL device identities.

## Original reachability and behavior

`ACT_CONTROLLERREMAP` in `00655200` writes manager mode 20 at `00656541` and
activates `Controller_Choice`. Manager `00581230` dispatches modes 18–20 to
`005844E0`. Main-menu handler `00652B00` forwards animation and label messages
to that view. Handler `006526A0` consumes mode 21, deactivates the view through
`006A71E0`, and returns to main-menu mode 1. The host retains its existing Help
cursor rather than reconstructing the original handler stack.

The new implementation preserves keyboard-first selection, the one-successful-
keyboard-change limit, all five controller slots, occupied-side checks, the
native keyboard-bank confirmation quirk, mode-specific acceptance and the
accept-before-cancel ordering. Complete helper `0057BCE0` fills unchosen slots
with the original complementary defaults and updates the saved assignments.
`00454410` and `004573E0` publish those values. Cancellation without acceptance
leaves the live assignments unchanged.

The original executable SHA-256 is
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
The [native comparator](../scripts/compare-controller-remap.py) executes
`0057BCE0` completely and the assignment/input decisions in `005844E0`, retaining
the native lookups, comparisons and state writes. Explicit interception addresses
and hit counts are recorded in `build/remake-controller-remap/native-1.json`.
UI labels, animations, speech and logging are bypassed; mode-18 asynchronous
scene cleanup is supplied as already ready. These are **not** two fully recovered
native UI function bodies.

The comparison passed **5,148 cases with zero mismatches**: 784 default/finalize,
1,680 individual-device, 384 entry, 576 float-threshold, 224 keyboard-edge and
1,500 interleaved scenarios. It includes NaN thresholds, swapped keyboard banks,
occupied sides and simultaneous confirm/cancel.

```powershell
python -X utf8 -B scripts/compare-controller-remap.py `
  --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe `
  --test build/roster-current-release/original-controller-remap-test.exe `
  --module-dir output/native-compare-deps `
  --report build/remake-controller-remap/native-new.json
```

## Host integration and accounting

- **New implementation:** one complete native assignment helper (`0057BCE0`),
  one recovered decision component (`005844E0`) and one newly reachable Help flow.
- **Host integration:** five physical SDL slots feed the two logical players;
  the existing Controls glyph selector now receives the assigned physical slot.
- **Existing-code repair:** replacing a controller between consecutive polls
  now releases the old device and requires a neutral sample before input resumes.
- **Existing code exercised:** Controls capture/save, settings/Help, configured
  input readers, loading and online-input regressions. These are verification,
  not additional newly implemented native functions.
- **No gameplay destination credit:** 1,630 active verified, 14 original-inactive,
  zero unresolved. The total missing runtime-function count remains unknown.

The authored scene supplies slot positions, side graphics, fonts and Intro/Outro
clips. SDL device names use the existing recovered `006B6AE0` shrink-to-fit path
so longer names remain inside selected-slot bounds. This is a local presentation
choice, not a claim that the original authored wrap mode or all label handling
has been reproduced. Focus/reconnect neutral guards are explicit host policies.

## Validation and remaining scope

The final candidate 3 rebuilt successfully and passed **8/8 focused Windows
CTests** in 32.78 seconds, plus **4/4 additional Controls/settings executions**
across `data01` and `data02`. Both final remap renders were inspected. The
[receipt](checkpoints/controller-remap.json) records the source/binary manifest,
native comparison, logs, images and distinct original depot identities.
`build/remake-controller-remap/verified-build-3/` preserves the tested binaries
and sources. Hashes were checked again after the tests.

The live test enters through the Help action, assigns physical pad five to P1
and keyboard bank zero to P2, confirms, waits for the eleven-frame authored
outro, then exercises the new assignments in menu and gameplay consumers. It
also covers cancel rollback, held-confirm suppression, reconnect/focus neutral
guards and replacement-device identity. Existing input-consumer regressions
remain separate from that new flow.

```powershell
cmake --build build/roster-current-release --parallel 3 --target `
  skullgirls-main-menu original-controller-remap-test original-controls-test `
  controls-profile-test runtime-data-test controller-moves-test `
  settings-moves-test intro-moves-test netplay-moves-test
ctest --test-dir build/roster-current-release --output-on-failure `
  -R '^(runtime-data|original-controls|original-controller-remap|controls-profile|settings-moves|controller-moves|intro-moves|netplay-moves)$'
```

Candidate 1 exposed an incorrect label-subtree lookup and failed its live smoke.
Candidate 2 passed its input checks, but visual inspection found long-name
overflow. Those diagnostics and the candidate-2 pin are retained; candidate 3
is the accepted result.

Physical hardware, asset-backed Linux execution, speech, full localization and
all original scene-stack/timing behavior remain unverified. Only Help mode 20
is live-integrated here; mode-18 match entry and mode-19 automatic startup have
native decision tests, not complete host flows. No broad M07/P01 gate is closed,
and the prior full-suite and 216-bot-match receipts remain separate binary pins.
