# Filia first pass

First-pass comparisons cover Filia in isolation, Filia against Filia, and Filia teams. Add an opponent to the acceptance set only once that character has a completed pass. Until then, keep other matchups in separate reports. [Character parity](../CHARACTER_PARITY.md) records the current opponent pool.

The comparison tool runs two implementations from the same practice inputs. The first uses the game's original x86 routines in an offline Unicorn instance. The second is a single headless build of the local practice mode. It loads animation and collision metadata once and resets the match between input streams. Neither runner needs an open game window.

## Local setup

Use the same original Windows executable and character archive for every comparison. `scripts/filia_reference.py` pins their SHA-256 digests and rejects different versions. The executable, game data and local traces stay out of source control.

The examples use a Visual Studio developer shell, Ninja and Python 3.10 or newer. Install `pefile` and `unicorn` in the active Python environment or pass their location via `--modules`.

```powershell
cmake -S . -B build/filia-parity -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build/filia-parity --target skullgirls-foit-dump filia-trace filia-intro-trace
python -B scripts/verify-filia.py --fresh --jobs 3
```

Use `--jobs` to run uncached cases concurrently. Each worker loads its own original executable and emulator. The default uses one worker. The C++ runner always batches the cases into a single process per playback order.

`verify-filia.py` runs the following checks and writes `summary.json` in the results directory. It returns a failure if any group fails. It also rejects a passing combat comparison if a normal missed its intended contact, if the guard outcome was wrong, or if a completed throw had the wrong number of hits. For the 36 normal whiffs and six missed throws, it checks the practice log for accidental hits and blocks. The separate fixtures measure different parts of the same moves, so their totals overlap.

| Check | What the report verifies |
| --- | --- |
| Original reference | 13 checks on the [x86 fixture](filia-original-reference.md), including reset behavior, immediate transitions, input handling and Tricobezoar expiry |
| Combat | 572 streams from neutral and 50 prepared recovery streams covering 99,792 ticks, including mirrored inputs and reversed execution order |
| Reserve supers | Six transitions out of Gregor, the incoming super, its meter debit and 21 movement ticks per handoff |
| Team | 32 assist, tag and Stunt Double selectors, including 136 outgoing tag frames |
| Named assists | 27 configured actions in both directions, including taunt, with 2,676 ticks from landing through recovery |
| Assist throws | 12 close-range forward and back throws across 972 ticks, including the last successful tech and first late attempt |
| Assist strikes | 48 trials of all 12 standing and crouching normals on hit and on block, both facings, through first contact |
| Intro | Trip, Hat and Bow on each side and facing for two random seeds, including the moving prop |

The separate [Fenrir comparison](filia-fenrir.md) uses Robo-Fortune. Build `reference-moves-test` and pass `--cross-roster` to include its 96 spacing and timing probes. Use a different `--out` directory to preserve the first-pass report.

The default layout puts the checkout beside `steamapps`, with the game executable at `../steamapps/common/Skullgirls/SkullGirls.exe` and local data in `runtime/data02`. Override these with `--exe` and `--data`. For another build tree pass the directory containing the executables with `--build`.

## Replaying a single issue

To iterate on one problem, rebuild `filia-trace` after editing gameplay code. Keep the same reference and inputs while debugging. The cache keys cover the input row, reference programs, game image, archive, decoder and dependency versions. The C++ simulation always runs again. `--fresh` bypasses the cache. `--check-order` repeats the C++ batch backwards and rejects any frame that depends on which case ran before it.

```powershell
cmake --build build/filia-parity --target filia-trace
python -B scripts/compare-filia.py --category close --category block --out build/filia-parity/contact
python -B scripts/compare-filia.py --filter '^j-mp[.]close[.]r$' --out build/filia-parity/jmp
```

## Reading a report

The default report lives in `build/filia-parity/results/report.json`. Its `results` entries give the number of checked frames, target move and observed moves. The first mismatch includes both snapshots and the preceding inputs. Each difference is an ordered pair of original and recomp values. Floats compare at single precision, with signed zeros treated as equal.

| Status | Meaning |
| --- | --- |
| `matched` | The original reached the requested move and every sampled field matched through the end of the input stream. |
| `different` | At least one checked frame differed. An unsupported later step is reported separately in the same entry. |
| `unsupported` | The reference stopped at a feature it could not model. The checked prefix alone cannot pass the case. |
| `unreached` | The original never entered the requested move. Review the starting state and the input sequence. |

A successful run exits with code 0. A discrepancy exits with 1. Incomplete coverage without a detected discrepancy exits with 2. Bad data, missing files, malformed traces and execution errors fail the run.

The same output directory contains `inputs.jsonl`, `recomp.tsv` and `reference.json`. Keep `inputs.jsonl` for a specific reproduction and replay it with `--cases`. Each line represents one two-player stream. Tick 0 is the first gameplay tick after reset. The two masks on each tick are absolute held inputs, including on the left-facing side. Direction bits are left 1, right 2, down 4 and up 8. Punch bits are 16, 32 and 64. Kick bits are 128, 256 and 512.

Use the optional integer `x` to place the first fighter near a wall. The second starts at `x + gap` when facing right and `x - gap` when facing left. Both starts must fit on the 3750-unit practice stage. An explicit `x` selects the paired reference.

`recovery_source` starts both implementations at the requested recovery dispatcher before its first record. The near burst probe measures the attack and its victim. The far probe isolates the burst's own animation. These starts assume the right to burst, roll or dash is already available.

For a reserve super, the practice fixture starts a real Gregor and waits for its freeze to clear. The original selector starts with an active super and the corresponding 400 units of shared meter. The original jump uses the entry position and view limits recorded by the host. This verifies movement given those edges. The check does not independently measure the camera or the exact frame the original opens the handoff window.

The named assists start at the grounded dispatcher. The 54 action comparisons allow attacks to miss. The separate throw tests require a real capture on tick 7. The friendly lead stays clear of the opponent's escape path and walks back before the throw lands. These checks end at the transition into departure. Strike tests compare positions, poses, facing, life, hitstop and reaction velocity through the first contact. Incoming travel, collisions with the friendly point, later assist hits and the full departure animation need their own checks.

## What is measured

The reference and the game share the local FOIT data decoder. The oracle executes selected original routines for inputs, move selection, script conditions, animation timing, physics and supported contacts. Python recreates the surrounding match state. The C++ trace reads the live point fighters after each practice tick. Where the host stores time as a movement clock, the observer translates that clock back to the visible FOIT move and record. A missing mapping is -1.

The field `active` means a hit descriptor is installed. The field `eligible` additionally checks whether that strike is armed on a pose with attack boxes. A hit still requires a valid target, overlap and appropriate protection. `damage` is the descriptor's base value. Paired cases also measure remaining life, hitstop and the second fighter's movement and pose. Extra HUD, camera and projectile counters in the TSV help isolate faults. Only fields returned by the reference contribute to the verdict.

See [the command inventory](filia-inventory.md) for generated coverage and [the Fenrir verifier](filia-fenrir.md) for the separate capture checks. Passing this set does not establish equivalence for arbitrary inputs, every team composition, every stage boundary, rendering or online play.
