# Local check 15

The [desktop build](checkpoints/polish-15.json) passed 184 Windows
tests and 18 additional checks on data01. It launched and closed on
each layout in a separate profile. Play Latest points to the verified
executable. The previous executable and metadata are preserved.
All 34 local archives still match Steam build 26588330.

## Paired playthroughs

All 129 Story and 26 Challenge encounter starts matched the supplied
executable on both layouts. The remaining runs compare this project
to its previous build and between layouts.

Per layout, the keyboard runner won 129 Story fights with 57 retries
and two timeout victories in 755,895 updates. It reached 1,152 credit
pages and eight epilogues. The 18 traces matched across layouts.
Only Umbrella changed from [check 14](polish-14.md). On her fourth
attempt at node 9, Beowulf caught her during a stagger. The first
change was at update 2,799 of that fight. Disabling only the stagger
capture reproduced the prior Story trace (local file `build/polish-15/isolated2/story.json`)
byte for byte.

All 216 CPU traces also matched across layouts. There were 191 KOs
and 25 timeouts in 1,627,981 ticks per layout. In the 13 changed
cases (local file `build/polish-15/isolated2/cpu.json`), disabling only the
Wulf Shoot correction reproduced six prior traces and disabling
only Empower reproduced another six. In the case named
`blackdahlia-3-0`, both moves occurred. Each single change produced
a different match. Switching off both restored the old trace.
The isolated test switches are absent from the desktop executable.

## Arcade and Survival

A keyboard runner (local file `build/polish-14/arcade-play/findings.md`) selected
Sleepwalk from Single Player and chose three Filias. It followed the
opponent and pressed heavy kick every seven playable ticks. The four
runs used check 14 source and libraries (local file `build/polish-14/arcade-play/summary.json`).
The runner skipped the title and logged sound requests silently.
Each game drew its own opponents.

| Layout | Mode | Wins | KO | Timeout | Action ticks |
| --- | --- | ---: | ---: | ---: | ---: |
| data01 | Arcade | 9 | 8 | 1 | 48,246 |
| data02 | Arcade | 9 | 9 | 0 | 33,147 |
| data01 | Survival | 18 | 13 | 5 | 119,816 |
| data02 | Survival | 18 | 18 | 0 | 75,296 |

All four runs knocked out Boss Marie and wrote the first ArcadeFilia
award then. Both Arcade runs finished 64 pages of credits and requested
menu music once. Both Survival runs started the second loop and left
via Pause. All 36 health transfers passed. In data01, the lead finished
fight 15 at 720 HP and entered fight 16 at 9,245. The input logs and
phase changes agree on all 216 announcements during the finished fights
and four during the two new encounters. Other parties, settings,
hardware and comparisons to the original remain open.

## Leaving a run

An Arcade loss (local file `build/polish-14/audio/giveup.md`) showed how a
single press of Escape could abandon a run without showing Give Up.
When a pad sent Left and Confirm during the same update, the game
opened the prompt, changed No to Yes and accepted it before drawing
it. After an intentional exit a second Confirm could start a new run
and request the menu and selection tracks together. Survival also
reopened after a loss.

The new input handling holds the default No until a fresh press and
leaves the player on the menu after a confirmed exit. The recorded
inputs (local file `build/polish-14/audio/giveup-verification.json`) exercise
real losses. The [Arcade test](../tests/arcade_moves_test.cpp) also
covers held buttons, cancellation and remapping.

## Challenge damage

The reserve checks (local file `build/polish-14/challenge-play/assist/evidence.json`)
found that an attack blocked by the Challenge rules could still hurt
a reserve. Now a forbidden attack leaves Squigly's opponent at 17,875
HP in Challenge 10 while preserving hitstop and the hit reaction. A
permitted normal after two previous hits deals 1,013. In Challenge 21
the early legal hit still deals 2,228 and the later forbidden hit
no longer deals 1,485.

Filtering reserves exposed a different issue with projectiles. A shot
can have different tags from the move that created it. The
projectile checks (local file `build/polish-14/challenge-play/projectile/evidence.json`)
now preserve the firing move for a direct child and check the tag
when the projectile flag is set. The first corrected strike deals 350
in Challenge 20 and 750 in Challenge 8. The same normal attacks stayed
blocked. These checks cover direct children. Indirect spawns and
reflections still need separate comparisons.

## First trials

Eleven more keyboard paths (local file `build/polish-14/trial-play/complete.json`)
credited 53 steps over 7,132 updates per layout. All eleven reloaded.
Beowulf's Wulf Shoot after a stagger and Black Dahlia's Empower on a
clean hit had stalled after three steps each. The combat checks (local file `build/polish-14/trial-play/audit.md`)
exercise both players and both facings outside the trials. Ordinary
hitstun still blocks Wulf Shoot. A blocked Empower stays a block.
All eight positive controls failed before the fixes and passed
afterward. All 16 negative controls stayed protected on both layouts.

