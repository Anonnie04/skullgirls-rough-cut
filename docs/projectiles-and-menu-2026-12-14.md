# Menu rendering and projectile checks, 14 December 2026

These checks use the local Windows x64 Release build and the installed
data02 archives. The comparison executable has SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Only offline tests were run. The installed executable and saves are separate
from the reconstruction.

The Preview 8 source passed all 121 Windows x64 Release tests in
238.67 seconds. All 12 comparison groups passed on 48 fresh traces.
The test run supplied 46 traces and the runner collected the other
two directly. The silent data check passed. The local Release build,
runtime and checkpoint had SHA-256
`4b2819119ede2b975af441f5fd3aee21e6b533c3feafeec9ad5b9363c8f59f8c`.
The installers are built separately on GitHub.

All 118 Windows Release tests and all 12 original comparison groups
passed with the projectile counter and cancel changes on 45 fresh
traces. The combined run took 43 traces from the 118 Windows tests
and ran the two other commands separately. The silent data check passed.
The Release build, runtime and checkpoint had SHA-256
`dcd7922c35b50b6ecf7fd8293df56b91be16c23d2226deacd09bfd007aad2484`.

All 115 Windows Release tests and all 12 original comparison groups
passed with the Gregor and Robo-Fortune fixes on 42 fresh traces.
The silent data check passed. The Release build, runtime and checkpoint
had SHA-256 `d2b64b6672e1948c4304b468e8b19e7c418b6025bacb3ab33078fab3cf275ff9`.

All 114 Windows Release tests and 12 original comparison groups passed
for the set tear and projectile ownership changes on 41 fresh traces.
The silent data check passed. The Release build, runtime and checkpoint
had SHA-256 `1dcd5e9883386f8b7b58364dc1af6dafced998407c46052ea901369f3c08ad07`.

All 112 Windows Release tests passed with the armor, interruption and
Gregor trade fixes. The 12 original comparison groups passed with 39
fresh traces. The runtime passed the silent data check. The Release
build, portable copy and local checkpoint had SHA-256
`5a8b7973875be50b80ef279a7a13e890693ac8d67d2c05f13ff1ac39a74798b9`.

All 110 Windows Release tests passed after the fixes to Dahlia’s trade,
Beowulf’s launcher, Big Band’s five-bar move and Marie’s Dust Bunny.
The 12 original comparison groups passed with 36 fresh traces.
The portable copy passed the silent data check. The release, portable
copy and local checkpoint had SHA-256
`7a9d3b997191cf48ae75852d72c0aa54fb88c35f52e38b8fc4dbc0546bac342b`.
The armor and Dust Bunny kick comparisons below were separate focused runs.

All 105 Windows Release tests passed with Valentine’s revival and counter
changes. All 12 original comparison groups passed with 31 fresh traces.
The portable build passed the silent data check. The release, runtime
copy and checkpoint had SHA-256
`e5b1251a5211e08251eb87fadf9e29581583bc4f23ef860a588b80b5bf8fce27`.

All 104 Windows Release tests passed with circular inputs and Fukua’s
throw. The first comparison passed 11 of 12 groups on 30 traces. The
camera used the same emulator memory as the flat-floor test and cleared
the stage geometry. Replaying the whole movement group with an isolated
camera matched every sample. The runtime, build and saved checkpoint
had SHA-256 `3df9f7f28e3cbfad3e4a398be4425d5f554c32a2de8fec11255f1b348ae5f304`.

All 102 Windows Release tests passed after the repeat input fixes and
the two-player selector walkthrough. All 12 original comparisons passed
with 28 fresh traces. The executable, runtime copy and checkpoint had
SHA-256 `6f345774fdc525331f8077a26c74b99e74a56e355132a8054f75df52929a5236`. The
portable executable passed the silent data check.

All 101 Windows Release tests passed with GPU character select and the
corrected projectile camera edges. All 12 comparison groups passed with
27 fresh traces. The tested executable and saved checkpoint had SHA-256
`d65a5bd02f8cf9fc4d1c671d6cc1051a68dd5e8db6cf0a4549400f69c1f113f9`.

All 100 Windows Release tests passed after the George and reaction fixes.
All 12 original comparison groups passed with 26 new traces. The tested
executable, runtime copy and local checkpoint had SHA-256
`414b24dff0f4a3d701bb1c0920b687deabcf3051ed0f2e1b4d2b5a0f6101587f`.

The intervening stage height and tear build passed 98 of 99 tests and
11 of 12 comparisons. A Napalm Shot clash check expected tick 35. With
the medium shot's corrected floor crossing the first overlap is tick 36.
The original collision routine accepted that contact at the same coordinates.

The first air attack landing build passed all 12 comparison groups and
95 of 97 Windows Release tests. It exposed a zero-height assumption in
Cerebella's test and a stuck recovery on Double's light Hornet Bomber.
That intermediate build had SHA-256
`f0f7602263883d758f33cf7049835dc19b8f171ad1305cee0f4dca541799663a`.

All 96 Windows Release tests passed after the landing input update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`4fc5173714e8e4539792e8f664d812c374652cffffbb5d3124e4c7ceca45c09e`.

All 95 Windows Release tests passed after the team super update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`e983f8d5cbe47c46d10066481c2da20c7c7ea7b073d3dc107ca0f42f17cf6d46`.

All 94 Windows Release tests passed after the charge timing update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`9f8ccd18bc0df3ebc242f676e04f2d411cc5ab62e02c6b2d755531c5240f8e19`.

All 93 Windows Release tests passed after the bubble update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`1f45e73e64edfee526515998b563c1785bef4d98c72a5a147a4d0d7586c1cd93`.

All 91 Windows Release tests passed after the Lenny update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`caf9f2a64912ea8072b8407fa30be1709a60c9936f5590c1104b0af80bb74235`.

All 90 Windows Release tests passed after the cancel priority update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`01cc8144404e41f636b00a06dca27abba90e9534bc698b9431a9a7a1aeb1825b`.

All 89 Windows Release tests passed after the corner recoil update.
The tested executable and `runtime/skullgirls-main-menu.exe` had SHA-256
`ecc61d66a952142dc74f1b057f8a83fb907f97a753d91208f403a73fd9242c9d`.

The Windows pushblock build passed 87 of 88 tests on the first run.
Cerebella's old test expected the visible pose before processing the
immediate entry. The revised test passed separately with checks for the
setup, the first visible frame and the 25th tick. The pushblock build
had SHA-256
`ef894c26c192fcb57ee4389d0816bdd34a2dba49e3b6d7a73ad88873094d62fc`.
The follow-up guard build passed all 87 tests with SHA-256
`e7412a1edb789706f8db689a9cc141ed71571b09a9639d099aedbad60dc32b0c`.
The air guard build passed all 86 tests with SHA-256
`5080bf8986c282f388e83dddbbabf1474ae1917025d78bc246f9e57502eaef0b`.
The interception build passed all 84 tests with SHA-256
`4e99f45597e41d86828d81630d323fb8a62a2f687046692869054b1474424083`.
The Big Band parry build passed all 83 tests with SHA-256
`1edbdbf78c007fe6deacc4452f1a269f9905f111e0d8900ed0e423940bacc972`.
The reserve attack and trade cancel build passed all 82 tests with SHA-256
`ea8de1e2db18e0a4377d21a7b8765db163b05b10ea9796b155afa5fdf92d1b58`.
The life rounding build passed all 81 tests with SHA-256
`a358ee43b5abeafcbb2a19147ae4fb026e43d14d5d033a0cedb941166840b3a`.
The preceding projectile clash build passed all 81 tests with SHA-256
`6eae75b6a942c6c8e4d6824af213eb6d24a796da21e8e4e0f4cf7da6d94a540b`.
The earlier counter and reserve build passed all 81 tests with SHA-256
`6c8b9b954bca8ef74de02d19b7a4149b267b7149fb45c7ed8385fae86c44688e`.
The earlier Ringlet build passed all 79 tests with SHA-256
`392b2d4deea71dba954ceb426a9a7720f9fca8181d80b363862c4a763cba8953`.
The preceding point strike build passed all 78 tests with SHA-256
`3b2dca00c6b42ed7ed1a4645cb410b7153858c8190fe49da3ac8c94786a3f33f`.
The preceding projectile and assist build passed all 77 tests with SHA-256
`3415085baf226f3145770513f13b253c12afe12d3d163a9b475b68e837956421`.
The preceding combo damage build passed all 76 tests with SHA-256
`37667983dd7bfc843511739ecf9a2d5b96c1181d1983e80784ae4a97cc89fb26`.
The preceding deflection and beam target build passed all 75 tests with SHA-256
`9343f825e7020c8595fd2bb7a7e63e8ed3d995499ed8ce6af60391cd43fa1230`.
The preceding protection build passed all 75 tests with SHA-256
`e1208e70131244848807bb74e538d2202f8d6ffd2a8eab3cbb91cb3673469cba`.
The preceding clash build passed all 75 tests with SHA-256
`da40183c249497705b2e3b6760bc5acd8a533a0cd48b8c124f12405295de25d7`.
The preceding meter build passed all 75 tests with SHA-256
`0028aed91c867a3bc792cda9f94ddb5a9a69c4aa801f279309a922cca2837079`.
The preceding projectile facing build passed all 74 tests with SHA-256
`255542a3e4f2beb9c90d05c019e8737c080a50ac7580c0f56d4af2ae368dc859`.
The earlier input buffer build passed all 74 tests with SHA-256
`1371f12a623ab6c6d3953091cd96973eac670c51d15d8ea658af02b697990155`.
The two newly registered tests cover cancel timing and Umbrella's crossing
attack. The 72-test build after the camera correction had SHA-256
`ee71710b24d7987a3b49126444d07c96e92ad2aea166ef1c7bec29473487de2a`.
The [previous 71-test run](combat-runtime-2026-12-14.md) predates the
Windows menu rendering test.

## Repeating the comparisons

Run [compare-combat.py](../scripts/compare-combat.py) from the project
root after building the Release tests. This example uses the local
installation and the Python environment with pefile and Unicorn.

```powershell
python -B scripts/compare-combat.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --bin build/parity-release --data runtime/data02 --module-dir output/native-compare-deps --output build/parity-combat --jobs 3
```

To include the full Windows test suite and reuse the matching trace
output from that run, point the data argument at the same directory as
the registered Release tests.

```powershell
python -B scripts/compare-combat.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --bin build/parity-release --data ../steamapps/common/Skullgirls/data02 --module-dir output/native-compare-deps --output build/parity-combat --jobs 3 --ctest-release build/parity-release
```

Each run makes a fresh report directory. The first run on the reserve
attack build collected eight traces and passed all 12 comparisons.
`summary.json` records the original and test executable hashes, the
character archive hash and each comparison report. The program fails
if an input binary or that archive changes during the run. The installed
and local copies of `characters-foits.gfs` both had SHA-256
`2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20`.
These comparisons run selected original routines on recorded inputs.
They leave full match sequencing and live frame pacing open.

## Main menu and match start

The old main menu spent 75 ms on the CPU painting a typical frame. The
presenter was already using Direct3D. It now retains the background, moving
film, title art, selection graphics and match-start tiles on that device.
The current static text layer is reusable until the selection, language,
prompt or choices change. Sliding rows and dynamic settings still use an
overlay. Software drawing remains available.

Median milliseconds to draw and wait for GPU completion at 1280 × 720,
after ten warm-up frames on this PC, with no window or VSync, were

| Sequence | Frames | Before | After |
| --- | ---: | ---: | ---: |
| Title | 100 | 70.93 | 1.57 |
| Main menu | 100 | 76.43 | 1.55 |
| Scrolling | 100 | 97.03 | 1.89 |
| Submenu | 100 | 75.63 | 1.77 |
| Intro | 130 | 33.51 | 3.49 |
| Round | 85 | 32.86 | 6.33 |
| Showtime | 89 | 12.77 | 6.76 |
| Action | 89 | 16.68 | 3.75 |

The final timings above include concurrent work on this machine. Four
match-start frames exceeded 16.67 ms. These numbers exclude loading,
game simulation, desktop presentation and input latency. The benchmark
draws just the graphics under test. It cannot establish a live frame rate.

Repeating the Release benchmark after the build finished gave 0.50 ms
median and 1.12 ms at the 95th percentile for the main menu. The intro
measured 0.83 and 1.98 ms respectively. Across 16 comparison frames the
mean per-channel RGB differences ranged from 0.46 to 1.47 on a 0–255 scale.

The [Windows regression](../tests/menu_render_moves_test.cpp) checks two
fixed times per sequence, compares sampled RGB values with the software
renderer and checks for unexpected GPU readbacks. Bilinear filtering
and alpha rounding differ between the two renderers. To repeat it and
the optional timing run from the repository root, use

```powershell
build/selector-release/menu_render-moves-test.exe runtime/data02
build/selector-release/menu_render-moves-test.exe runtime/data02 --benchmark
```

## Character and stage select

The previous path submitted the background to the GPU, ended the batch
and rendered the entire selection screen on the CPU. The same batch now
includes the grid, portraits, pedestal sprites, animation frames, labels,
nameplates, palette panels, cursor, stage preview and controls. Mirrored
and rotated art retains the original transforms. Text uses small cached
bitmaps. Changing language clears those labels. Idle poses use cached
palette lookups and keep up to 96 recently used frames with their textures.
Software rendering remains available.

