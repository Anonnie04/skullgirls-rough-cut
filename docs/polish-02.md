# Whole-game checks after Local check 01

This working tree builds on the [first Windows pass](polish-01.md). The
[checklist](../COMPLETION_CHECKLIST.md#current-verification-pass) separates
focused checks from release acceptance. Evidence below lives under
`build/polish-02` unless another directory is named.

[Local check 02](checkpoints/polish-02.json) passed 181/181 Windows tests
and 15 additional checks on data01. The first invocation of the extra stage
check was given a directory. Passing the required `stages.gfs` file fixed
the invocation. The archived application, test binaries and source changes
are in `verified-win`.

[Local check 03](checkpoints/polish-03.json) is the current desktop build.
The sole changes since check 02 are the Cairo adapter, its regression test
and the Linux test launcher. Changing the adapter affects the shared build
identifier on both platforms. The resulting Windows application passed the
entire 181-test suite again. The receipt and archive recheck are in
`build/polish-03`. The 97-frame review reflects the second pass.

## Story and sound

Two failing checks in `exit-before.log` counted each track request. A Gallery
movie returned via main-menu music before restoring the Gallery selection.
Leaving Story during credits requested menu music twice. The return path now
starts only the destination track. The Gallery test checks natural completion,
early exit, and then leaving Gallery itself. It opens 930 full-size images,
147 thumbnail pages and 88 audio assets. These are loader and event tests.
They cannot establish speaker output quality.

Ten character routes end with credits. Annie, Black Dahlia, Eliza, Fukua,
Marie, Robo-Fortune, Squigly and Umbrella each have one more scene. Both local
data sets agree. The route reader at 005C5830 treats Complete as a delimiter.
The credits and scene cleanup paths return through 005950D0. The handler at
00651AC0 restores the prior menu state. This is static evidence from the
supplied program. The exact fade duration remains unchecked.

The extra confirmation screen and the obsolete page renderer have been
retired. The host keeps the ending scene when present, then releases the
route without another key. The shared frontend update also fixes a missing
credits update in the Linux loop. `exit-after.log` records six passing Windows
tests including the 18 rendered routes. Linux execution remains open.

## Controls and presentation

- Settings and Voice show the configured keyboard shortcuts. Settings,
  Voice and the main menu use the installed action labels. Spanish labels,
  the remapped LP key, and the restart reminder passed. The prompt now
  clears after restarting with the chosen language.
- Story gives an assigned action priority over the desktop Space shortcut.
  Both cancel actions can leave the roster. Lesson explanations honor the
  current bindings, with separate keyboard and pad tests.
- The replay pause check captures Showtime and a later playfield. The latter
  must retain color variation below the overlay and keep its simulation frame
  and state checksum over 60 presentation updates.
- The Challenge selector reads the shipped scene, labels and both columns
  of conditions. The selected row and input timing have focused Windows tests.
  Isolated renders covered seven languages on both layouts. The panel's
  decorative comments use independent randomness. Failed status is session
  state and saved victories remain authoritative.

### Character selection and audio

The six attack buttons all select colors on the grid. The generic menu handler
played a second cue for four of them, including the Back sound for MP and MK.
The first failing check is in `select-before.log`. The corrected fixture in
`color-fixed-test.log` checks both players and keeps the cancel cue inside
the palette panel. Stage confirmation with Enter now plays the same cue
as the accept keys. An already confirmed stage ignores further accept sounds.

Immediate Arcade load also destroyed the selection announcement. Each player
now has a separate announcement and fighter quote, replaced on reselection.
Normal match announcements continue to stop at the end of a fight. The
Windows audio test inspected processed samples while muted. The isolated
`ui-audio` checks exercised each of the seven voice banks, covering 252
character calls and 77 match and pause sounds per layout.

The selector, results and lobby assist checks cover remapped controls,
the second keyboard's direction repeats, unavailable movement bindings
and text input in chat. The lobby editor uses the local player's controls
regardless of seat. These are simulated inputs.

A separate smoke test muted the XAudio2 mastering voice before running the
existing audio checks. It processed 45,600 source frames on data02 and
46,080 on data01. Both runs covered 34 English and Japanese character banks,
Story dialogue, PCM and ADPCM, layers, loop queues, forwarding and pause /
resume. The two logs are in `ui-audio/full-muted-data*.log`. Muting applies
only to the diagnostic process. These checks do not replace listening.

### Main menu

The supplied Main.gbs uses text on the right and header art for the active
item. The old host reused full-size header art for all nine items. The new
column uses the supplied label positions and font. Eleven paired renders
matched across data sets. All seven installed heading languages fit the
narrowest row spacing. The French check left zero clear rows between the
closest visible pixel bounds. English and Spanish have integrated tests.

The local visual review is at `build/polish-02/review/index.html`. Its 97
captures include separate route-test and isolated-renderer samples. The
companion `frames.json` records each original test path and SHA-256.

## Native component checks

All 17 emulated comparisons passed, covering 96,161 checks. The
`input-reference/summary.json` breakdown has 12,321 replay checks and
55,504 input, remapping and Tournament checks. The dedicated input probe
was compiled from the unchanged standalone fixture. The other ten used
first-pass binaries. The six checks in `mode-reference/summary.json` used
the first-pass probes and the supplied executable. They cover 1,148 credits
checks, 7,480 progress records, 4,650 menu checks, 576 Gallery routes,
4,042 Gallery controls and 10,440 catalog comparisons. All consumed Gallery
inputs matched across both data sets. The scripts isolate routines and
supply fixtures. They do not drive a live Steam session.

## Stages

The scene loader uses the mesh shape to match all 38 roster rules across
seven stages, with both sides' reserves and the current Story node taken
into account. Black Dahlia's extra background character markers apply only
on the node that specifies them.

The two Rooftops variants, Medici and Training now use animated scenery
when their assets load and the player has enabled it. The flat setting and
fallback remain available. The Medici elevator reaches idle after 7,200
ticks. The train has independent car and passing-train clips triggered by
scripted events and included in saved presentation state. Isolated GPU and
software checks are under `build/polish-01/boardwalk-audit`. Dynamic lights,
camera movement and nonscripted hits need further checks.

## CPU test independence

Each independent test now starts with a fresh stage clock and entity
counter. Round resets in live play are unchanged. The corrected fixture in
`build/polish-01/cpu/order-audit` ran 216 matches on four workers with 191
KOs, 25 timeouts, 1,630,385 simulation ticks and 19,440 rollback ticks. All
20 selected alternative orders matched both the totals and full telemetry.
The historical six-worker run differed in 30 traces, including 18 with
unchanged totals. The old totals are unsuitable as an order-independent
reference.

The integrated Local check 02 CPU runner repeated all 216 matches on data01
with three workers. Every complete CSV and each result matched the corrected
four-worker run on data02. The comparison is in `cpu/compare.json`.

## Multiplayer

The first verified Windows binaries passed 18 loopback invocations, including
60 host and lobby subtests, full late-spectator catch-up and TLS rematches.
Three 1,000-frame battle tests passed. Separate model peers on loopback
converged after 84 omitted messages, 18 duplicates, 24 holds of 40 ms and
440 rollbacks. All 18 reconnects while a spectator remained connected
discarded stale packets. The inputs, executable hashes and logs are indexed
by `network/verified-summary.json` and `network/report.json`. This did not
exercise public internet, mixed platforms or a deployed lobby service.

## Linux rendering and test setup

The Cairo adapter ignored the request to reflect the edge of a texture.
When a panel was scaled, the bilinear filter included transparent samples
from beyond the image. The new test checks both opaque edges and verifies
that a second, unwrapped draw retains the default behavior. The original
adapter failed and the updated one passed. These two executions used the
full platform test and MSYS2 MinGW with Cairo 1.18.6 on Windows.
`cairo/verification.json` identifies the source, preinclude and DLL.

On Linux, `scripts/test-linux-assets.sh --whole-game` builds all configured
targets, runs the full suite and then checks all Story encounters and lesson
starts. A data directory can follow the flag. The earlier focused invocation
is preserved. Only the shell syntax and command routing were tested here.
A native Linux run with installed assets and real controllers remains open.

## Repeating the extended route checks

Run the normal configured CTest suite first. Use a fresh output directory
per data set. The following PowerShell example assumes an existing Windows
Release build and the local reference dependencies.

```powershell
python -B scripts/check-mode-routes.py --build build/roster-current-release --data runtime/data02 --exe "C:/path/to/Skullgirls/SkullGirls.exe" --module-dir output/native-compare-deps --out build/route-check-data02
```

Repeat with data01 and a separate output directory. The script checks the
original opening states for all 26 Challenges and 129 Story encounters. It
also verifies the ordered list of 44 tutorials and 72 trials and the first
120 ticks of each. Playing through every objective is a separate task.