The combined Windows run (local file `build/polish-15/focus.xml`) saved 45
lessons and trials with 340 steps. This includes every first trial
and the first 27 tutorials. After the projectile and Story edits the same
45 completions and 340 steps passed again on both layouts. All 116
menu entries also loaded and ran for 120 updates each. The [coverage
table](lesson-coverage.md) distinguishes the two checks.

## Story dialogue

The previous panel ignored speaker direction, the cinematic layout
and the stored font. A first survey (local file `build/polish-15/scene/audit.cpp`)
counted the glyphs in each installed label and compared them with
the full line. Drawing straight into the one-line cinematic label and
the standard panel without adjusting the text would omit part of 79
English captions. There were 176 such lines in Japanese. The new
[layout](../src/story_dialogue.hpp) measures the full caption, reserves
space for the arrow and fits multi-line subtitles above the screen edge.
It uses the original dialogue frames, font pages, header and arrow
animations. The existing UI reader replaces the separate Hungern
font parser. Ordinary and Japanese glyphs use the same texture scaling
as Credits. A small supplementary page uses system fonts for letters
absent from the supplied fonts.

The German dictionary leaves both short knocks at the start of
Marie's fourth flashback blank. This advanced the script past the
two captions. The local German wording follows the longer third
knock in the same scene. This is a local correction to missing text.
The source archives are unchanged.

## Settings from the main menu

A keyboard confirm and a pad confirm in one update changed the master
volume from 100 to zero on entry and wrote it to disk. Voice Settings
changed the opponent's language preference and played a selection cue.
Video Settings advanced from 1280 × 720 to 1600 × 900 in the draft.
Escape and confirmation could reopen all three panels. A key repeat
after focus loss still previewed and saved an announcer change even
though the keyboard input bank had rejected that press.

The settings checks (local file `build/polish-15/device/findings.md`) now leave
all three first rows alone, preserve a legitimate held direction and
ignore a repeat without a new press after losing focus. With a saved
Q binding and overlapping pad confirm, a visible announcer row now
previews and saves once. The [test](../tests/settings_moves_test.cpp)
uses synthetic events in the order used by the window. The in-game
pause menu has its own input handling and needs a separate fix.

## Story frames

Open the local viewer (local file `build/polish-15/review.html`) to compare 28
scenes in seven languages. The images use the same line and nine updates
of playback. The earlier image set (local file `build/polish-15/previous/frames.json`)
was captured from a copy of check 14. The two empty German lines have
no earlier images.

The [layout sweep](../tests/story_dialogue.inc) uses the selected
language and visits 3,707 captions per language per layout. It checks
that all 844 cinematic captions and the remaining 2,863 regular captions
have the expected number of glyphs. It also checks atlas pages, missing
characters, clipping, arrow overlap, correct header placement, the three
unnamed lines and both German repairs. It advances encounters and credits
by hand. Each layout has 25,949 caption checks. The sampled screenshots
cover 196 of those checks.

In Marie's third fight introduction, the script kept the shadow folder
when it requested Peacock's neutral expression again. The requested
filename exists only in the Peacock folder and appears in the same
scene before the shadow. The local fix uses that portrait when the
specified path is missing. Both the restored portrait and the next
speaker change are in the viewer. This choice is inferred. The disabled
second shot in Black Dahlia's opening has no matching image.

189 pairs (local file `build/polish-15/render2/frames.json`) matched exactly.
Filia's second line differed in all seven languages. The largest
channel difference was eight levels out of 255. Swapping only
`intro04c.dxt1.dds` in a private renderer reproduced the other
layout's frame byte for byte in both directions. Changing either of
the two other differing textures left the frame unchanged. The
texture probes (local file `build/polish-15/render2/substitutions.json`)
loaded the alternate image in memory and left the archives intact.

The first pass also found ten differing pixels on the German key
hint. After explicitly selecting grayscale antialiasing this pair
matched. Supplemental characters have the same setting to avoid
colored edges on transparent backgrounds. Actual font appearance
depends on the system. The test checks for the presence of a glyph
and a loaded page. It cannot guarantee system font coverage on
other machines.

To repeat the visual tests, run the following in separate working
directories for the two data layouts. Use an absolute path to the
executable and the data directory. The images appear under
`build/story-all/preview` relative to each working directory.

```powershell
$root = (Get-Location).Path
& "$root/build/roster-current-release/story_roster-moves-test.exe" "$root/runtime/data02" --dialogue
```
