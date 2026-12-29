# Original in-game Help and Settings

Status: **Q11 and Q12 passed**, bounded to the Windows offline menu flows
described here. The [immutable receipt](checkpoints/ingame-help-settings.json)
separates new implementations, existing repairs and existing code verified.

## Shared original routes

The original pause handler selects `InGame.gbs / PauseOptions` in `0067B6D0`
(kind 7). The `0066FBB0` submenu path replaces its rows and plays the same
`P1MenuIntro`. The host now uses that authored view for `helpInGame.ini` and
the eight-row `optionsInGame.ini` page. The shared layout supplies the logical
player heading, choices, scroll markers and seven-frame exit.

`ACT_HELPSCREENINGAME` reaches `HelpScreenInGame` through `0066FBB0` and
`005D5440`; the factory at `005D6A16` creates the handler. `0043B640`
initializes its `Help.gbs` resource. Activation `0062B8E0` records the paused
owner, while `0062BC30` starts Intro and localizes nineteen named labels.
The host now displays that artwork and those labels instead of its previous
instruction placeholder.

`0062BAF0` waits for opening-controller activity to clear, then accepts the
combined menu packet's accept/cancel edges. Start alone does not dismiss the
screen. Exit reverses the five-frame Intro; `0062BF00` pops one screen only
when its recorded animation token completes. The original owner-index activity
lookup is retained, including its distinction from the assigned physical slot.
The host adapts SDL button/trigger samples; hardware and generic DirectInput
activity equivalence remain separate acceptance work.

`005B2470` restores ten shared settings before its paused-state branch. In
a paused match it preserves rounds, timers, language, voices and other unrelated
settings. The previous host route opened the complete main-menu settings page
and its wider reset. The new route uses the original subset and scoped reset,
while reusing the existing audio, delay, viewport and persistence consumers.
The hidden voice-chat/safe-zone/tournament defaults are retained as stored values;
this does not certify every hidden setting consumer. Main-menu defaults are not
newly certified by this paused-branch comparison.

## Shared presentation and input repairs

The first live render exposed a single-line text shortcut: the How to Play
description extended beyond the panel. `006B5D60` supplies word boundaries,
explicit newlines, strict height cutoff, tracking and leading. `_JP` fonts use
character boundaries, selected by `006B4FD0`. The recovered multiline component
now feeds the shared Controls/Remap/Help/paused-Settings renderer. Existing
`006B6AE0` fitting, `006B6A30` block height and `006B51A0` alignment are composed
per line. Mode-4 ellipsis remains outside this component's acceptance.

The second render exposed a pre-existing sprite-reader bug: it treated the
whole `+7C` word as horizontal flip and the next word as vertical flip.
`006B4A40` instead reads horizontal bit 0 and vertical bit 1 from `+7C`.
Correcting this shared reader restores the bottom/right border orientation.
The installed Help asset regression distinguishes both directions.

Settings also now accepts normalized MP as cancel, alongside MK and Escape,
as combined by `004587A0`. This is a repair to an existing host consumer.

## Native comparisons

- `compare-ingame-menus.py`: **4,650 cases, zero mismatches**, executing
  `0062BAF0`, `0062BC30`, `0062BF00` and paused `005B2470` through return.
  Animation, label and stack services are recorded fixtures. Settings allocation,
  lookup and release are bounded fixtures; default writes, persistence flags,
  scope branch and native string cleanup execute unchanged.
- `compare-ui-text.py`: **8,640 cases, zero mismatches**, executing `006B5D60`
  through return. The fixture supplies sparse glyph metrics, previously checked
  tokens, allocation/release, string length and vector capacity. Line append is
  recorded. Word/character grouping, line breaks, width/height limits, spacing,
  tracking, leading and integer bounds execute unchanged. It does not certify
  complete drawing, all font-fitting modes or the full native UI framework.

The original executable SHA-256 is
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

```powershell
python -X utf8 -B scripts/compare-ingame-menus.py `
  --exe <original-SkullGirls.exe> --test <original-ingame-menu-test.exe> `
  --module-dir output/native-compare-deps --report <fresh-menu-report.json>
python -X utf8 -B scripts/compare-ui-text.py `
  --exe <original-SkullGirls.exe> --test <original-ui-text-test.exe> `
  --module-dir output/native-compare-deps --report <fresh-text-report.json>
```

## Accounting

New implementation: **two shared reachable flows** (authored How to Play and
paused Settings) and **three recovered decision/layout components** (Help,
paused defaults and multiline text). These are different categories, not five
complete original functions. There are **zero new complete native function
bodies and zero new move destinations**.

Existing host repairs: sprite flip flags and MP cancellation. Existing code
verified separately includes Controls capture/saves, Controller Remap, settings
consumers, and Story/Survival progression. Asset-loader consolidation is integration
work, not another recovered function.

The 1,630 active destinations, 14 original-inactive destinations and zero
unresolved destinations are unchanged. The full remaining runtime-function
count remains unknown. All 26 broad completion gates remain open.

## Validation and remaining scope

The final candidate-3 Windows Release build passed **169/169 CTests in
629.17 seconds**, with zero failures, skips or disabled tests. **Eight additional
executions** of controller, settings, Story and Arcade tests passed across
`data01` and `data02`. All **13,290 native cases** were rerun successfully against
the frozen binaries. The receipt pins **368 source files and 97 binaries**;
source and binary hashes remained unchanged throughout validation.

All nine final fixture images were inspected: English/Spanish/Japanese Help,
paused Settings, main Controls, Controller Remap and three gameplay Controls
contexts. Each image is byte-identical across the two depots. The Help description
now wraps and the bottom border no longer crosses its labels. These are fixture
render checks, not original-game screenshot equivalence or complete localization
acceptance. The original authored label boxes remain unchanged.
The five existing Controls/Remap images are also byte-identical to Q10, verifying
that shared asset-loader consolidation and the extended text path preserve those
previously accepted fixtures.

Rebuild with the recorded `build-all-3.cmd`, then run:

```powershell
ctest --test-dir build/roster-current-release --output-on-failure
```

`build/remake-ingame-help-settings/validate-all-3.py` records the exact native
and depot commands. It creates its immutable output directory once; use a fresh
candidate name for another acceptance run rather than overwriting this receipt.

Candidate 1 built and passed controller/settings smoke tests; image inspection
found missing multiline layout. Candidate 2 passed those checks plus actual
Story/Survival entry and return, but its images exposed the sprite flip bug.
Both candidates and the initial failed native-fixture attempt remain preserved.
That fixture failure was a missing callee stack pop in the intercepted screen
service; disassembly corrected the fixture, not the implementation.

The new live regression covers the native opening release gate, combined
keyboard dismissal, Start rejection, five-frame exit, paused combat, original
settings subset, seven-frame return, scoped defaults, save/reload and preserved
Controls/match rules. English, Spanish and Japanese Help renders exercise the
installed fonts and localization. Actual Story and Survival tests ensure both
screens return without retrying, damaging or advancing the encounter.

Remaining work includes complete original pause presentation, tutorial-specific
layout, character-select/online Controls entry, other Help hardware views,
physical devices, full localization parity, scene-stack/timing parity and
asset-backed Linux acceptance. The prior 216-bot matrix remains separate and
has not been rerun for this UI pass. Preview 12 remains the published release.
