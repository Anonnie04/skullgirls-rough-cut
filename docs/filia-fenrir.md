# Filia's supers

## Paired input replay

With the original executable, local game data and the `filia-trace` and
`skullgirls-foit-dump` targets in place, run the following from the repository
root. Adjust `--build` to match your own build directory.

```powershell
python -B scripts/compare-filia.py --build build/filia-parity --category super --category super-spacing --category super-cancel --category super-followup --check-order --out build/filia-parity/supers
```

These probes replay both players from the first input. The original side
uses the installed game's x86 command selection, contact and movement
routines in an offline fixture. No running game or saved state is required.
Both sides consume the same frame masks. The report lists the first
difference per sequence, including the preceding inputs.

* The spacing probes exercise the boundary of each initial strike. The
  overlap at 357 units depends on facing. At 300 units the two integer X
  origins coincide on one impact, leaving Filia's pre-hit facing to decide
  which way the victim travels.
* The cancel probes issue a super command during hitstop and on selected
  startup, loop and recovery records of a special. The freeze mask in
  `+340` applies to movement on the following tick. Contact uses the new
  mask. Tricobezoar keeps moving after a hit until its viewport exit.
* The follow-up probes send a reversed Fenrir command as Gregor finishes
  crossing the opponent. They include a release on the first free tick.
* On a confirmed bite the paired fixture continues through Fenrir's
  attachment, release and recovery with neutral controls. New inputs
  during this part of the replay are reported as unsupported.

## Gregor into Fenrir against Robo-Fortune

Build `reference-moves-test` and `skullgirls-foit-dump` in the same checkout.
Run the comparison from the repository root with a local copy of the
supported Windows game. Adjust the build and data paths as needed.

```powershell
python -B scripts/original_fenrir.py --exe "../steamapps/common/Skullgirls/SkullGirls.exe" --data runtime/data02 --module-dir output/native-compare-deps --runner build/parity-release/reference-moves-test.exe --dump build/parity-release/skullgirls-foit-dump.exe
```

The script checks the executable and character archive hashes before
running the original x86 routines in Unicorn. The dependencies are
`pefile` and `unicorn`. Omit `--module-dir` if both are already installed.
`--trace FILE` accepts saved output from `reference-moves-test DATA --fenrir`
in place of `--runner`. Use `--report FILE` to save the JSON comparison.
A mismatch or an incomplete sequence fails the command.

### Coverage

The C++ test sends Gregor Samson followed by Fenrir Drive against
Robo-Fortune from both player slots, facing each way, on arenas 1,700
and 3,750 units wide. It checks 96 combinations of spacing and delay,
including 24 missed links. Eight close-range cases also branch from a
snapshot with the victim moved outside the bite's hitbox. Those branches
must leave the victim free.

The original comparison begins at each of the 72 successful bites.
It checks the throw pose, both bodies' positions, Filia's record clock,
the damage and hit increments, and the timing of release. After release
it checks Robo-Fortune's position, velocity, animation, remaining ticks
and pose through the first standing record. Recovery steps use the
recorded camera bounds and the position after the preceding body
separation. The comparison observes each step before the next separation.

The input sequence, original hit eligibility, pre-bite damage, initial
position, subpixel remainder, combo scale and camera trajectory are
fixture inputs. A pass covers the attached pair and the unopposed
recovery in this matchup. It does not establish the original game's
input window, earlier contacts, body separation, other victims or
interactive recovery options.

### Original behavior

* `004978c0` selects the victim's fourth `Throw_Stun` record. Robo-Fortune
  uses pose 795 with zero horizontal scale, so she is hidden during
  the bite. The signed offset in slot `71` is -100 during the dive.
* `0049c7b0` forwards the requested displacement to the attached body.
  `0049c840` shortens Filia's last diagonal step when she meets the
  floor. The victim remains attached across the floor boundary.
* The landing record supplies a negative selector, a -500 offset and
  local velocities of -18 on each axis. `00497850` breaks the link and
  restores clipping. The victim's own throw exit dispatches reaction 7
  at the floor. Immediate records can select another animation before
  the next displayed frame.
* In this fixture Filia releases 49 ticks after the catch. Robo-Fortune
  reaches the first standing record 116 ticks after release. The combo
  finishes with 15 hits and 4,524 damage.