The Windows Release build in `build/selector-release` and the portable
runtime executable both had SHA-256
`d65a5bd02f8cf9fc4d1c671d6cc1051a68dd5e8db6cf0a4549400f69c1f113f9`.
The silent data check succeeded. The renderer test passed all 30 comparison
frames. Fourteen covered these screens, including the Random tile and the
second player. The largest mean absolute per-channel error in a selector
frame was 2.86 on a 0–255 scale. The new checks reject a CPU overlay or
GPU readback during selection and require the textures to stay on the GPU.

A subsequent input test moved through all 19 cells on both sides, including
Random. Each of the 18 characters received a palette change. Both players
picked Filia and reached stage select with different colors. All 75 frames
used direct rendering. This checks the input handler without OS event
dispatch, audio or a visible window.

The paired run used the same 1280 × 720 offscreen target and GPU completion
query for the old and new code. Both ran after ten warm-up frames per scene
with the compilers idle. Combat checks were still running. The cursor
sequence visits the whole grid and resets the idle timer at each change.
The palette sequence changes color every frame.

| Screen | Samples | Old median (ms) | New median (ms) | New 95th percentile (ms) |
| --- | ---: | ---: | ---: | ---: |
| Team size | 48 | 112.98 | 0.71 | 1.30 |
| One idle fighter | 72 | 133.86 | 0.95 | 1.91 |
| Moving cursor | 60 | 121.47 | 1.16 | 4.77 |
| Both teams | 72 | 153.31 | 1.37 | 2.99 |
| Palette change | 48 | 150.30 | 1.97 | 3.08 |
| Stage preview | 48 | 156.57 | 0.54 | 1.13 |
| Story selection | 48 | 102.07 | 0.66 | 1.36 |

The benchmark excludes window presentation, input polling, VSync, audio
and initial archive loading. Repeat with the renderer commands above.
Live pacing and Linux rendering remain open.

## Projectile boundaries

The [boundary comparison](../scripts/compare-projectile-bounds.py) runs
the original instructions from 0x49bc5c to 0x49bf24 and compares both
signed exit values with the live effect update. For each of 1,018 child
definitions across 18 characters, it checks both facings at the contact
thresholds and one unit to either side of them. All 48,864 pairs matched.
The camera limits are fixed in this comparison. It does not check how fast
the camera follows moving fighters or the special corner flags for point
characters. All 512 combinations of same-team or opposing-team contact
and the low four source and target flag bits also matched `FUN_0049e400`.

The same command now checks horizontal motion against `FUN_0049c840`.
It compares each fighter's final X and signed correction in slot 0x13
for both directions, both edges, four boundary modes, six offsets and
five velocities. All 8,640 pairs matched. The floor check is disabled
for these samples. The function tests integer box edges and adjusts the
proposed displacement, retaining the fractional part of the origin.

The menu's portrait zoom during supers previously leaked into these
measurements. Squigly's Battle Opera normalized X against the narrowed
view and moved from the targeted 1,150 to 1,439 as the portrait faded.
The projectile now uses gameplay bounds throughout that cut-in.

```powershell
python -B scripts/compare-projectile-bounds.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/damage-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-child-edges.json
```

## Parasoul

The original `FUN_0049a7f0` clears slot 0x96 before evaluating a record.
The stale value let the release condition fire on the first tick of an
unheld tear. Clearing it on every pass preserves the default countdown
and the distinct held-button path. `FUN_0049c840` tests ground contact
using the Y position plus the offset in 0x8e. The tear lands at Y = 30
and its Land record subtracts 30. Testing at zero buried it below the floor.

| Kick | Ground launch velocity X, Y | Air launch velocity X, Y |
| --- | ---: | ---: |
| Light | 9, 13 | 5, −17 |
| Medium | 13, 39 | 13, −7 |
| Heavy | 30, 31 | 24, −3 |

The values come from the installed TearToss spawn records. X is relative
to facing. `FUN_004984b0` applies local X offsets according to facing.
The standing throw moves 29 units back during startup and ends 52 units
forward after recovery in open space. The previous left-facing recovery
went 52 units backward. The [Training test](../tests/parasoul_moves_test.cpp)
now checks a clash for simultaneous light shots. The previous tick 49
trade was an artifact of skipping projectile contacts.

## Tracking launches and Egret Charge

`0057f150` updates two centers. The view follows the higher tracked point
on a normal jump or launch. A tall fighter's box can lift the view further.
A carried target has a second point relative to the carrier. `00497000`
uses the specified sprite anchor, scale, facing and horizontal and vertical
weights. The carrier and target heights can then affect zoom. The other
center defines gameplay limits for normal movement and collisions.

The [camera comparison](../scripts/original_camera.py) starts from the
measured positions and carry poses, with the installed definition boxes
on a flat stage. It uses neutral camera flags. It runs the original per-tick
camera update, including easing from the previous native state. The 360
sequences cover all 18 defenders in both directions. They include launches,
single and paired jumps, walking apart and Egret Charge in both player
slots from midstage and near both walls.

The intermediate camera build passed 101 Windows Release tests and 11
of 12 comparison groups. Its right edge differed on 2,246 frames. For
example, the view centered at 2,080 returned 2,722.800048828125 in the
original and 2,722.7998046875 from adding the width to the rounded left
edge. The corrected view computes and shifts each edge in the original
order. The trace now samples the four values published to a child.

All 48,240 frame checks passed in the new Release test. From each of the
7,362 carried positions, `0049c840` predicted the caller's next X and
`0049bc5c` predicted the rider and captive exit codes. There were 194
small wall corrections through the slam. The original GrabLoop assignments
and link scans matched 4,986 screen ratios and decisions, including all
216 slams. The center-stage Filia fixture released on tick 105 at about
98% zoom. The caller moved one or two units before release. At the near
corner the rider could release without zooming. No timer forces the view
to finish expanding. Contact, grab pose and the full match clock remain
host inputs. Cut-ins, camera overrides and live display timing remain open.

## Napalm Toss flight

The [launch comparison](../scripts/original_toss.py) begins at the input
position and velocity. It runs the attack records before the release,
checks the launch variant, then follows the flying child until it spawns
a set tear. The original at 0049a320 adds the integer origin and the
truncated scaled offset separately. A separate fixture checks 192 offset
and scale combinations on Peacock's bullet and Parasoul's tear.

All 72 throws covered the six ground and air kick variants, both facings,
two starting positions and three release timings. The reference matched
2,664 owner frames and 1,740 tear samples. Of the 72, 28 reached the floor
and 16 set at the gameplay boundary. These checks use the host camera
center and do not establish camera tracking or input buffer parity.

A held standing medium toss to the right from 1,600 launches at 1,691.
Clipping the last step along both axes moves the floor contact from
2,367 to about 2,354.848. The set tear appears at 2,354. The original's
29-unit startup step back and 52-unit net advance are still present.

## Set tear ignition

The host had two handlers for Parasoul's set tears. The common
projectile handler supplied the contact to the tear's next script.
The other forced an ignition according to attack strength. That
second step bypassed the check for the flame on the attack and
misidentified hits from other tears. Removing it changed 60 of
140 trials. Forty-eight of those had ignited without a valid trigger.

The [practice test](../tests/parasoul_moves_test.cpp) uses a light kick
toss, an early release and two consecutive tosses. It follows each with
normal attacks, all three charged shots or light Quake. It checks both
player slots and directions. The two-tear expiry test produces a
400-damage explosion on tick 73 and a 600-damage chain on tick 84.
Both values describe the active hit records before damage scaling.
All 140 trials replayed from before the follow-up.

The [original evaluator](../scripts/original_ignition.py) uses the
observed initial set pose, clock, owner position, Quake signal and
contact identity. The original predicates select the ignition and the
record clock determines its timing. The focused run matched all 10,564
updates of 152 tears, including 76 explosions and four chain triggers.
These checks do not independently compute the initial overlaps.

## Peacock

The installed move table identifies the child entities as follows.

| Move family | Child indices to check |
| --- | --- |
| Jumping medium kick and teleport | 8 and 26 |
| Bang and follow-ups | 21–22 |
| George, kart and plane | 28–30 |
| Shadow, falling objects and secondary spike balls | 32, 33 and 39 |
| Argus Agony | 46–51 |
| Lenny | 52–53 |
| Goodfellas | 54–59, with the bomb at 57 |

