# Filia's original combat reference

The [comparison runner](filia-comparison.md) supplies an initial position and
two sequences of held input masks. The offline reference builds its own state
and advances it one tick at a time. It never reads a combat trace from the
program under test. It does share the project's static FOIT decoder, so a
decoder error could affect both results.

## Running the original alone

From the repository root, build the metadata exporter as described in the
[setup instructions](filia-comparison.md). Then run the regression suite.

```powershell
python -B tests/filia_original.py -v
```

The suite accepts `--exe`, `--dump`, `--data` and `--modules` paths. It needs
the local executable, matching archive, `pefile` and `unicorn`. It does not
start the installed game, access a running process or run `filia-trace`.
The executable and archive hashes in `scripts/filia_reference.py` identify
the supported build. The exporter returns the normal move table and two
additional tables indexed by one-based pose minus one.

| Export | Contents |
| --- | --- |
| `--boxes` | Local attack, hurt and push rectangles in engine order |
| `--points` | Sprite origin, primary-layer offset and named points used by throw attachments |

The tests cover a jab, a jump, Ringlet lifetime, replay reset, consumed hit
eligibility, hitstun through a super flash, Ringlet into Gregor, the last
successful and first unsuccessful throw escapes, air throw anchors, corner
carry and failure on unsupported input. They check pinned observations of
these paths. They cannot establish coverage of arbitrary matches.

## Initial state and trace

The fixture uses two solo Filias, a flat 3750 by 2000 stage, floor height 64,
15,500 life, 500 meter and neutral input history. The first point is on
team one in both facing directions. A new trial starts grounded, immediately
before the first Stand update. Typical right-facing positions are 1500 and
2280. A gap of 1300 uses 1200 and 2500. An explicit `x` overrides the first
position. The second position follows from initial facing and `gap`.

Ticks and animation records are zero-based. A row describes the state after
one completed update. `ticks_left` excludes the completed tick. Positions
use world X and height relative to the floor. Velocities use world signs and
include that update's gravity or drag. A positive ground offset can allow
negative height before the landing transition. `facing` equals 1 for right
and 0 for left.

`active` reports an installed point descriptor. `damage` is its base damage.
`eligible` also requires the armed bit and at least one attack rectangle on
the current point pose. An eligible hit can still miss or meet protection.
A descriptor can remain installed after a cancel or while frozen. A hit on
one tick disarms it at the start of the following tick. The projectile fields
describe the Ringlet or Tricobezoar object separately. Paired traces include
each side's cumulative hits and blocks, life, hitstop and the second point's
pose and motion.

## How a tick is reconstructed

Python creates the flat-stage fixture, packs pointer tables, supplies missing
engine context and schedules these original executable routines in Unicorn.
The addresses below refer to the pinned 32-bit image.

| Original code | Use in the fixture |
| --- | --- |
| `0046C440`, `0046DC00` | Button groups, chords and command predicates |
| `0049876D`, `00499EF5` | Link selection, record clock, successor and immediate rescans |
| `004918C0`, `004984B0` | Script assignments, facing-relative offsets and flash activation |
| `0049ACD8`, `00498B07` | Descriptor installation, clearing and eligibility after a hit |
| `00499A61`, `00498EFF` | Hitstop countdown, then stun countdown when stop reaches zero |
| `0049BA6C`, `0049C840`, `0049C7B0` | Motion, stage contact and propagation of linked displacement |
| `0057F150`, `0049BC5C` | Camera tracking, flat-stage limits and edge flags |
| `0049E350`, `0049D2B0` | Rectangle transformation and point separation |
| `0049E470`, `004983DA` | Contact, incoming hit state and direction to the last attacker |
| `004978C0`, `0049DD80`, `00497850` | Victim position and pose, damage calculation and release |

For a super flash, the actor update uses the preceding mask. The stage
publishes the new mask before checking contact. Existing children such as
Ringlet pause during those masked updates. Independently running children
continue through their owner's ordinary hitstop.

On a successful throw the engine creates attachment links and immediately
rescans the owner. The first resulting displacement is pending until the next
point movement pass. While linked, the victim receives the owner's requested
displacement even when the camera clips the owner. A negative pose selector
places the victim one last time and unlinks before the owner moves. Hit and
damage markers are separate events. The [Fenrir continuation](filia-fenrir.md)
handles the bite and ensuing recovery.

## Testing the pre-round introductions

The six intro entries in the [inventory](filia-inventory.md) use a separate
fixture. From the repository root with local data available, run these
commands in a configured build tree.

```powershell
cmake --build build/filia-parity --target skullgirls-foit-dump filia-intro-trace intro-moves-test
python -B scripts/filia_intro.py --build build/filia-parity --seed 0 --seed 1 --report build/filia-parity/intro-report.json
ctest --test-dir build/filia-parity -R '^intro-moves$' --output-on-failure
```

The Python comparison starts both implementations at IntroPose, move 516.
The two implementations receive the same held buttons and initial random
seed. Each trial follows one fighter through the first ordinary Stand
record. It adds neutral ticks if an intro outlasts the input stream. In
the original, the test feeds the pre-round clock to `0059C622` and lets the
native selector and scripts choose the clip. The C++ runner uses the menu's
Filia selection helper and authored FOIT playback. Each direction runs once
per player slot, so the six input sequences yield twelve cases per seed.
Omitting `--seed` selects zero.

Each frame compares the move, record, remaining time, pose, facing, position,
horizontal scale, choice and Hat rolls, extra idle count and completion
signal. The Trip proxy and Bow hat use their own record clock, pose, scale,
position and horizontal velocity. The test checks that the selected move
and its active clip were reached. A different field or length fails the run.
Two seeds, 0 and 1, matched for 24 cases with 5,692 fighter ticks and 456
child ticks. This measures one isolated actor at a time. A full match may
consume random draws elsewhere. The separate `intro-moves-test` exercises the
menu, including both players together, input release, skipping, child
objects and returning to gameplay. Neither test compares rendered pixels.

In local play with **Filia Intro** set to **Cycle**, press and hold an attack
during stage loading. Light selects Trip, medium selects Bow and heavy
selects Hat. A released button leaves the normal cycle in place. The game
discards the loading input before gameplay. A fresh attack during the
presentation still skips it. Fixed choices and Off take priority.

## Boundaries

Whiff-only probes use an inert out-of-range opponent. Paired probes simulate
both points. The harness covers selected moves, reactions, one projectile at
a time, and first-player throw captures. It stops at unmodeled transitions
such as simultaneous strikes, overlapping projectiles, a second-player super
flash or input during Fenrir's constrained recovery. A checked prefix cannot
pass an incomplete trial.

Seeded recovery probes explicitly start at a chosen dispatcher with the
required state. They check command acceptance and subsequent recovery.
They leave the natural route into that state untested. The comparison
report lists the fields used for its verdict. The TSV also contains
diagnostics such as meter and combo counters. These extra values, the
opponent's exact record clock, camera coordinates and projectile animation
poses are outside the combat comparison. The `--check-order` option repeats
the C++ batch in reverse order. The original-only suite checks reset
independence with a separate Ringlet trial.

The replay does not reproduce a complete original match loop. It omits
presentation callbacks, stages with additional collision surfaces, team
management, network play and unrelated visual effects. Results describe the
specified inputs, fixture and exported fields. A discrepancy can also mean
that the fixture needs correction. Verify the original instructions and
their call order before changing gameplay to follow a trace.
