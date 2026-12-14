# Combat runtime checks, 14 December 2026

**All 71 Windows x64 Release tests passed** in 184.39 seconds after the
[intro follow-up](#umbrella-entrances). MSVC 19.40 and Ninja built the
working tree based on `e56f8a1`. The copy in `runtime/skullgirls-main-menu.exe`
matches the build output with SHA-256
`90bb6d6524802cbfc3f56374e259e03c4b333e3540f7324daf6dc6e0235bda4f`.

The release build reads the local data02 archives. The
[Training regression](../tests/movement_moves_test.cpp) checks sequences in
the reconstructed runtime. The [collision comparison](../scripts/compare-combat-boxes.py)
runs portions of the original x86 code on the same inputs. These two checks
answer different questions. A correct box transform can still give an
incorrect hit if the game selects the wrong sprite during hitstop.

## Motion and contact

The scripted fighter adapters now select their recovery move from height and
velocity after integrating the final stun tick. Filia and Robo-Fortune also
advance vertical motion in air guard. Entering guard clears residual hit recoil.
Ordinary grounded hits retain their authored horizontal impulse and Filia
applies ground drag. Her ordinary hurt pose uses the stun timer before its
decrement, following the order in FUN_00498ae0.

Filia's third wall impact record lowers height by 30, enforces an upward
minimum of 8 and reverses incoming local velocity at 80 percent. Seven hold
ticks precede exit. The two-wall test checks the first exit displacement.
Other characters' wall reactions and captured-victim timelines need separate
comparisons.

Point fighters, assists and projectiles use the same world-box conversion.
FUN_0049e350 mirrors each box about its own integer origin, then FUN_004a1280
scales each edge and truncates it. Contact includes touching edges. A missing
pose supplies no box. The Training overlay uses the same conversion.

## Training reproduction

The original report was Filia versus Umbrella on Innsmouth Night. The regression
feeds keyboard inputs into the 60 Hz game loop with both starting orientations.

| Sequence | Verified behavior |
| --- | --- |
| Filia standing HP | 11 impact ticks, 31 hitstun ticks, 37 upward velocity, 6 horizontal recoil |
| Standing HP blocked | 19 blockstun ticks and no jump cancel |
| Standing HP on hit, tap up-forward during hitstop | Forward super jump at speed 10 and vertical speed 39 |
| Crouching MP on hit, tap up | Neutral super jump |
| Corner standing MP into HP | 550 plus 1,000 damage and the full launcher stun |
| Delayed Ringlet | One 600-damage hit, no cancel for an unrelated owner move |
| Blocked Ringlet | 100 chip damage and zero combo hits |

The roster test cycles all 18 defenders through the standing launcher, whiff,
block, air recovery, landing and Ringlet sequences. The scripted fighters also
attack Filia with light punch into medium punch during hitstop. The test checks
that a second edge cannot displace the first accepted transition. The rollback
snapshot and checksum include that decision.

The previous code left Umbrella in her standing pose during the launcher's
hitstop. Her separate Hungern child stayed visible over a hit sprite that
already contained the prop. The impact record now clears the idle selector
and clock. The replay enters sprite 818 during hitstop, advances through
records 297, 298, 299 and 300, and returns the prop to its independent
animation during air recovery. Health waits for the floor even when the
combo has already ended.

Filia's normal playback executes position writes in immediate records, including
the 57-unit step in standing HP. Normal hit scripts distinguish an unblocked
hit from a block using slots 6 and 7. A positive local velocity can pull an
opponent closer. Squigly standing MP writes +12 to the victim's local X
velocity. The old 180-unit fixture assumed two outward impulses. The revised
test checks the stored +12, its sign in world coordinates, both air follow-ups,
and a separate 360-unit whiff. Eliza's launcher also reads the distance between
the near edges of the two push boxes in slot 0x14.

Fukua's standing MP sets grounded recoil to -15. The -20 override and
14-tick stun apply when slot 7 indicates a block. The earlier replay treated
the second hit as blocked. With 24 ticks of stun on hit, the first two
impulses move Parasoul 108 units in total and standing HP steps forward 57.
The [Fukua test](../tests/fukua_moves_test.cpp) requires ten hits from
120, 180 and 201 units and a two-hit sequence from 202, in both directions.

For a separate geometry check, the original x86 routines processed all 160
attack and hurt box pairs from Fukua sprite 232 and Parasoul sprite 772.
At the positions recorded on the first active launcher tick there were 18,
1, 1 and 0 overlapping pairs respectively for each facing. That verifies the
contacts for these poses and positions. Matching the full sequence requires
a synchronized retail replay.

## Umbrella entrances

The Class Notes reproduction uses Filia on the left and Umbrella on the
right, with Wave Hi as the first entrance. The old intro test verified the
exit to gameplay and the skip button. It missed an open canopy covering
Umbrella's face during the walk and remaining over her closed umbrella.

The loader now retains the entity's default draw layer and each record's
optional override from FUN_004927d0 and FUN_0044e300. The effect player
applies matching overrides in script order. The renderer uses the relative
layers described by FUN_0058eaf0 and FUN_0058eca0 to position nested props.
Once the walking figure disappears, its last position is still available
but its old move categories are cleared. This lets the canopy's own script
remove it on the same tick.

The [entrance regression](../tests/intro_moves_test.cpp) exercises all
three variants from both sides. Tick numbers start at zero.

| Entrance | Checked behavior |
| --- | --- |
| Wave Hi | Through tick 152 the open canopy draws behind the walking figure. Both leave at tick 153. Sprites 1243 and 1244 close the prop before the combined art starts at tick 160. |
| Snack | The extra idle loop uses all six Hungern sprites. Each stays in sync with its two matching body poses even when the players have different frame durations. |
| Float Down | The initial offset is mirrored around the spawner. The visible camera top controls the descent and the landing is checked against the fighter's starting position. |

The original frame override in FUN_0049a7f0 reads slot 0x8b only for moves
tagged `UseAltFramesFrameOverride`. The runtime now follows this one-based
cursor for the attached prop during an intro and ordinary gameplay.

The Direct3D replay on Class Notes showed the open canopy behind Umbrella
and a single closed umbrella as she waved. The checks cover the reported
overlap and selected handoffs. They do not establish every character's
render order or frame timing against a synchronized original recording.

## Camera and scenery

The loader decodes the four character bounds following the move table in
FUN_004927d0. They replace estimates from idle art. The zoomed camera tracks
the lower fighter and tests the upper bound separately. An extra fit rule for
tall fighters protects the grounded fighter during zoom interpolation.

The night stage now uses the mesh inverse bind matrices, skeleton parent
indices and idle pose samples for six meshes. The stage test checks the
building span, sample count, pause and loop. The Direct3D replay covered
the left corner, center and right corner. Other stages retain their prior
mesh paths.

## Comparing collision against the installed executable

The comparison uses the local x86 executable with SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Run from the project directory with the release tests built and the same
Python dependencies used for the movement comparison.

```powershell
python scripts/compare-combat-boxes.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --data ../steamapps/common/Skullgirls/data02 --runner build/parity-release/damage-moves-test.exe --module-dir output/native-compare-deps --report build/parity-combat-boxes.json
```

The comparison samples every 29th attack, hurt and push rectangle per
character at three scales and both facings. It runs the original transform
and the overlap decision at 0049e9ed. An 8-by-8 target touches each of the
four edges in turn. The same test repeats with a one-unit gap. All 44,010
transforms and 352,080 edge decisions agreed with the installed executable.

| Box type | Transforms | Edge decisions | Differences |
| --- | ---: | ---: | ---: |
| Attack | 1,782 | 14,256 | 0 |
| Hurt | 38,232 | 305,856 | 0 |
| Push | 3,996 | 31,968 | 0 |

The [eight other comparisons](encounter-comparison.md) matched 137,518 cases
in this build, including 25,920 movement calculations without floor or wall
clipping. The other cases cover damage, capture and contact expressions,
attachment geometry, meter, numeric slots and palettes.

These checks do not establish full-match parity. Remaining comparisons
include contact ordering during trades, simultaneous projectiles, exact
knockdown and wake-up timing per character, guard interactions with assists,
stage camera easing and cross-ups. The existing Gregor into Fenrir replay
still uses a separate super reaction path. Replacing its final impulse
with the isolated normal-hit rule dropped the 15-hit reference sequence
in a diagnostic run. Its fifth contact needs a synchronized original trace
to establish the correct facing and follow-up timing.

## Cancel conditions

Filia publishes hit, block and total contact counts to slots 1 through 3.
Move startup and interruption clear them. A delayed Ringlet can register a
cancel contact only for its originating attack instance. Mixed contacts are
covered in damage-moves-test.

The [team super update](projectiles-and-menu-2026-12-14.md#team-supers)
checks each reserve's offscreen command links and plays its incoming
leap. Meter is spent by the selected super. The Versus regression starts
Gregor at three bars and requires Robo-Fortune to take over with one
bar left. The provisional window uses the active super outside super
freeze. Retail timing and the outgoing fighter's exit still need checking.