The previous movement category could persist into Argus after idle,
causing the main beam to terminate immediately. Move 202 uses a
seven-pass immediate record. Each segment reads and advances the owner's
offset by 315. Move 204 decrements its 90-tick counter every tick and
emits one small shot per three ticks. The [Peacock regression](../tests/peacock_moves_test.cpp)
checks seven distinct beam segments, the main beam's five 300 base hits
and 750 base finisher, then 30 shots and cleanup. The [scaled total](#combo-damage)
for the main beam is 1,893. The smaller lasers can
miss depending on position. A full barrage does not imply 30 hits.

The kart and plane use the current camera edge plus a 50-unit outward
offset. The dropped item starts 50 above the visible top. In the tall
stage fixture its initial Y changed from 2,050 to 706, so it reaches
the target much earlier. A tap now lets the shadow finish growing and
respect the cancellation conditions in WaitAndGrow. A save during a
drop reproduces the child IDs, record positions and random state.

Jumping medium kick sends its child down by 10,000 units. The original
floor constraint applies to this displacement even with zero velocity.
Previously the host removed the child as offstage. It now reaches the
delayed 500-damage record. The Goodfellas bomb previously remained
in Loop because Peacock could not write flag 20. The throw follow-up
now signals the bomb, which plays Scared and Explode before cleanup.
Peacock's taunt also needs a writable variable at 0x63. The charged
item consumes it, drops the weight, and releases eight 200-damage balls
at seven-tick intervals. The actual number that land depends on contact.
The teleport test distinguishes the ordinary heavy version from the
punch variant with the 550-damage explosion.

Lenny's flag value 3 permits hits from the summoning team. His own hit
records consume the incoming damage and impulse to reduce the fuse and
choose travel direction. The regression covers a heavy punch, Bang,
an opposing Napalm Shot and an unassisted timer in both orientations.
The latter exploded at tick 489 in this fixture. Both nearby fighters lost
2,750 life. Moving Peacock out of range spared her. This does not cover
every assist, projectile clash, guard or team interaction.

## Projectiles after tags and assists

At `0049a412` the original copies the spawner’s owner and opponent
pointers to the new child and records the immediate spawner separately.
The old host redirected pending reads and cleanup writes to whoever
was on point. An item shadow that queried Filia’s missing flag 23
could remain after the item landed. Parasoul’s default value made the
same shadow disappear right at the tag. The loose projectiles also
cleared unrelated George flags on the incoming fighter.

The new state belongs to the fighter's team slot until the last child
finishes. A returning Peacock or Parasoul picks up the corresponding
flags for projectiles that are still running. The state follows the
reserve's current life and team meter. Rollback copies and hashes it.

`peacock-moves-test --owners` drives the following cases on both player
sides and in both directions. Each restores a snapshot taken after
the handoff, replays through cleanup and checks the final checksum.

| Cases | Handoff | What was checked |
| ---: | --- | --- |
| 84 | Item shadows | Three strengths, three tag timings to either Filia or Parasoul, and three assists per orientation. The shadow stays up through landing and disappears one tick after the item clears flag 23. |
| 28 | George | Walking, kart and plane shots survive tags and assist exits. A return tag restores the walking bomb lock. The shots release only their own flags and give the team meter on contact. |
| 24 | Set tears | Three tear routes with and without a flag 17 change on the incoming Peacock. The tear explodes on the same tick in each pair. |

The MP item tag starts the regular tag transition directly because the
button is already held. The other tags and assists use button chords.
Some tests deliberately set the incoming fighter’s same-numbered flag
to distinguish the two owners. The native comparison runs the owner
link initialization, the George release variants, the common item end
write and shadow destruction predicate, or the tear's Quake condition
on the recorded handoff states. It does not simulate the whole team
change in the original. Persistent companions and other reentry
resources need independent checks.

## Projectile motion and defender state

The `movement-flights` test runs Bang, walking George, the kart, the plane
and all three Napalm Shot strengths at four starting positions in both
directions. [original_flights.py](../scripts/original_flights.py) takes
the observed emission, scale, camera edges and target position. It runs
the original record changes, position deltas, gravity and floor routines
through first impact or exit. All 2,502 samples matched across 56 paths.
The host reported 50 contacts. Six medium shots bounced over the target.
This does not independently time a full match or compare cosmetic choices.

On flat ground `0049c840` clips a downward step while keeping the scripted
velocity. Clearing it changed George's later motion. The landing sample
now keeps −20.25 and the kart still has −22.75 on tick 12 while advancing
19 units per tick at ground level.

The second check starts Bang and light George directly against all 18
defenders in both player slots and both directions. It varies the delay
by 0, 7, 14, 17, 18 and 24 ticks after hit or block. Some defenders
previously exposed idle move categories while frozen or in hitstun.
The host now supplies the current hit, guard or recovery record to the
child. The original category queries at `00491b40` and `0069dc70` and
the launch script agreed on 288 high launches (Y 101, velocity 12.25)
and 576 low launches (Y 93, velocity 4.25) after the first step. This
exercises the reaction branch independently of legal cancel windows.

## Lenny and his own team

The old self-hit path chose the launch direction from the bomb's
location. It skipped the protection test, the recoverable-life and
meter scripts, and sent pushblock recoil to the other team. A block now
uses the opposing point for direction. A hit faces Peacock away from
the child's facing. The same-team check in the descriptor reverses the
local horizontal impulse. The original retains the launcher as the
recipient of the shove at 0049ff80.

The [regression](../tests/peacock_moves_test.cpp) saves a live Boom from
Peacock move 207. It checks both player slots, both opponent directions,
both bomb facings, positions on either side of Peacock, ground and air,
three control choices and three protection masks. The original contact
and reaction checks agreed on 288 cases, including 96 protected cases,
64 blocks and 128 hits. The contact comparison uses overlapping test
boxes. The reaction comparison runs the original guard input check,
damage and meter scripts, life settlement and first pushblock step.

| Outcome | Life from 10,000 | Recoverable life | Meter from 80 | Freeze | Stun |
| --- | ---: | ---: | ---: | ---: | ---: |
| Protected | 10,000 | 10,000 | 80 | 0 | 0 |
| Block | 9,400 | 9,400 | 81.125 | 16 | 27 |
| Hit | 7,250 | 8,166 | 81.5 | 16 | 24 |

A hit launches Peacock upward at 60. The horizontal speed is 20 on hit
and grounded block, and 7 on air block. The first pushblock step moves
her 34 units toward the opponent. The opponent stays in place, with
unchanged meter and no damage credit. Tags and simultaneous hits involving
reserves need separate checks.

The first combined run passed the contact checks but the emulator
overran the guard check when switching from repeat to fresh contacts.
The [guard harness](../scripts/original_guard.py) now clears the timer
on fresh guards and uses the same ending address for both paths. The
repeat run passed all 12 groups with 17 newly generated traces.

```powershell
build/parity-release/peacock-moves-test.exe runtime/data02 --lenny | Set-Content -Encoding utf8 build/lenny.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --lenny-trace build/lenny.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --lenny-trace build/lenny.trace
```

## Bobblin' Bubble and Bubble Jump

The old Bobblin' Bubble test stopped at spawn and recovery. In a full
input replay, a jab overlapped the bubble on tick 56 and the bubble
kept floating. The original contact procedure let the same team strike
this helper. Flag 0x10 in target slot 8f prevents the contact from
granting hit counters or a pause to the source. The target still sees
the descriptor and the incoming entity. Its next link checks the incoming
team and lets the bubble's own entry records clear the pause.

The [input replay](../tests/umbrella_moves_test.cpp) uses the backward
quarter-circle and medium kick followed by eight standing or crouching
attacks, five approach times and both facings. The [contact check](../scripts/compare-projectile-clashes.py)
compares all 88 sampled rectangle pairs. Of 80 sequences, 72 caused
the bubble to explode on the next update and eight missed. Ten explosions
reached the opponent at the chosen spacing for 550 damage. Restoring
the pending contact reproduced the final checksum in all 72 cases.

The separate jump check uses three takeoff times in both directions
and both player slots. Four of the 12 reach the bubble. An upward input
on tick 86 consumes it without creating an attack. Umbrella rises on
tick 96 in this setup. These are local replay results. Movement of the
original camera, simultaneous helpers, assists and reflections remain
separate checks.

## Wish Maker

The first child touched the target and created its invisible follow-up.
The host treated that probe as a normal hit. On an unguarded point its
response byte is 3, which enters a capture immediately. On block the
byte is 0. The first child already supplied the block reaction. The
second child now enters Throw_Success only on a successful capture.

The holding child writes flag 7. Each defender's Throw_Stun record
consumes it through the last-contact relation and sets protection to 4.
That allows strikes and still rejects throws. The large bubble caps the
victim's next damage scale at 0.55. A follow-up hit can break the grab
before its timer expires.

The [roster test](../tests/movement_moves_test.cpp) uses both player
slots and facings for all 18 opponents. The 72 unbroken captures lasted
98 ticks in this fixture. In another 72 captures, a medium punch popped
the bubble for 275 damage. The 72 standing blocks at the wall received
a single block reaction. The wall keeps the backward input from walking
the defender out of range. The first version of this test released the
input before contact on five fighters who had moved back. All 144
captures replayed from a saved state with matching final checksums.

The [original check](../scripts/original_wish_maker.py) supplies overlapping
rectangles on the measured probe tick and the observed guard state.
It runs the original capture link, the active attachment records and
the protection and scaling expressions. The optional alternate pose
flag comes from the replay. This check does not reconstruct the random
choice, drawing, the complete attachment path or the original release
tick. Those still need a full fight comparison.

```powershell
build/parity-release/umbrella-moves-test.exe runtime/data02 --bubbles | Set-Content -Encoding utf8 build/bubbles.trace
build/parity-release/movement-moves-test.exe runtime/data02 --wish | Set-Content -Encoding utf8 build/wish.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --bubble-trace build/bubbles.trace --wish-trace build/wish.trace
```

## Grounded projectile reactions

An item landing directly over a defender used to push in the same world
direction on both sides. On hit, the defender faces opposite the projectile.
On block, the defender turns toward the opposing point fighter. The item
script reads both the item's own facing and the direction saved when it
spawned. The medium Yukkuri Fortune item can face right while Peacock faces
left. Running [Peacock's tests](../tests/peacock_moves_test.cpp) from a
fresh start and after the other moves exercised different item choices.

The [reaction comparison](../scripts/compare-projectile-reactions.py)
uses the original x86 arithmetic and comparison procedures with the
installed hit descriptors. All 44 contacts matched for facing, horizontal
impulse, victim hitstop, stun, damage or chip and both meter totals. The cases cover Bang,
three George variants, three item sizes and three Napalm Shot strengths
in both directions. The small item also checks manual back and forward.
This checks the reactions given the source state at contact. It does not
establish that every projectile reaches the same position on the same tick.

```powershell
build/parity-release/peacock-moves-test.exe runtime/data02 --guarded-projectiles
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-shot-impulse.json
```

## Air guard

An airborne Training dummy with Always Block ignored the setting.
Manual air guard also used the standing mask, which missed low attacks.
All 18 installed JumpRise_N, JumpFall and JumpFall_Loop records write
mask 3 for back, up-back and down-back relative to the opposing point.
The [input comparison](../scripts/original_guard.py) runs the original
direction selection for Always Block, the command matcher at 0046dc00
and the height check at 0049f018.

The [input test](../tests/movement_moves_test.cpp) covers both slots,
both facings, both sides of the opponent, all nine directions, the
three height masks and the dummy's three block types. The original
matched all 4,536 inputs in each of the three jump states.

The [projectile test](../tests/peacock_moves_test.cpp) takes the live
descriptor and orientation of each of ten shots and places it at a
controlled airborne overlap. It tests both horizontal directions,
upward and downward velocity, neutral, forward, back and Always Block.
The initial run disagreed in all 40 automatic cases. After the change
all 160 matched for hit or block, facing, both velocity components,
hitstop, stun, damage or chip and both meter totals. These checks
isolate guard eligibility and reaction. They do not measure the flight
time to a moving target or the jump's full recovery.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --air-guard | Set-Content -Encoding utf8 build/air-guard.trace
build/parity-release/peacock-moves-test.exe runtime/data02 --air-shots | Set-Content -Encoding utf8 build/air-shots.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --air-guard-trace build/air-guard.trace --air-shots-trace build/air-shots.trace
```

## Follow-up blocks

After blocking, releasing back could make the next strike connect during
blockstun. The game uses the active guard animation's height mask. Neutral
and forward keep high guard, and holding down switches to low. A high or low
attack also protects against both heights during its hitstop. The sign of
slot 2c distinguishes attacks from point characters and helpers. Its timer
runs through hitstop, so guard coverage can change before recovery.

The test starts with an isolated point or child attack against every
defender, plays the intervening Training ticks, then restores each snapshot
to try all 18 combinations of input, attack height and follow-up source.
It compares with the original guard scripts, timer code and contact test
at 0049f018. All 3,024 snapshots and 54,432 decisions matched. A separate
Peacock test releases back after the first Argus contact and checks all
six blocks in both directions. These tests supply the first contact and
do not establish the timing of every multi-hit attack.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --guard-strings | Set-Content -Encoding utf8 build/strings.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --strings-trace build/strings.trace
```

## Pushblock

The old host moved the other point fighter by 85 units on the input
tick. The installed PushBlock_Start scripts instead request 25 active
ticks, beginning at 34 units. At 0049bf24 the original truncates each
step toward zero and adds it to the attack owner's movement. The speed
falls by 34/25 per tick. An unobstructed push travels 430 units.
The defender stays in place, including in the air. A later block clears
the previous impulse and uses the pushblock contact script for chip and
meter. Hitstop pauses the animation and displacement.

The [movement test](../tests/movement_moves_test.cpp) pairs all 18
defenders with both facings, three stances and two starting conditions.
One has four ticks of stun and no hitstop. The other has 33 ticks of
stun and six ticks of hitstop. All 216 runs and 6,048 frame samples
matched the installed records and original routines for the clocks,
displacement, visible push poses and exit flag. The first contact is
supplied. The test presses two punches through the normal update path.

Separate regressions restore each run eight active ticks in and compare
the ending checksum. A follow-up with 80 chip and three ticks of stop
checks both life layers, both meter totals and recovery. An assist
Ringlet test removes the child before the shove. In both directions
the active reserve receives the push, and a departed reserve leaves the
point in place. These cases do not cover all reversal or tag windows.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --pushblock | Set-Content -Encoding utf8 build/pushblock.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --pushblock-trace build/pushblock.trace
```

## Corner recoil

Ordinary attacks can push the attacker away from a defender backed
against the edge. The runtime discarded the speed and duration from
the incoming script. It now retains slots 5f through 62, checks the
defender's rear edge and applies the truncated displacement to the owner.
The speed and timer decay while the defender approaches the wall.
The first two units inside the edge still count. The check uses the
box at the beginning of each unfrozen step. Ordinary movement and
separation now clip the box using the gameplay camera limits. The
fractional part of the origin is preserved. On a mirrored reset the
first box faces the opponent.

The test supplies Filia's standing LP and MP descriptors against each
fighter in both directions on hit and on block. At five distances the
720 sequences yielded 12,240 position, velocity and timer samples.
The [original comparison](../scripts/original_recoil.py) uses the
installed hit and guard scripts, integration at 0049ba6c, boundary and
recoil tests at 0049bc5c and clipping at 0049c840. All samples matched.
The camera limits are fixed for this comparison.

| Starting gap to wall | LP recoil | MP recoil |
| ---: | ---: | ---: |
| 0 | 30 | 63 |
| 2 | 30 | 63 |
| 3 | 22 | 51 |
| 18 | 9 | 51 |
| 95 | 0 | 6 |

A separate 144-case input test starts 172 units apart and places the
defender at the boundary. It exercises walking, contact, hitstop, guard
and separation. Every jab reached contact at tick 5 and every medium
punch at tick 13, counting the press as tick 0. Total recoil was 30
and 63 units respectively. These are observations of local gameplay.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --recoil | Set-Content -Encoding utf8 build/recoil.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --recoil-trace build/recoil.trace
```

## Meter on hit and block

The incoming descriptor can award the defender meter directly, cap
scaling and replace the meter value for the following record. The old
meter calculation skipped it. All 32 Peacock cases disagreed before
the fix. All 12 Napalm Shot cases already agreed. For example, Bang
gives 1.2 directly and 0.5 on the subsequent standing hit, totaling 1.7.
The small item caps scaling at 0.6 before the standing hit award.

`FUN_0049a7f0` consumes the pending script on the first record with the
low script flag set. The meter pass now observes this order and keeps
the opponent's meter live across assignments and variant tests. Filia's
standing light punch starting at 99.75 reaches 102.25 because the first
award crosses 100 and the variant then adds 80% of that award. Starting
at 125.25 produces 127.75. Finishing the first award at exactly 100 does
not trigger the variant.

The [roster check](../tests/movement_moves_test.cpp) ran five descriptors
against all 18 fighters' standing, crouching and airborne reactions on
hit and block. It uses seven combinations of starting meter and scaling.
The five descriptors are Filia's jab, Bang, George, a small item and an
Argus laser. Both totals matched at single precision in all 3,780 cases
after applying the five-stock cap. These are isolated record checks.
They do not test how a full combo arrives at its scaling value.

```powershell
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --roster-runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-shot-roster.json
```

## Projectile clashes

At 0x49e8b8 the original contact routine checks source slot 0x90 for
nonzero and target slot 0x90 for positive. If the target has an active
descriptor, that branch compares both sets of attack boxes. The two
ordered contacts have independent results. A successful contact updates
the source's counters, the target's hit flag and its last contact.
The next authored links decide which projectiles remain. Helper contacts
are separate from fighter hits and included in rollback checksums.

In the 1,000-unit fixture the two light Napalm Shots collide on tick 32,
or tick 36 if the second launch is delayed by seven ticks. Both shots
set tears. A medium shot launched seven ticks after a light shot now
clashes on tick 36. Light Napalm Shot and Bang meet on tick 27. The kart can pass
under the light shot and the plane can pass over it. Those contacts
still damage both fighters. Each test starts the selected moves directly.

The [comparison](../scripts/compare-projectile-clashes.py) runs the local
original from 0x49e470 to its common return path at 0x4a1269. It consumes
the raw attack boxes, scales, positions, directions and hit fields from
the [simulations](../tests/peacock_moves_test.cpp). All 812 pairs agreed
in both orders, including the impact coordinates. The 36 setups produced
26 clashes and 10 passes. Replaying from tick 18 reproduced the contacts
and each player's life, meter, hitstop and horizontal recoil. This fixture
omits optional categories, assists, training overrides, grabs and the
post-contact spawn callback. Spawn timing and movement before contact
still require original match traces.

The contact position is the truncated average of the integer centers
of all intersecting rectangles. The original multiplies width by lower
Y minus upper Y and clamps to at least one. With the usual upward-positive
world coordinates this gives all pairs the same weight, even edge ties.
The previous host used the first intersecting pair.

```powershell
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-shot-clashes.json
```

## Filia projectile clashes

Ringlet and Tricobezoar used separate animation clocks and were absent
from the projectile clash loop. When the two attacks overlapped, Bang
could fly straight through Ringlet and hit Filia. Both Filia shots now
use the shared contact test with their current sprite and descriptor.
The simulation tracks which other projectiles each child has already
touched, including those owned by a reserve. A clash alone does not
set the Ringlet spin marker or consume Tricobezoar.

The [paired regression](../tests/peacock_moves_test.cpp) starts Bang,
three George variants and three Napalm Shot strengths against both Filia
children. It places Filia's active child at midstage on six different ticks
in each direction. It saves before the collision and replays to tick 120.
In 168 setups, 30 spikes and 40 balls clashed. The damage totals changed
in 44 setups. One example has a traveling Tricobezoar continue through
heavy Napalm Shot and catch Parasoul during recovery.

The [native check](../scripts/compare-projectile-clashes.py) submitted
1,683 pairs from 140 setups to the original contact code in each order.
All 3,366 decisions and coordinates matched. The remaining 28 setups
had no simultaneously active pair. The check does not validate the
original launch time or the complete lifetime after the clash.

The December 15 rerun checks the original Tricobezoar path through its
last on-screen sample. The corrected lifetime leaves 1,395 simultaneous
pairs in the same 140 setups, with 752 Ringlet and 643 Tricobezoar pairs.
All 70 clashes are preserved. The [lifetime check](../tests/filia_original.py)
also checks expiry on the next tick in both directions.

```powershell
build/parity-release/peacock-moves-test.exe runtime/data02 --filia-clashes | Set-Content -Encoding utf8 build/filia-pair-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --filia-clash-trace build/filia-pair-registered.trace --report build/parity-filia-pair.json
```

## Contact protection

The original checks slot 0x3d against the full attack class byte. Bit 5
can also protect against a source with nonzero slot 0x90. The former host
did not check this mask on ordinary fighter contacts. The current pass
checks it before settling either side of a trade, preserves the active
record's protection across held ticks and clears overrides on the next
pass. Filia's hand-timed adapter reads the active record separately.

The [boundary comparison](../scripts/compare-projectile-bounds.py) now
executes 0x49ecbf through 0x49ed08 for all 256 masks, 256 attack classes
and source slot values −1, 0 and 1. All 196,608 outcomes matched. That
comparison stops before category exceptions and other defense rules.

In 18 mirrored [shot tests](../tests/peacock_moves_test.cpp), a light
Napalm Shot can pass through Peacock during Bang Sword. It can still hit
if protection expires while the boxes overlap. Starting the sword on tick
10 produced a protected overlap on tick 29 and a hit on tick 34. Starting
it on tick 20 let the shot pass. Bang Flag allowed the strike. Parasoul's
heavy Quake also protected her for the records with mask 23.
The ten exposed contacts in this set occurred during counter vulnerability.
The light shot's 562.5 damage reduced life by 563 at the end of the record.

## Move restrictions after a return tag

The original keeps a fighter's state reachable while a teammate is
active. The recomp saved that state for the child, then discarded much
of it when the fighter returned. This could let Umbrella launch a
second Bobblin’ Bubble and leave the first bubble in play. The fix
looks up which flags the standing commands read. It restores a saved
flag when a live child belonging to that slot can clear it. A nested
child's writes to its own spawner stay separate from writes to the
fighter. Fukua's returning fireball uses a conditional clear.

The first sweep lost 43 restrictions across 104 sequences. The expanded
[test](../tests/return_commands.inc) checks 20 commands in both facings,
both player orders and two starting distances. It covers Black Dahlia,
Double, Fukua, Marie, Parasoul, Peacock, Robo-Fortune, Squigly and
Umbrella. Of 160 returns, 140 retained a restriction and 20 had already
cleared it before the fighter returned. The [original comparison](../scripts/original_returns.py)
executes the owner link, flag read and cleanup assignments separately.
It uses the observed state at the handoff. This does not establish
the original lifetime of every child.

Umbrella's 176 input attempts include 88 with tags and 88 without.
A medium kick recast was unavailable in 80 cases. The 32 medium
kick motions after release succeeded, along with 64 light and heavy
kick controls. In the tested sequence, the game reads the command
before the explosion clears the flag on tick 321. Tick 322 accepts
the next cast. Each return was replayed from a snapshot. The original
routines agree on the flags and command checks at the observed ticks.

## Barrel launch and move identifiers

Black Dahlia's barrel stayed in its spawn animation. Her kick sends
`0x7fdbbbfa` through slot `ad`. This word has the bit pattern of a
floating-point NaN. A numeric check discarded the write. The original
uses the entire word for operations `16` and `17` in hexadecimal.
The interpreter now preserves identifier assignments and compares
these operands bit for bit. Ordinary numeric equality still treats
positive and negative zero as equal.

The original writes and comparisons were also checked on the Hunger
manager's popup identifier for Umbrella and a throw helper for Marie.
There were 24 original word comparisons across the three identifiers.
The tests isolate the comparison from other conditions on the helper.
Full Hunger presentation and throw sound timing remain open.

In the local input test the barrel appeared on tick 11. Dahlia sent
the signal on tick 52 and the barrel rolled on tick 54. All 16 trials
covered both facings and player slots, the three kick pairs and all
three kicks together. Starting local speeds were 11, 22, 29 and 29.
The test checks the first displacement and further travel through
tick 155. The complete roll, collisions and explosion need independent
trajectory checks.

## Bunny Brigade exit

The stage cleanup code could remove each assistant before its final
record decremented the number of active members. In one focused
replay, all three disappeared seven updates early. The counter stayed
at three even after 2,700 updates. With the change, an offscreen
character effect can complete a remaining write to its owner or the
object that spawned it. In the same replay the count fell at ticks 825,
850 and 983. The restriction cleared on tick 984. The corresponding
return-tag trial cleared it on tick 958. These are local observations.
The original timing of the full move and a second summon still need
comparison.

## Grounded cancel priority

Pressing medium punch during a jab's hitstop could suppress a later
special. The original keeps links in transition order even for commands
with a zero input buffer. It can also latch a motion completed by
releasing the button. The corrected handler requires the release to
match a step that actually accepts one. Filia’s separate input path
now lets a special displace a normal according to link order. Cerebella
starts a new attack when a normal cancels into a special.

The [selector comparison](../scripts/original_priority.py) uses the
original code at `0049876d` and `00499ef5`. It tests medium punch,
one quarter circle per character and both together, in both orders
and facings, after a hit or block. The button press or release occurs
early or on the final frozen tick. The original agreed on all 1,728
selections. In 176 mixed trials a different strength or special won.
The test checks the queued move before any immediate successor and
requires one new attack on the first tick after the freeze. It uses
the contact tick and hitstop length from the reconstructed match.

## Airborne cancel priority

A second run uses a descending jumping light punch into standing Filia.
It starts close enough for contact even when she walks back to block.
The comparison includes 96 input trials per fighter except Marie, whose
three-tick freeze allows only the last-tick motion. Her 48 trials include
completing the motion on the same tick as MP. For Peacock, Umbrella and
Cerebella, the competing button is a jumping heavy kick. The other
fighters have an air special on the tested motion. Every one of 1,680
queued moves agreed with the original selector. The medium punch or
another command won 160 of the mixed cases.

## Countervenom and reflected shots across team switches

The test launches George on foot, in a kart and by plane. It also
holds the heavy falling item until a tag or calls the item as an
assist. Both sides and both facings use the same commands. The tests
time the defense from 64 unopposed attempts.

Valentine’s Countervenom checks the source through the last-contact
relation. The child has neither the point flag nor a reserve number.
On failure, move 229 subtracts two bars and leads into the standing
hit. Previously the counter animation executed that hit record, then
the ordinary contact handler executed it again. The fix stops the
counter after the meter deduction. The regular hit path performs
the health and meter calculations once.

For the 550-damage George contact, Valentine started at 500 meter.
The old host left her at 304.25 and the other team at 7.5. The original
expression evaluator gave 303.625 and 5 respectively. The corrected
result agreed on all 88 counter attempts, including 56 after the
attacking fighter left. Normal hits starting 200 meter lower reached
the same balances.

Cerebella reflected 64 of 88 attacks. In 44 successful cases the
projectile's owner was already off screen. Each successful deflection
produced one diamond, which dealt 300 damage to the current point.
The [original checks](../scripts/original_counters.py) evaluate the
defense links and meter expressions with the observed input age.
Diamond travel, recipient and repeat-hit checks run in the local host.

## Diamond Deflector

The [Versus regression](../tests/cerebella_moves_test.cpp) enters forward,
down, down-forward and light punch as Cerebella. It starts the incoming
move directly. The installed s.Reflect links check the timer, incoming
projectile status and category exceptions before entering Reflect_Success.
That move spawns Cerebella's child 2. Its 300-damage diamond has a second
hit descriptor that tests the victim's current reaction code. Preserving
code 11 during stagger prevents the same overlap dealing 300 every tick.

The regression checks three Napalm Shot strengths, Bang, George's kart
and plane and seven small falling items. Thirteen cases, two directions
and 16 sampled input timings produced 416 trials. All 144 successes
returned a single hit. The diamond took 450 life from 50 shooters still
in a vulnerable record and 300 from the other 94. Of the 272 incoming
hits, 88 caught Cerebella during counter vulnerability. The medium shot
now misses the reflect window for an input on tick nine in both facings.
On tick 21 the shot travels only 4 of its 24 vertical units to the floor,
so it moves 29/6 units horizontally before its bounce. It resumes full
speed on tick 22.
At input tick 38 a teacup could still be deflected while a bowling ball
had already landed. The test fixes the stage tick per item and verifies
the actual selected object. These are local simulation results.

The [original condition check](../scripts/compare-projectile-reactions.py)
compares 192 combinations of the incoming flag, remaining time, projectile
slot, exceptional categories and counter state. It separately checks the
return diamond's condition for 32 reaction codes. All decisions matched.
With the observed counter flag and the installed descriptor, the original
defender scripts also matched remaining life in all 416 trials.
This does not verify every projectile family, assist, block or reflected
projectile timing against a live match.

```powershell
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --deflector-runner build/parity-release/cerebella-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-diamond.json
```

## Reaction codes and beam targets

An unspecified reaction used to clear slot 5d. Eight fighters lost the
special airborne gravity selected by code 18. The movement test now checks
both preservation of an existing code and replacement by an explicit
zero. Filia's host adapter also supplies the current animation categories
for projectile tests. Robo-Fortune's child 53 checks that its target lacks
Black Dahlia's barrel category. The [beam test](../tests/robofortune_moves_test.cpp)
checks both outcomes for the three levels using the rolling barrel tags.

The [roster simulation](../tests/movement_moves_test.cpp) starts Super
Laser at a distance of 900 and saves on tick 20. All 108 cases reproduced
the tier, first hit, hit count, damage and maximum hitstop after restore.
The first contacts were on ticks 137, 159 and 197. Replaying also exposed
an issue with damage scaling. At the observed 31, 45 and 61 hits, the
initial totals of 8,525, 8,550 and 12,200 differed from the original
damage and combo routines. Their totals were 3,237, 4,361 and 7,118.
These comparisons use the reconstruction's contact times and counts.

## Combo damage

The original computes the current hit's damage in 0049dd80. The next
counted reaction in 0049a7f0 advances the defender's counter. Beginning
with reaction three, the stored scale is multiplied by 0.875 with a
floor of 0.2. The incoming hit script can then cap that value. Meter
reads the new scale on hit three and damage reads it on hit four.
Moves tagged `NoComboHit` skip the counter update. The damage routine
can still apply a higher minimum for a particular descriptor or super.

The [comparison](../scripts/compare-foit-damage.py) runs the installed
executable's 0049dd80 and the 0049ad31–0049ad9d part of record playback.
It supplies the category predicates, checks 10,824 individual damage
calculations and 6,500 count and scale updates, then evaluates the
observed Super Laser sequences. All three sets agreed after the fix.

| Super Laser | Observed hits | Old damage | Original routine | Corrected damage | Replays |
| --- | ---: | ---: | ---: | ---: | ---: |
| Level 1 | 31 | 8,525 | 3,237 | 3,237 | 36 |
| Level 3 | 45 | 8,550 | 4,361 | 4,361 | 36 |
| Level 5 | 61 | 12,200 | 7,118 | 7,118 | 36 |

The [Peacock test](../tests/peacock_moves_test.cpp) separately checks
Argus's main beam against the original amounts of 300, 300, 300, 262,
229 and 502. The [damage test](../tests/damage_moves_test.cpp) checks
meter timing, rollback checksums, life and recovery in Training and
Versus. These checks leave capture counters, character-specific
exceptions, simultaneous hits and live full-match timing open.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --beams | Set-Content -Encoding utf8 build/scale-beams.trace
python -B scripts/compare-foit-damage.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/foit-damage-test.exe --combo --beam-trace build/scale-beams.trace --dump build/parity-release/skullgirls-foit-dump.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-beam-scaled.json
```

## Projectiles against assists

The projectile pass previously checked the opposing point fighter and
skipped active reserves. In one Versus setup, Filia entered as an assist
on tick 16. Bang crossed her hurtbox on tick 24 and hit the point on
tick 26. The corrected shot now hits Filia and expires. Delaying the shot
by 16 ticks lets it miss Filia and reach the point on tick 42.

The [team regression](../tests/movement_moves_test.cpp) calls the second
fighter with LP+MK. It uses each of the 18 fighters in the assist slot,
two directions, three shots and four delays. It saves on tick 18 and
compares the contact and departure ticks, reserve life, hitstop, stun,
team meter and final checksum on replay.

| Shot | Reserve hits | Before counter | Life lost per hit | Stun |
| --- | ---: | ---: | ---: | ---: |
| Bang | 104 | 472.5 | 709 | 18 |
| Light Napalm Shot | 90 | 506.25 | 760 | 24 |
| George's kart | 56 | 877.5 | 1,317 | 23 |

All 432 replays matched. Six shots reached both fighters on the same
tick. The [contact comparison](../scripts/compare-projectile-clashes.py)
uses a controlled overlapping pair with the original descriptor and the
reserve's multiplier in 0049e470. The final damage and initial stun matched for
all 250 hits. The original multiplies the integer scaled damage by the
attacker's slot 44 and the non-point victim's slot 45. All 250 contacts
caught the reserve in an exposed record. The comparison supplies this
flag and runs the defender's damage expressions at 0048c260. The original
then rounds remaining life down at 0049b5d4.

The simulation kept the longer freeze in four Big Band encounters where
his own 900-damage strike had already connected. The original comparison
does not establish the same trade timing, the 182 misses, complete meter
timing or behavior during assist entry and exit.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --assist-projectiles | Set-Content -Encoding utf8 build/assist-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --assist-trace build/assist-registered.trace --report build/parity-reserve-amounts.json
```

## Point strikes against assists

The previous reserve code only considered Filia's hand-timed strikes.
In the initial one-direction probe the other 17 characters registered
zero hits against the assist in 118 trials with visible overlap. The
current simulation gives the point and the reserve separate records
of the last hit. A reserve-only strike updates the attacker's contact
counter and hitstop. The same attack can still reach the point.

The [roster test](../tests/movement_moves_test.cpp) calls Filia as the
reserve against 18 attackers, LP and MP, two input times, both directions
and four distances. The reserve took 326 hits across 284 of the 576
scenarios. In 214 scenarios the attack
also reached the point. Twenty-six scenarios produced multiple hits on
the reserve. In one, Ms. Fortune's medium punch alternated the two
conditional records at ticks 24, 28, 32 and 36, then used the finisher
on tick 40. Squigly's second strike reached both fighters on tick 44.

The [contact comparison](../scripts/compare-projectile-clashes.py)
looks up each hit by its move, record and variant in the installed
archive. The input includes the observed incoming scale, vulnerability,
attacker slot 8b and an assumed overlap. The original contact procedure
and damage scripts agreed on the remaining life for all 326 hits at
single precision. Of these, 284 had the counter bonus. The test replays
from tick 11. Timing,
positions, misses and trade order are still local regression checks.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --assist-strikes | Set-Content -Encoding utf8 build/strike-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --strike-trace build/strike-registered.trace --report build/parity-strike-amounts.json
```

## Attacks from an assist

The former direct-strike logic had a separate branch per character.
It skipped Robo-Fortune, allowed ordinary strikes through strike
immunity, and did not bind the reserve as the source of the hit.
Cerebella skipped her own hitstop. In the controlled jab test, both
fighters now freeze for seven ticks. Ms. Fortune's jab now reads her
own form and deals 225 instead of 250. Robo-Fortune's jab deals 175.

The [roster test](../tests/movement_moves_test.cpp) calls an assist
with LP+MK. It selects each scripted fighter's first standing light
punch using a prior input, or Filia's default Updo. It holds the
opposing Cerebella's pose fixed and advances the assist through entry
and attack. The cases cover both directions, three distances and
four defenses. Each runs twice from a saved state.

In 70 of 108 neutral setups the attack connected. Holding back blocked
all 70. Strike immunity stopped all 70 while projectile-only protection
allowed them. The [native comparison](../scripts/compare-projectile-clashes.py)
uses each neutral contact's installed record and overlapping boxes.
It checks damage and both fighters' hitstop with protection masks 0, 3
and 32. All 210 comparisons matched. Guard timing, the 38 neutral
misses, normal move selection and assist travel remain local checks.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --assist-attacks | Set-Content -Encoding utf8 build/attacker-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --attacker-trace build/attacker-registered.trace --report build/parity-assist-attacks.json
```

## Projectile interception

The original tests flagged helpers before ordinary contacts at 0058dee7.
Egret Dive, Umbrella's standing HP helper and Retina Reflector have
bit 18 of slot 8f. A shot can hit a helper and still reach the player
from the other side. The check at 0058e066 excludes the fighter only
when the helper's integer X position lies between the shot and the
fighter, including ties.

The earlier Egret response set the incoming flag without clearing it.
After a single light Napalm Shot, meter climbed from 102.5 to 143.5 in
the sample. The soldier now sees the source, scaled damage and stun.
His Leap_Loop record pays seven once and adds three ticks of hitstop.
Meter remained at 109.5 through the remaining sample. The soldier can
earn a smaller amount after a separate contact.

The [test](../tests/peacock_moves_test.cpp) runs ten shot and Egret
sequences and varies Filia's shot positions against six selected
helper poses. The [comparison](../scripts/compare-projectile-clashes.py)
runs 0049e470 on the recorded boxes and the original exclusion code
on accepted contacts. All 748 decisions agreed, including the integer
impact positions, incoming damage, stop, stun and owner coverage.

| Setup | Box pairs | Hit helper | Protected owner |
| --- | ---: | ---: | ---: |
| Egret Dive during actual move playback | 172 | 8 | 8 |
| Filia against selected Egret poses | 288 | 142 | 84 |
| Filia against Umbrella standing HP | 96 | 52 | 40 |
| Filia against Retina Reflector | 192 | 64 | 34 |

The plane reached Parasoul in both directions. Bang, two George variants
and light Napalm hit the soldier instead. Another 18 cases replay the
pending response for Ringlet and both Tricobezoar phases on either
side of the soldier and at equal X. Full Umbrella shield lifetimes,
multi-character shielding and original match timing remain open.

```powershell
build/parity-release/peacock-moves-test.exe runtime/data02 --interceptions | Set-Content -Encoding utf8 build/interception.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --interception-trace build/interception.trace
```

## Big Band parries

The parry script was already computing the chip, movement and meter
awards. The next sample reloaded the old life and position. Projectile
contacts also lost Big Band's meter change and replaced the shot's pause
with its normal hitstop. The host now commits the entry records during
contact. The later PreHitstop record writes the defender's separate
pause after five animation ticks. Slot 34 counts down while the pose
holds. A Ringlet uses its own clock for the pause written to the spike.

For example, Bang has 133 chip. The script subtracts 99.75, then the
original floors remaining life to 15,400 from 15,500. Recoverable life
stays at 15,500. Peacock gains two meter units and Big Band gains 1.5.
At the tested separation, Big Band steps nine units toward Peacock with
an initial forward speed of five. The projectile pauses for 15 ticks
and Big Band for eight after the opening frames. Light, medium and heavy
punches pause the attacker for 15, 16 and 17 and Big Band for six.

The [parry tests](../tests/bigband_moves_test.cpp) and
[comparison](../scripts/compare-projectile-reactions.py) cover 124 contacts.
The 72 grounded cases use 12 attacks, two directions and three input
setups. They include manual controls in both player slots and the
Training dummy. Another 16 cases enter a fall before a manual parry
against Bang, a falling item and two Napalm strengths. The airborne
hurtbox met the light shot three ticks before the grounded one.

The last 36 cases cover six consecutive Argus beam contacts in both
directions with ordinary, low and infinite life. The large beam has
the category that clears its pause. Each contact gives Big Band at least
one meter unit up to the maximum. At 100 life he fell to 25 and then
one. All cases replayed from snapshots. Four additional Ringlet checks
cover the spike clock, both facings and both owner flag states.

The original evaluation used the installed attack descriptors and
parry records, the original position update at 004984b0 and life rounding
at 0049b5d4. All 124 matched for stance inputs, both life layers, both
meter totals, the two pauses, immediate displacement and speed. The
reconstruction supplied the contact timing, initial posture and spacing.
The comparison does not establish the original input windows or the
timing of an entire jump, assist or barrage.

```powershell
build/parity-release/bigband-moves-test.exe runtime/data02 --parry-contacts | Set-Content -Encoding utf8 build/parries.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --parry-trace build/parries.trace
```

## Counter hits and trades

The original reads the defender's current slot 84 at 004a00ad and stores
it in 46 before the attack is interrupted. The incoming hit can change
damage in 54. For example, Ms. Fortune's standing jab applies 0.9 when
the attacker's slot 8b is zero. A vulnerable defender's Hit record then
applies 1.5 unless the exclusion marker is present in 5b. At full scale
that jab deals 337.5 before the record rounds the remaining life down,
leaving 15,162 from 15,500. Filia's standing jab goes from 300 to 450.

The earlier Training override displayed a notice on Filia's strikes
without changing damage. The [damage tests](../tests/damage_moves_test.cpp)
check the first, always and subsequent contact modes against unmarked,
positive and negative states, then repeat during hitstun. They check
Versus separately. The original selection logic is at 004991dc.
Random selection timing is still open.

The first integrated build left both Versus fighters at one life on a
lethal trade. With 200 life and a 450 counter jab, the original Hit
script reports 199 damage when slot 15 is set, and 450 when clear.
The original sets that slot for descriptors with bit 0x20 against a
point fighter at 0049f9e3. Early Fenrir hits use it. Training separately
prevents death after the damage script. The [Versus test](../tests/versus_moves_test.cpp) checks
both fighters are defeated when the same jabs trade at 200 life.

The first comparison stopped at the life subtraction and missed the
rounding step. The [extended check](../scripts/original_life.py) also
runs 0049b5d4 through 0049b61a on both life layers. The updated test
compares 90 combinations of the jab, taunt and four Fenrir records at
five starting life values and three counter states. Four separate hits
of 0.75 against Sekhmet each cost one life, as the next record starts
from the settled amount.

The [standing test](../tests/movement_moves_test.cpp) runs each character
against itself at a separation of 150. It uses all six buttons, both
facings and offsets of zero and one tick in each direction. It checks
the first 40 ticks for a strike, then advances another 65 and replays
from before the buttons. The initial results for the 648 cases were
as follows.

| Input | Trade | Earlier press alone | No strike in sample |
| --- | ---: | ---: | ---: |
| Same tick | 212 | 0 | 4 |
| Player 1 one tick earlier | 4 | 208 | 4 |
| Player 2 one tick earlier | 4 | 208 | 4 |

The offset trades came from Filia and Fukua standing HK. Double's
standing HP and Umbrella's standing HK produced no strike in this
interval. The latter can use a later catch and landing. These are
local timing and replay checks. The original damage comparisons use
the measured vulnerability and do not establish identical startup,
contact or recovery ticks in a full match.

The trade test also tries medium punch for both players 1, 2, 5, 7,
8, 9 and 12 ticks after the jab connects. It replays each of 756
sequences from impact. A late contact report could leave Filia with a
stale hit flag when she was the second fighter processed. Entering a
defense record now clears the interrupted attack's contact counters
as at 0049ceb5. Neither player could cancel in the 252 simultaneous
trades. In the 504 staggered cases, only the earlier attacker chained.
Commands accepted during the freeze started on the first tick after it.
Later commands started on the input tick.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --trades
build/parity-release/damage-moves-test.exe runtime/data02
build/parity-release/damage-moves-test.exe runtime/data02 --life-records | Set-Content -Encoding utf8 build/life-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --life-trace build/life-registered.trace --report build/parity-life-records.json
```

## Filia projectile reactions

Ringlet's base descriptor omitted the conditional effects on the
defender and the child. The original selects one of the two variants
on child 0, record 6, using owner flag 65. The incoming script changes
the defender's stored scale to the lower of the current value and 0.5.
It writes flags back to the spike to select the spin and mark the
owner for a shorter response on a later contact. Recovery clears the
mark. Chip, hitstop and combo damage use separate values.

| Contact | Owner flag 65 before contact | Hitstop | Spin |
| --- | ---: | ---: | --- |
| Standing or airborne hit | 0 | 28 | Standard |
| Hit on a downed fighter | 0 | 55 | Long |
| Block | 0 | 12 | None |
| Repeat hit or block | 1 | 12 | None |

The [roster test](../tests/movement_moves_test.cpp) places the active
spike on each defender, using two directions, two starting scales and
both flag states. All 576 cases replayed with the same checksum.
The [comparison](../scripts/compare-projectile-reactions.py) uses the
installed variant conditions and the original expression evaluator.
It compares the response code, stored scale, hitstop, selected spin and
owner mark with the supplied guard and downed states. The comparison
does not establish when the original enters those states.

The test separately checks Diamond Deflector against Ringlet and the
startup and traveling hits of Tricobezoar. Tricobezoar's incoming script
sets a marker in slot 5b. The second overlapping shot is ineligible
until recovery. These checks start with a live hitbox and an active
deflection window. Full startup, clashes and release timing remain open.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --ringlets | Set-Content -Encoding utf8 build/ringlet-registered.trace
python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --deflector-runner build/parity-release/cerebella-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --ringlet-trace build/ringlet-registered.trace --report build/parity-ringlet.json
```

## Filia projectiles against assists

Filia's two separately animated shots previously tested only the point
fighter. Directly placing them on an active reserve produced no reserve
damage, even in exposed poses. The [fighter test](../tests/movement_moves_test.cpp)
calls each of the 18 assists with LP+MK, then places the active shot
over the reserve. The point fighter is either clear or overlapping.
The third setup adds projectile protection to the reserve.

In the 432 cases, 256 contacts hit and 176 were protected. Ms. Fortune
and Marie were protected in the chosen pose. Peacock's throw protection
allowed the incoming strike. Half of the reserve hits also reached the
point fighter on the same tick. Repeating the contact within the tick
did not deal damage twice.

| Incoming contact | Reserve loss | Hitstop | Stun |
| --- | ---: | ---: | ---: |
| Ringlet | 1,215 | 28 | 12 |
| Repeat Ringlet | 1,215 | 12 | 12 |
| Tricobezoar at startup | 9,619 | 14 | 15 |
| Traveling Tricobezoar | 6,075 | 14 | 15 |

The [native comparison](../scripts/compare-projectile-clashes.py)
checks protection, reserve damage, hitstop and stun with the recorded
mask and counter vulnerability. Each case assumes overlapping boxes.
It uses the installed child record, Tricobezoar's exclusion condition
and the reserve's own Hit script. The comparison does not establish
the exact entry tick or the order of simultaneous contacts in a match.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --filia-assists | Set-Content -Encoding utf8 build/filia-assist-registered.trace
python -B scripts/compare-projectile-clashes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/peacock-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --filia-assist-trace build/filia-assist-registered.trace --report build/parity-filia-reserves.json
```

## Umbrella

The body flag in a FOIT frame controls separation. The original
`FUN_0049a7f0` combines the base record's flag with enabled conditional
records. Applying that gate allowed Umbrella's standing heavy kick to
cross the target. The attached fighter was still reporting its previous
grounded state, which armed FloorSplat_Hit in midair. The immediate
release dispatcher then retired it before landing. Related effects now
observe the attached height and the last evaluated capture pose until
the release dispatcher selects the flight category.

The optional [full-roster test](../tests/movement_moves_test.cpp) tries
both directions at 180, 440 and 600 units, near a corner and during
a jump. It restores a snapshot taken 20 ticks into the attack and compares
the next 145 ticks of positions, poses, attack records, capture, damage,
camera state and effect counts. Across 180 trials there were 136 catches
for 1,200 damage and 44 misses. Every 600-unit attempt missed. The other
eight misses were airborne Ms. Fortune, Valentine, Double and Robo-Fortune
in both directions. No tracked tick differed on replay.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --crossover
```

Frame counts and distances in these regressions describe the reconstructed
Training simulation. Full input-by-input retail match comparisons, live
presentation and Linux verification remain open.

## Landing-frame capture

Umbrella's s.HK_Loop can still grab on its final descent. At a 550-unit
gap against Filia, advancing to recovery on floor contact removed the
attack before the collision pass. Keeping the loop active until the
next scan allows the catch on tick 44. A gap of 565 misses.

The [crossing comparison](../scripts/original_crossing.py) covers 356
attempts against 18 standing targets in both directions. It steps the
attack using the original motion assignments and crossing conditions.
A second host pass without the hit descriptor supplies the pre-capture
rectangles. On each of the 270 active probes the original 0049e470
established the capture and selected s.HK_Grabbed. Of these catches,
188 occurred on tick 44. The other 86 attempts had no active probe.
The two 96-tick misses at 875 units also matched on move, record, sprite,
position, velocity and offset. Damage and release are host assertions.
The [moving checks](#attacker-hitstop-and-moving-catches) add four
Hunger tiers. Live presentation remains open.

## Point fighter separation

The [push comparison](../scripts/compare-body-push.py) executes
`FUN_0049d2b0` with pairs of actual character body boxes. The fixture uses
uncaptured point fighters. The category lookup for a captured character
is skipped because its result is unused here. The comparison stops at the
requested corrections, before either fighter is clipped to stage limits.

The old calculation differed in 424 of 5,184 cases. It interpolated
world-space edges and accumulated a correction separately. The original
steps integer starting positions in single precision, interpolates the
local edges and truncates the corrected world coordinates at the end.
The [revised calculation](../src/foit_push.hpp) matched all 5,184 cases.
The sample includes high speeds, changes in body shape, vertical movement,
both facings and all four pairs of hitstop states. Assist and held-victim
weighting are still open.

During Filia's standing HK the first hit pose for Big Band increases the
overlap by 21 units. The original preserves the initial overlap if both
fighters are frozen. It still separates the bodies as their boxes expand.
For the touching start poses this moves Big Band 10 units to the right
or 11 to the left. Subtracting a half unit from an integer and truncating
produces a different displacement from adding it. The kick's impulse is
held until hitstop ends.

```powershell
python -B scripts/compare-body-push.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/damage-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-body-push.json
```

## Wall bounces

For ordinary wall bounces the point defender now enters its own
`Hit_NoCombometer` dispatcher with reaction 8 after hitstop. The move
table controls gravity, the immediate impact records, the stationary
hold, the exit steps, the landing and wake-up. This replaces a shared
one-unit gravity and a fixed impact duration for 17 point characters.
Robo-Fortune already has a separate heavy-hit playback. Substituting the
shared edge trigger there moved the Gregor wall contact five ticks earlier
and broke Fenrir's follow-up. Her existing handler remains in use.

The [movement test](../tests/movement_moves_test.cpp) runs a real standing
HK from two distances in both directions. It checks the contact impulse,
14 frozen ticks, the defender's gravity, impact and exit order, the hold
duration in the installed records, interruption, landing and a replay
from the first launch tick. It compares the recorded event times and the
recovered simulation checksum. These are input regressions. The native
motion and separation comparisons above check individual functions.

All 72 standing HK trials passed. There were 36 corner bounces and 36
midstage landings without a wall impact. Counting from the first launch
step, Filia in the corner entered impact on tick 5, exited on tick 11,
landed on tick 32 and recovered on tick 108. Painwheel exited on tick 9
and recovered on tick 116. The full 72-test Windows Release run passed
with SHA-256 `26bfc8eba0479f8ab73d3d10e2d572e4793c0b9ea45833ef2fa97f42652cb8a1`.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --walls
```

## Light punch into medium punch

The host used to require a fresh button on the tick a link first became
eligible during hitstop. A medium punch tapped just before contact had
already been recognized from the input history. The host dropped it,
and it expired before hitstop ended. The shared handler now keeps the
matching command. Filia had a separate queue that already
accepted the earlier press.

The [input scan](../tests/movement_moves_test.cpp) tries a one-tick medium
punch from each frame of standing light punch. It restores a snapshot for
each attempt and waits for a transition or recovery. There are 18 attackers,
two directions and three outcomes. Contact is measured from a control
trial against Filia. In this fixture all 18 standing links have a five-tick
buffer. The first eligible check occurs on the tick following contact.

| Outcome | Attempts | Previously accepted | Now accepted |
| --- | ---: | ---: | ---: |
| Hit | 1,112 | 892 | 1,062 |
| Block | 1,112 | 892 | 1,062 |
| Whiff | 856 | 0 | 0 |

The [original command comparison](../scripts/compare-cancel-windows.py)
loads each character's link, builds the input history and calls the x86
matcher at 0x46dc00. All 3,080 decisions agreed. The check supplies the
host's contact tick and a grounded light attack state. It does not
establish the original contact tick, the behavior of more complex
commands, or the full retail hitstop and recovery sequence.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --cancels
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-cancel-match.json
```

## Competing follow-ups

The first implementation kept the earliest buffered input through the
entire freeze. In the original, a later press can win. The matcher at
0046dc00 recognizes commands from the input history. The loop in
004985c0 marks matching links across successive ticks of hitstop.
The exit pass at 00499ef5 selects the first eligible link in move-table
order. The shared fighter handlers and Filia's separate queue now use
that order when two follow-ups compete.

Each of the 18 fighters starts with a standing light punch in both
directions. The second attack is a standing or crouching medium or
heavy punch or kick. For pairs, the two different commands are pressed
on the first and last frozen ticks, in both possible orders.

| Follow-up | Host inputs | Mismatches after the fix |
| --- | ---: | ---: |
| Standing medium punch on hit, block and whiff | 3,080 | 0 |
| Eight follow-ups at selected individual timings | 4,736 | 0 |
| Two competing follow-ups on hit or block | 4,032 | 0 |

The second input won in 2,016 pairs. Those cases failed before the
change, 112 per fighter. The comparison uses measured host contact
and pause timings. The original's timing in a full fight, releases,
specials, supers, assists and tag transitions need separate checks.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --chains | Set-Content -Encoding utf8 build/chains.trace
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --chains-trace build/chains.trace
```

## Direct hit reactions and trades

The first release with the moving catch checks passed 107 of 108
Windows tests and 11 of 12 original comparison groups. The full runs
caught two problems.

* Black Dahlia's standing MP reads the attacker's bit zero. Applying
  the first hit of a trade set that bit on the second fighter before
  their outgoing strike ran. One fighter took a high reaction and the
  other took a mid reaction. The collision pass now saves both outgoing
  states before either reaction. The [trade test](../tests/movement_moves_test.cpp)
  checks for two mid reactions and repeats from the saved state. All
  648 scenarios passed in the focused build.
* Beowulf's Moonsault Uppercuts reads the defender's default gravity,
  then multiplies it by 70. The path for writes to the attacker
  skipped the default read. This produced zero vertical speed in
  ten cases. All 490 position and recoil checks agreed after the fix.
  In the 360 Nightmare Legion trials, 200 reached the last form,
  72 ended on guard and 88 missed.

A reaction can read the attacker even when it writes only the
defender's velocity. The [contact comparison](../scripts/original_attacker_motion.py)
uses both directions and two combinations of spacing, flags and velocity.
It supplies the local push boxes. The original computes their signed gap,
the two directions, the hit flags and the response. The 676 ground and
air records across 18 fighters produced 2,704 matching responses. In
224 of these records the result varied across the four setups.
The existing 700 checks cover changes sent back to the attacker.
These comparisons cover the point response routine. The match tests
separately check which attacks connect and which state follows.

## Armor and return damage

The host had decremented an armor count but paid damage and meter
through the normal hurt record. A 300-damage jab against Heavy Brass
Knuckles should take 150 life. During Painwheel’s Hatred Install the
jab costs 225, but she stores 300. With an ordinary charged standing
heavy punch the same jab adds 198 before the counter multiplier.
The counter hit in the practice test went from 1,350 to 1,647.
A block leaves the stored damage available. The armor record caps
the bank using the opponent’s default life, independently of the
Training life setting.

The [contact comparison](../scripts/original_armor.py) runs the original
predicate and arithmetic code on the installed attack and armor scripts.
It supplies a scaled amount, armor count, life and meter balances.
All 288 contacts matched across 14 Painwheel and 22 Big Band moves.
Twelve of the sweeps broke armor. Cases include a zero-meter attack,
Ringlet, half scaling, a nearly full damage bank and low life. Twelve
return checks matched using the stored charge and hit or guard state.
The [match tests](../tests/damage_moves_test.cpp) replay 24 sequences
after the first strike. They check life, charge, interruption, guard
and the timing of the return. These cases do not cover every input
window, reserve switch or overlapping projectile.

## Big Band’s five-bar move

The [Big Band adapter](../src/bigband.hpp) now accepts the original
five-bar command. Parry remains a separate contact decision. Meter
drains each active tick of the freeze. An immediate record updates its
timers before the next record, and repeating the rush preserves the
previous hit until the script installs a new one. Treating a held
sprite as a single update made the rush last too long.

The [match test](../tests/bigband_moves_test.cpp) covers both player
slots, both directions, rejection at 499, timeout, guard, close and
distant hits, whiffs, a button during the freeze, the last available
tick and entry through held standing medium punch. Normal entry adds
seven ticks of pause to the opposing fighter on release into the rush.
The alternate entry adds zero. A simultaneous hit can still cause
two ticks of hitstop. Timeout gives six. All 32 rushes lasted 80 active
ticks. Close direct starts produced 21 hits against Filia.

The [original comparison](../scripts/original_bigband.py) agreed on
13,460 active samples, 40 releases and 672 attack records in the
focused build. It starts at the final input using the observed
preceding move, meter and script values. The comparison uses the
recorded contact counts and pauses. The C++ test separately checks
the hit count, control recovery, meter and replay after a saved freeze.
Sound, presentation and team switches still need comparison.

## Marie’s Dust Bunny

The direction toward the opposing fighter in slot 17 remained fixed
at launch for most helpers. The original updates it from integer
positions on each record and keeps the current facing on a tie.
This matters when a medium or heavy toss passes the opponent before
the jump. In the first 24 trials, six of those tosses jumped away.
After the fix all six came back and connected.

The exit also reads the previous move in slot 28. The original copies
the outgoing move at `0049ce7d`. From an attack the exit skips the
first two poses. From an airborne miss it drops the 15-unit floor
offset. Omitting that test delayed the owner's next summon by six
ticks after contact.

The [match tests](../tests/marie_moves_test.cpp) use all strengths
and both directions, player slots and floor heights. They include
adjacent distances on either side of the landing position. All 88
contacts in 96 trials produced seven hits and the eight misses did
no damage. The test repeats 24 sequences from a saved landing.

The [original comparison](../scripts/original_marie.py) matched 22,758
samples through removal, including 15,382 approach samples, 684
integer ties and 28 turns. The original chose the same 616 active
attack records. The replay uses the recorded opponent X, idle choice
and contact counters. It verifies movement, poses, timers and exit.
Reflection, interruption and relaunch by crouching light kick remain open.

### Crouching kick and interrupted summons

The original height predicate compares the bunny’s world Y with 139.
The host had compared height above the floor. At a floor of 145, this
allowed Marie to kick the bunny back up where the original rejected the
kick. The test build includes the floor in the child’s script coordinates.
On the lower floor of 64 the earliest successful kick in these checks
becomes active on tick 67, signals on 68 and launches on 69.

The focused comparison matched 10,052 child updates over 48 scenarios.
Twelve relaunched. Filia interrupted four before spawn and eight in
flight or on the ground. In those eight the exit started on contact
and removal followed 42 ticks later. The host also checked that a
repeat summon did not replace the active bunny. For the comparison
the original predicates read the observed owner pose and hurt tags.
The comparison supplied target positions, idle choices and completed
contacts. It does not establish the full match’s collision timing.

## Attacker hitstop and moving catches

A hit record can change the attacking fighter's pause or velocity.
The [point contact handler](../src/main_menu.cpp) now applies those writes
in script order. The [comparison](../scripts/original_attacker_motion.py)
runs the original expression routine on 175 ground and air records across
17 attackers. Each record is tried in both directions, on hit and on
guard. All 700 cases agreed in the focused test. Of these, 394 modified
the attacker's values.

The [standing HK tests](../tests/movement_moves_test.cpp) put each of
18 defenders in five movement states, on both sides and in both
directions, at Hunger values 1,000, 900, 450 and 90. The
[original checks](../scripts/original_crossing.py) start each step
from the observed defender coordinates and boxes. The original command,
movement and collision routines matched 800 catches, 576 guards and
64 jump escapes. The immediate shift into the loop occurs before
collision. The reaction on guard now gives Umbrella eight ticks of
pause and speed nine instead of zero and fifteen. These tests isolate
the catch and its response. They do not reproduce the defender's full
movement independently.

The preceding build passed 105 of 107 Windows tests. A launch that
ended in a directional fall could keep the defender in hitstun after
control returned. The new check accepts the fighter’s own fall record
and keeps its clock. In the short-stage Fenrir test, a turn reversed
the defender's world velocity and the viewport clipped the rising body.
Turns now preserve world velocity as in `0049a7f0`. Only the wall
response uses that height bound. The focused launcher and Fenrir checks
passed after these changes.

## Double’s transformations

Double's three-bar Nightmare Legion and five-bar Moai mode were excluded
from the playable move links. The [move adapter](../src/double.hpp) now
runs their stored conditions and repeated records. The
[reference comparison](../scripts/original_double.py) calls the installed
x86 command, expression, record clock, displacement and movement routines.

### Nightmare Legion

The [match trials](../tests/movement_moves_test.cpp) use both player slots
and both directions against the full roster. The 144 grounded starts
include midstage and corner positions. Another 72 trials start a jump,
72 hold guard and 72 start out of range. Of the 360 trials, 188 finished
all 14 forms, 72 stopped on guard and 100 missed. The jumping cases
account for 28 of those misses. Every trial returned control.

The replay uses the recorded contact results, pre-step body positions and
the last opponent’s velocity and gravity. In the Parasoul matchups the
original routines agreed on 3,640 active samples, including 870 teleport
samples. Each immediate record reads the same starting coordinates.
The pending displacements add before the floor collision. The comparison
covers the resulting script values, timing, movement state and poses.
Input-to-contact match simulation and damage are separate host checks.

The shared hit dispatcher now applies position writes to the defender.
The reference run compared 490 combinations of facing and height for 49
base and conditional hit records across ten fighters. A second issue
appeared when a defender touched the ground during the sequence.
The standard air-hit landing record halves recoil. Bypassing that
record caused 20 of the grounded starts to drop on the seventh form.
The host now uses the fighter’s reaction records for ordinary airborne
hits, launches, trips and slides. Robo-Fortune retains her own handler.

### Moai

The [mode tests](../tests/double_moves_test.cpp) enter from the floor
or a jump, fire all six buttons, repeat the kick inputs during cooldowns,
test a four-bar rejection, let the timer expire and detonate early.
The close-range case checks the landing and explosion separately.
At low life the explosion leaves one point.

All 3,450 sampled owner updates matched the reference. The first build
had 12 incorrect projectile launches out of 56. The left-facing kart,
walking bomb and planes mirrored intermediate X assignments, and
rounding the plane’s Y before including the floor also changed its height.
Applying the facing once per record and evaluating absolute Y in world
coordinates matched all 56 launches in a separate test build. The
reference uses the observed view edges and hit pauses. It checks the
initial projectile positions, velocities and damage descriptors.
Later projectile trades, assist behavior and live presentation remain open.

## Valentine’s revival and counter

The [revival comparison](../scripts/original_revivals.py) runs the
installed game's command checks, reserve ranking, box transforms,
overlap tests and health assignments. With both teammates down, A1
checks the second fallen reserve first and A2 checks the first one.
A missed first attempt can reach the other teammate one tick later.

The [roster trials](../tests/movement_moves_test.cpp) cover 18 fallen
fighters, two player slots, both directions, both buttons and four
placements. The original agreed on 576 cases and 19,776 box pairs.
There were 432 revivals, including 144 on the second check, and 144
misses. A successful contact restored 4,766 of 14,300 life after
rounding and set 25 ticks of hitstop.

The [match tests](../tests/valentine_moves_test.cpp) also cover a
knocked-out point, an assist knockout, a restore from a saved frame,
tagging the restored teammate in, solo use and insufficient meter.
Countervenom caught a point strike and a Parasoul assist strike. The
ordinary tear did not trigger it. Other incoming projectiles, unusual
knockout poses and complete match timing remain open.

## Circular inputs

The [rotation comparison](../scripts/original_rotations.py) runs
004a3810 from the installed executable for each fresh direction. The
counter survives move changes and ignores same-tick command rescans.
Its sign is relative to facing. A skipped sector is allowed. A bigger
jump or a reversal clears progress. A held direction and a return to
neutral expire at different times.

Cerebella previously scanned the last 30 inputs for a circle. Fukua,
Beowulf and Umbrella received a zero in slot 23. The shared counter now
feeds their original jump, throw and taunt conditions. A continuous
4,096-sample stream checked the three signed counters and the output,
including saturation and side switches. The standing command tests use
0046dc00 to check the three light punch and light kick orders in either
direction. They include partial circles, reversals, neutral gaps, held
directions, staggered taps and insufficient meter.

| Fighter | Move | Original command checks | Accepted |
| --- | --- | ---: | ---: |
| Cerebella | Ultimate Showstopper | 4,752 | 672 |
| Fukua | SuperThrow | 4,752 | 672 |
| Beowulf | Level-three grab | 4,752 | 672 |
| Umbrella | Standing taunt | 2,376 | 672 |

The [controller tests](../tests/movement_moves_test.cpp) also exercise
both player slots and both facings through the match input handler.
They check immediate and delayed inputs, expiry, meter and recovery on a
miss. The optional single-button shortcut and team super entries require
separate checks.

## Fukua’s five-bar throw

The [throw comparison](../scripts/original_throw.py) follows the native
record clock, script dispatcher, command predicates and flat-stage
movement. All 18 opponents were tested in both player slots and both
facings. The 72 successful attempts produced 5,448 flight samples.
The controller input ends on tick zero. In these close-range trials
the first active frame makes contact.

| Tick | Event |
| ---: | --- |
| 5 | The move spends five bars. |
| 61 | The catch adds one hit and starts its first record on contact. |
| 84 | Fukua lowers her origin by 38 units with floor collision off. |
| 86 | The opponent is released from pose 21. Their own gravity sets the launch speed. |
| 110 | Child 0 begins watching for the opponent to land. |
| 118 | Fukua returns to her saved height. |
| 222 | The owner returns to standing. |

On the landing tick, child 0 spawns child 1. The first contact has zero
damage. Four ticks later the second descriptor has 3,000 base damage
and raises the victim’s scaling to 2. The fixture shows two counted hits
including the catch. A shared correction now resolves the defender’s
vertical motion in stage coordinates before subtracting the floor.

The comparison starts at the observed attachment position. Horizontal
movement uses the preceding position after body separation. The push
itself, full match timing, the other team ratios and corner placements
are outside this measurement. The [Fukua tests](../tests/fukua_moves_test.cpp)
also restore during the lift and replay through recovery. Forcing an
interruption before the release cancels the follow-up. Once the landing
controller exists it survives an interruption. Those forced calls test
cleanup independently of whether a competing attack could hit Fukua.

## Buffered follow-ups

The original record evaluator at `0049a7f0` runs another command scan
when a record sets slot 3A. The input history stays on the same tick.
The scan at `004985c0` sees conditions set by the record, and the next
pass through `00499980` can change the move before the next visible pose.
Previously the affected fighter adapters waited for the next tick. That
discarded the earliest eligible button press and delayed later ones.

The [input test](../tests/movement_moves_test.cpp) uses the live player
controls. [The comparison](../scripts/original_followups.py) runs the
installed record clocks, relevant assignments, duration variants, button
matcher and link selection. It predicts the follow-up, first eligible
tick, recovery and Bang emissions. The previous build missed 100 inputs
and delayed 634. The corrected test matched all 5,314 sequences, including
2,190 accepted inputs.

| Fighter | Input sequence | Trials | Previously missed | Previously late |
| --- | --- | ---: | ---: | ---: |
| Peacock | Heavy Bang into second and third shots | 2,544 | 48 | 384 |
| Parasoul | Standing heavy punch again | 208 | 4 | 20 |
| Painwheel | Forward heavy kick through the fourth kick | 624 | 12 | 24 |
| Valentine | Standing heavy kick string and crouching light kick | 306 | 6 | 30 |
| Eliza | Standing heavy punch string and heavy kick | 306 | 6 | 30 |
| Annie | Standing heavy punch again | 102 | 2 | 10 |
| Umbrella | Standing medium punch across all 11 Training Hunger levels | 1,122 | 22 | 110 |
| Marie | Crouching light punch again | 102 | 0 | 26 |

Peacock starts with down, down-forward, forward plus heavy punch. A new
heavy punch at tick 20 can enter Fire2 on tick 28 and emit on tick 34.
From a second press on tick 30, a new press on tick 38 can enter Fire3
on tick 46 and emit on tick 52. The cases cover taps and holds, both
player slots, both directions and a hit, guard or jump over the first
shot. The hit outcomes are host setup checks. Bang has no direct link to
George in these records. The earlier George test isolates his conditional
launch independently of command availability.

The normal tests keep the opponent out of range to separate buffered
commands from links granted by contact. Parasoul and Painwheel cover both
player slots. The other five normal tests cover both directions as the
first player. Umbrella's second press opens on tick 25, 16, 19 or 21
depending on Hunger. Marie can also set a flag with a second press before
the ordinary buffer. These tests do not cover all intermediate records,
other move choices or full match timing.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --followups | Set-Content -Encoding utf8 build/followups.trace
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --followups-trace build/followups.trace
```

## Charge timing

The [input matcher](../src/foit_script.cpp) now includes the last held
sample on the window boundary. At 0046dd60 the original checks the
remaining hold against the inclusive limit and wraps the input ring.
An uninterrupted hold of 36 ticks followed by a 12-tick gap can still
start the tested moves. A hold of 35 ticks or a gap of 13 fails in the
straight release fixture. These limits apply to that input sequence.

Parasoul's Napalm Shot and Egret links also read the second
palette effect timer (slot 4c). A missing slot made valid alternatives fail as unknown. A new Parasoul now has
the original zero initial value. Of 17,496 Parasoul checks, the previous
build disagreed on 2,256. Initializing the slot fixed 1,824. The hold
boundary accounted for the remaining 432.

The [original matcher](../scripts/original_charges.py) exercises 21
moves on four fighters. Each move has 1,944 cases covering both facings,
six direction sequences, six hold lengths, nine delays and three button
states. The [combat test](../tests/movement_moves_test.cpp) also replays
504 inputs through the normal fight update. This catches a different
class of error, such as reading a release on the wrong tick. The live
inputs use the same direction and button masks as keyboard play.

| Fighter | Moves | Original accepted | Original rejected |
| --- | ---: | ---: | ---: |
| Parasoul | 9 | 4,080 | 13,416 |
| Big Band | 6 | 2,400 | 9,264 |
| Cerebella | 3 | 1,200 | 4,632 |
| Umbrella | 3 | 1,152 | 4,680 |
| Total | 21 | 8,832 | 31,992 |

All 40,824 isolated decisions matched. For shared startup animations
the test checks the strength selected by the command. Changing direction
during a side switch, landing, assist entry and hitstop still need
separate full-match checks.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --charges | Set-Content -Encoding utf8 build/charges.trace
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --charges-trace build/charges.trace
```

## Air attacks at the floor

The original uses a signed offset in slot 8e for ground contact. Umbrella
can still be airborne with her origin 13.5 units below the stage. Peacock
and Fukua can have a tiny positive height after touching down. The host
now keeps the stage contact marker separate from the height used to draw
the sprite and place its boxes. At 0049c840 the last step of travel on
both axes stops at the floor. The order of single-precision operations
in 004b6020 matters on this step. A move change clears the offset.

The attack record runs before that step. Filia's jumping heavy kick can
reverse her descent on the input tick. The host now applies its vertical
speed in time and preserves the landing pose through collision. A separate
test covers Umbrella's standing heavy kick at three starting distances.

The [reference runner](../scripts/original_floor.py) ran 25,920 ordinary
motion cases and 38,896 flat-floor cases. For jumping normals, each trial
starts at the measured input position and velocity. It uses the installed
record clock, motion assignments, conditions and contact code to compute
the rest of the approach. All 6,402 samples agreed on position, vertical
velocity, offset, landing tick, move and sprite. These 1,296 trials cover
six normals per fighter, three jump directions, two heights and both
facings, with default resources and an opponent out of range.

The [host tests](../tests/movement_moves_test.cpp) also probed guard
on the next three ticks. The first two stayed locked. Of 1,296 trials,
1,278 could guard on the third tick. Annie's j.HK at either height
and j.MK at the higher input account for the other 18. These guard checks
do not test the original guard routine. Slopes, contact during descent, held branches
and full match timing need separate coverage.

### Stage height and recovery

All 34 installed stage definitions specify a BottomClearance of 64.
The original loader reads it at 004b2500 and 004b57f0 appends a floor
that extends a million units beyond each side. The last step of the
native collision routine adds the clipped displacement to the world
height. The host now converts to relative height after this sum. The
comparison uses the installed height plus synthetic heights 0, 145 and
210 to distinguish these operations.

With Double moving 20 horizontally and descending the final 15 units
of light Hornet Bomber, adding the clipped step to a relative height of
15 left a residual of 0.0000009536743164. On the next frame the stage
lost contact and the slide could never reach recovery. At a world height
of 79 the same addition gives 64 exactly. [Double's test](../tests/double_moves_test.cpp)
checks the last descending pose, continued ground contact and the slide
into recovery. [Cerebella's test](../tests/cerebella_moves_test.cpp)
checks the actual signed offsets, including −135 on jumping light punch
and −33 on jumping medium punch.

## Landing inputs

A landing can include several immediate records. 00498ae0 can scan
commands again when slot 3a is set. The host used to wait for the first
visible pose of recovery. The [input handler](../src/main_menu.cpp)
now evaluates the final marker and the recovery entry before checking
the new edge. Filia's adapter preserves the last descent sprite on
touchdown, then shows sprites 113 and 114 before the next attack.
Her landing timer participates in the rollback checksum.

The [reference comparison](../scripts/original_landings.py) runs the
original record clock at 0049a0c1, expression handler at 004918c0 and
input matcher at 0046dc00. It starts at the grounded landing marker
with downward velocity and a specified travel direction. This isolates
the first available action from the jump trajectory.

The [live test](../tests/movement_moves_test.cpp) jumps from neutral,
forward and backward in both facings with all 18 fighters. It checks
six standing and six crouching attacks plus both ground throws on
each of the next five ticks. The original and reconstruction agreed
on 7,560 decisions, including the chosen move and throw direction.
Parasoul's forward and backward landings allow an attack on tick one.
The other cases allow it on tick three. The accepted counts by tick
were 56, 56, 1,512, 1,512 and 1,512.

A further 432 neutral-jump replays hold a button from tick one or two
through tick four and release it. No stale press starts an attack.
Robo-Fortune's attack dispatcher previously excluded throws by cutting
off the move range at 140. Eight additional replays verify that LP+LK
enters a ground or air throw from both directions and facings.

These tests use jumps with no prior attack or hit. They leave landing
during an attack, command buffering across actions and interrupted
recovery for separate tests.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --landings | Set-Content -Encoding utf8 build/landings.trace
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --landings-trace build/landings.trace
```

## Team supers

The old handoff recognized only a reserve Robo-Fortune and asked her
standing move table which attack to start. The original has 229 command
entries across the roster in `Offscreen_Idle_Loop`, including alternate
input patterns. Their meter requirements can differ from standing moves.
The reserve checks the point's state through operand 0x19, which follows
the enemy relation twice in 0048bec0.

The [host](../src/main_menu.cpp) now tests those commands with the current
press or release and the previous input history. Only a successful match
changes the active slot. It preserves life, palette assignment, fractional
meter and live Filia projectiles. The selected `DHC` entry sets slot a9.
Its leap and landing run through the character's own records. The
`DHC_EndBranch` transition chooses the super. Its startup owns the meter
deduction, including the reduced cost for a level three. Rollback includes
the pending entry.

### Input and movement comparisons

The [x86 check](../scripts/original_sequels.py) evaluates 11,448 inputs.
Both facings, forward and backward quarter-circles, forward/down/diagonal
motions, five button combinations, press, release and held buttons are
included. Selected runs vary team position, super state, hit and capture
flags, chain length, pose flags and timer. All 1,932 accepted and 9,516
rejected cases agreed, including the selected reserve command. A command
entry can remain unselected. This does not verify every alternate motion.

For each of 72 replays, 0049b16c runs the original launch expressions and
reverses local velocity on the facing change. 0049ba6c advances the 20
airborne steps. The inputs are the observed origin and visible camera
edges at launch, the character's gravity and a reset floor height. All
1,512 samples matched in position and velocity at binary32 precision,
including clamped landings by the wall. The comparison clips negative
height to zero. It does not independently calculate the camera bounds,
the initial hidden frames, the outgoing exit or the retail cancel window.

### Live replays

The [fight tests](../tests/movement_moves_test.cpp) route Gregor into one
super on each of the 18 reserves. They cover both player slots and both
facings. One side begins at X 400 or 1,300, the other at 150 or 1,550.
The incoming fighter starts the super 28 ticks after the command in these
fixtures. The test checks the health slot and 0.5 remaining meter after
both supers. All 72 reloads from mid-leap reproduce the final checksum.

A three-member test routes Filia into Robo-Fortune and then Parasoul's
Silent Scope. A defeated middle reserve is skipped. Parasoul's level
three fails with 199.5 meter and succeeds with 200.5, leaving 0.5.
When Filia hands off during Tricobezoar, the projectile used to stay
at age two through tick 350. It now waits through the super flash, then
moves again and exits the stage. The test covers both facings.

The runtime still gates the handoff on the active super outside the
freeze. The first and last eligible retail ticks, resource persistence on
return, simultaneous assists, outgoing animation and other team orders
need full-match comparisons.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --sequels | Set-Content -Encoding utf8 build/sequels.trace
python -B scripts/compare-cancel-windows.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/movement-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --sequels-trace build/sequels.trace
```

## Gregor and the wall rebound

The old Filia super handler treated an existing hit reaction as a
guard. In the original, the unblocked branch at `004a0353` clears
bit 1 of byte `+366`. At `0049821f` the next script receives slot 6
set and slot 7 clear. In Gregor’s final standing hit, local horizontal
speed starts at +35. Only the guard condition changes that value to
−10. Keeping the guard value during the combo sent the victim toward
the opposite wall.

Robo-Fortune now uses the shared wall records. The turn changes the sign
of local velocity and keeps world velocity. Impact on the far wall
then changes the 35-unit speed to 28 in the returning direction.
The [comparison](../scripts/original_rebound.py) runs the original
flag update, hit scripts, record clock, conditional statements, edge
checks, motion and floor/wall clipping. All 48 launches agreed over
2,084 updates. It uses the recorded pre-step position and camera
limits. For horizontal position, 1,892 samples were compared after the
turn. The earlier samples also include point separation in the full host.
The test covers a standing opponent from launch through the wall release.

The following timing results are local input regressions. Each case
runs from both sides in both facings. A delay is the number of neutral
updates after Gregor recovers before entering the three Fenrir inputs.

| Arena width | Start gap | Tested delays that reached 15 hits | Tested delays that missed |
| ---: | ---: | --- | --- |
| 1,700 | 180 | 0 | — |
| 1,700 | 850 | 19, 20 | 0, 18, 21 |
| 3,750 | 180 | 0 | — |
| 3,750 | 850 | 18, 19, 20, 21 | 0 |

The immediate 850-unit attempt previously depended on the guard
velocity and is still exercised in `--rebound`. The reference and
rollback tests use 19 neutral updates. The mirrored replay now mirrors
the wall distances about the stage center. Both orientations retained
the 15 hits, two meter spends, release and wakeup. The 1,000-frame
network replay converged with 23 and 16 rollbacks. Comparing the
complete Fenrir link timing with a running original match remains open.

## Gregor trades

A standing heavy punch timed to reach Gregor on the same update
could interrupt the second player's super before the host processed
its attack. The descriptor remained in the installed table, but the
host selected the ordinary hit path after clearing the live super.
The collision pass now saves the outgoing super descriptor and source
state. The hurt state keeps the relation to the fighter who interrupted it.

The [trade test](../tests/movement_moves_test.cpp) uses the quarter-circle
command and a normal from each opposing fighter. Both player orders
and both facings gave 72 simultaneous contacts. Filia against Filia
dealt 450 from Gregor and 1,500 from the heavy punch in each setup.
The test checks both fighters’ hitstop, life, meter, counter scaling,
reaction and recovery. Each impact and the next 120 ticks replayed
from the prior state.

The [original comparison](../scripts/original_trades.py) checks the
two responses per trade using the observed move records and contact
timing. All 144 matched in the focused run. It supplies the two counter
flags. It does not choose which attacks overlap or establish every
possible trade window.

## Gregor into Fenrir

The [sequence diagnostic](../tests/movement_moves_test.cpp) starts Filia
850 units from the victim on a 1,700-unit stage, at X = 400, 425 or 450.
It reflects both positions around the center for the reverse direction.
It inputs Fenrir as soon as Gregor returns control. This checks 108 setups.
In the 0744f4f4 rerun there were 57 sequences with 15 hits, 21 with
14 hits and 30 with five hits. Only Annie at 425 differed in reverse.
An isolated hit script for the last Gregor contact gave local X speed
+35 for hit and −10 for block. The host currently supplies the latter
when the target was already in hitstun. Changing that flag alone broke
the known follow-up. The full wall and release sequence is unresolved.

The existing [Robo-Fortune reference](../tests/reference_moves_test.cpp)
still reaches 15 hits in both directions. The other matchups can produce
different hit counts.

After the corner update, all 108 setups completed. Robo-Fortune had 15
hits for all six starts. Across all defenders 62 runs produced 15 hits,
14 produced 14, two produced 11, and 30 ended at five hits. Mirrored hit
counts agreed except for Ms. Fortune at 400 and 425, with 14 to the right
and 15 to the left. The other matchups still need original timing traces.

In the earlier test at X = 425 every pair had the same hit count.
At 400, Ms. Fortune and
Marie had different counts in the reverse direction. The first divergent
contact in each case is a one-unit edge decision. Below, X is the world
position in the fixture before truncation. The move names refer to Filia.

| Defender | Move | Attack pose | Hurt pose | Attacker X | Defender X | Original box result |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Ms. Fortune | Gregor | 581 | 4 | 1,004.5 | 1,250 | Gap of 1 |
| Ms. Fortune | Gregor | 581 | 4 | 695.5 | 450 | Touch |
| Marie | Fenrir | 619 | 661 | 1,495.75 | 1,152 | Touch |
| Marie | Fenrir | 619 | 661 | 204.246 | 548 | Gap of 1 |

The original movement routine converted these four attacker positions
to 1,004, 695, 1,495 and 204. The [box comparison](../scripts/compare-combat-boxes.py)
now includes 312 attack and hurtbox pairs from these positions and two
later Marie poses. All pairs matched the original edge checks. This
establishes the result given those poses and coordinates. Whether the
original reaches each pose and position on the same tick is still open.

```powershell
build/parity-release/movement-moves-test.exe runtime/data02 --super-links
python -B scripts/compare-combat-boxes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/parity-release/damage-moves-test.exe --data runtime/data02 --module-dir output/native-compare-deps --report build/parity-combat-boxes.json
```
