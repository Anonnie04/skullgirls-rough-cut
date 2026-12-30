# Post-Preview 13 checks · 30 December 2026

Work started from `3768f61`. The [local checklist](../COMPLETION_CHECKLIST.md#current-verification-pass)
tracks the individual checks against [issue 1](https://github.com/Anonnie04/skullgirls-rough-cut/issues/1).
Generated logs, renders and trace inputs are local under `build/polish-01/`.
The original game installation is read-only for this work.

## Staged build

Local check 01 was staged in `runtime` for the first desktop test pass.
It passed 181/181 Windows tests with no skips. Five additional tests passed
on the other data layout. The [receipt](checkpoints/polish-01.json) identifies
the application and suite. Staging compared the executable hash before and
after the copy, checked the default data path, and verified the shortcut
target, working directory and arguments. The earlier build is retained under
`build/polish-01`. No public release was changed.

## Reference and scope

Steam app 245170, build 26588330, supplied executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
The 17 GFS files per depot matched their corresponding local files in
`runtime/data01` and `runtime/data02` by SHA-256. The layouts differ from
each other. Archive equality establishes which data the tests loaded.
Original routine comparisons, host tests and rendered frames cover
different parts of the behavior.

## Repeats and timing

| Reproduction | Change | Check |
| --- | --- | --- |
| Change volume while paused | Retain the pause latch and loaded voices on volume-only changes. Invalidate the voice selection when its routing changes. | `audio-settings` checks a muted Windows device, three volume changes and resumed playback. The old code failed this check. |
| Hit Filia while her private reaction clock and the visible character both play sounds | Give the live reaction ownership of follow-up cues. The private actor can supply a missing opening hurt voice after hitstop. | `voice-moves` exercises LP, HP, HK and both QCB supers in both directions. The check keeps separate impacts audible. |
| Leave Fukua on the win screen | Use the result animation's links and exit signal. Respect its random animation choices. | `voice-moves` logged 64 extra footsteps during ticks 300–1,199 before the fix and zero afterward. Under the test bounds the six early footsteps end at tick 81 and the exit fires at tick 82. |
| Watch the red health layer during an assist combo, KO or enhanced Survival fight | Hold while a living victim has an active combo count. Decay by 0.5% of that fighter's maximum health per tick, following 0063DDE0. | `hud-moves` and `arcade-moves` cover the active and assist bars, KO and 116.25 HP per tick at 23,250 maximum. |
| Tap takeover controls between quarter-speed samples or during a replay load | Consume the input edge once at the correct boundary. Preserve a short takeover tap until the simulation advances. | `replay_ui-moves` exercises both forms of input and recovery from a damaged replay. |

The audio probes count emitted events. Perceived loudness and device-specific
mixing still require listening tests. A global cooldown would hide legitimate
fast hits and is deliberately absent.

### Result animations

[Fukua](../scripts/check-fukua-outros.py) passed 24/24 comparisons per data
layout, 8,640 frames each. The signal-driven RunAway and Drill branches
use the same result clock as [Black Dahlia](../scripts/check-dahlia-outros.py),
which passed 28/28 and 10,080 frames per layout. The reference traces
include restore checks. Reusing a pinned original trace across both data
layouts gives two host runs of the same reference. Fukua's comparison covers
body state, signals and sound commands. It does not grade every prop pixel.

## Peacock

The [previous report](peacock-user-report-2026-12-29.md) had four
close-range differences. The single-target comparison fixture processed
two successful contacts in the same tick. The supplied routine stops after
one successful recipient contact. Correcting the fixture moved the first
difference from tick 170 to tick 278, where the runtime could lose the
fractional horizontal distance traveled during an airborne hit landing.

The new corner check starts 300 units apart. The expected landing X is
`3029 + 2 × 11.5 / 19.5`, followed by recovery at approximately 3041.17944.
Use [the contact fixture checks](../tests/roster_multi_contact_test.py) and
[the host landing regression](../tests/peacock_moves_test.cpp) separately.
[The original comparison](../scripts/check-peacock-reported-super.py)
on data02 passed all 52 cases, 19,952 ticks and 8,560 rollback ticks.
The 20 distance cases cover both player slots and directions. The remaining
32 examine input selection. The reference requires its pinned data layout.

## Arcade loss

The previous prompt accepted an immediate retry or exit. On a decisive
Arcade loss, the player can now choose Try Again or Give Up. Give Up
defaults to No. A retry preserves the selected fighters, colors, stage,
encounter and random stream while resetting the actual fight. Choosing
Yes exits without granting completion.

The PC loss flow at 00596540 and 0067B6D0 leads to the two actions from
`endgamestory.ini`. The confirmation uses `endstory.ini` and the two
outer slots of the dialog. The artwork comes from the installed Continue
Service, EndMatchOptions and DialogBox scenes. The menu retains the existing
30-tick input gate. Exact transition timing and the presence of a countdown
on other paths remain open.

The first test screenshot was white because the synthetic loss skipped
the normal knockout cleanup of the intro overlay. Removing that overlay
revealed both choices highlighted at once. The test now checks for a visible
image and changed pixels after switching the selection. The deselected
option fades over two ticks.

## Replays and user settings

New recordings store a short source ID and a content ID in the existing
Version field. The content ID covers characters-foits, core, sprites, stages
and ui archives. Paths and timestamps are excluded from the ID. File sizes
and timestamps are used to refresh a running session's cache. Data is read
in the background and resolved at entry to a recording or the chooser.
If the data cannot be read, the chooser warns that compatibility could
not be verified. Missing or older version strings and mismatched data
remain playable. The binary replay layout and online protocol are unchanged.

Both depots passed offline playback, rewind, 12,635-frame Replay Theater
round trips, confirmed online saves, failed-save retry, spectator catch-up
and abandoned rounds. The online checks use local fixtures. A mixed-platform
network session remains separate.

Saving audio options previously caused the next launch to infer legacy
bindings solely from the existence of a settings file. Newly saved settings
declare the fallback layout. A saved Controls profile has priority. The
unversioned format was shared by multiple releases, so existing settings
with three valid volume levels retain the legacy mapping. Users who saved
only settings before this fix cannot be distinguished from preview users.

## Boardwalk

The wheel previously used a fixed parent placement. Authored skinned meshes
now share animation samples per joint and keep each mesh's inverse bind and
parent chain. The 37 idle rigs use 31 clips. A full 4,000-tick loop ran on
both depots. For Innsmouth Night, 345,050 animated vertex records across
515 samples in each depot remained byte-identical to the earlier path.

Offscreen Windows D3D11 captures at ticks 0 and 1,001 exposed an additional
artifact in the center of the fighting plane. Four clock hands were drawn
at the origin. The rendering code now follows the local clock as in
004A64B0, including the minute and 12-hour clips. Supplying a fixed time
to the renderer leaves simulation and replay state untouched. The fix
changed 370 floor pixels at each center sample. Changing time alone from
midnight to 03:15 and 09:45 affected only the tower faces. The 3D renders
use the project's stage renderer and supplied assets. They are not a live
comparison against a Steam session.

The installed level also defines character-dependent visibility. That check
and camera reactions remain open.

## Combat replay

The combat candidate's `filia-trace.exe` SHA-256 was
`6494ab3d46530df85c174d4adbc1763a69ff990e5ff0c1093cde20c915d77229`.
This check predates the follow-up menu, settings, replay identity, stage
rendering and reserve HUD changes. Its inputs and verifier are saved under
`build/polish-01/frozen-candidate`, `frozen` and `reconcile_frozen.py`.

| Panel | Cases | Frames | Result |
| --- | ---: | ---: | --- |
| Filia | 622 | 99,792 | Matched in both input orders |
| Other 17 fighters | 19,544 | 3,074,736 | 16 differences against the old reference |
| Shared regressions | 1,208 | 147,464 | Zero differences |
| Peacock corrected reference | 42 | 14,468 | Zero differences |
| Umbrella corrected reference | 8 | 2,456 | Zero differences |

The corrected sets overlap the main bank. Eight differences were the known
Peacock close j.HK comparison at tick 42 and eight were Umbrella's late
Wish Maker release at tick 285. The verifier compared IDs, input bytes,
failure details and reference digests. There were zero unresolved or rollback
differences. Cases graded as unreached remain unreached. Preserving that
grade is a regression check and gives no evidence for the unexecuted move.

The same combat candidate ran 864 assist inputs, 144 tags and 144
Stunt Doubles per data layout. All 1,152 selected the intended action
and teammate, and output matched byte for byte after restore. This covers
the first accepted action in prepared 3v1 situations. Later transitions
and real network conditions require separate checks.

The additional `regular-tag-trace` scenarios span 750 ticks apiece with
Filia and Parasoul, both player sides and orientations, rapid and settled
tags. Each restored run takes five speculative three-tick branches before
returning to the saved state. All four output files (both layouts, normal
and restored) gave 16 checksums and the same full log SHA-256
`21421718098f679c2abb20227c8e8e13693b4a97ffc79679c380bec66b8abeb5`.

Four seeded fights against the archived Preview 13 executable produced
identical per-frame telemetry. The cases were Cerebella and Peacock at
difficulty 0, then Filia and Beowulf at difficulty 1, with Beowulf in
the reverse orientation. Historical AI-development reports predate later
combat changes. The 216-match comparison uses `matches-7.log` under
`build/remake-completion`, separate from the four direct comparisons.

The two-worker matrix finished 216/216 matches, 190 KOs and 26 timeouts,
with 1,633,242 ticks and 19,440 restores. Nine totals differed from the
six-worker historical run. All nine yielded identical per-frame telemetry
when the current and Preview 13 hosts ran each one in isolation. The harness
carried the previous fight's stage time into effects spawned by the next.
Setting the clock alone to 475,408 or 162,046 reproduced the two different
batch results for Valentine at difficulty 4. See the [second pass](polish-02.md)
for the fixture correction. These numbers do not establish AI equivalence.

## Routes and visual inspection

Both directories matched all 26 Challenge starts and 83 participants against
the installed executable. All 44 tutorials and 72 trials per directory
loaded, accepted the first 120 ticks and passed the restart/navigation
checks. These tests leave the objectives open. The launch logs and reference
comparisons are in `build/polish-01/lessons` and `build/polish-01/routes-1`.

The 78-image review included menu options, Help, character stories, credits,
Gallery, Marie 300%, Arcade, multiplayer and replay screens. The images and
their hashes are indexed in `build/polish-01/visual-audit/inventory.json`.
It exposed English and stale keyboard instructions in localized Settings,
plus a pause capture on the first white frame of Showtime. The second pass
checks both again. A still image cannot settle animation timing or audio.

## Temporary paths and remaining exceptions

The temporary Arcade loss hint and Fukua result loop have been removed.
The project still needs its TCP transport until another Steam-free path
passes connection, spectator and rollback checks. The frontend's backdrop
uses an installed asset that includes `placeholder` in its original file
name. The blank Story frame and Japanese whitespace cases preserve authored
spacing. Removing these by searching for a word would lose content.
Steam-specific account, achievement and leaderboard services are excluded
from the project checklist. Platform, hardware and live-network testing
remain open.

## Menu and team follow-up

The menu now prioritizes exit confirmation and unavailable actions ahead of
a pending progress warning. Cancel shows the warning again without discarding
the pending record. The main footer reflects remapped accept and cancel keys.
The earlier News shortcut had no action behind it and has been removed from
the footer. Tests exercise all nine header positions, five submenu entry
points, cursor wrap, cancellation and the failed-save path.

Reserve health, portrait and ammunition rows now share the post-tag order
and promote a living teammate over a defeated reserve. The HUD cache includes
the order even if both reserves have equal health. The displayed order leaves
the simulation's roster order untouched. See 0063DDE0 and the caller of
0063D990. `hud-moves` checks mirrored three-member teams and shorter lineups.
