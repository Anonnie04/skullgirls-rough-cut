# Encounter and results audit, 14 December 2026

This audit covers the Windows x64 Release working tree based on `e56f8a1`. The
installed Windows game supplied the x86 reference code and data. The Preview 7
packages predate these changes.

**All 70 registered CTest cases passed** in 270.69 seconds on the encounter
build, before the [combat follow-up](combat-runtime-2026-12-14.md).
The build used MSVC 19.40, Ninja and the installed
`data02` directory. The initial five failures and their fixes are
[recorded below](#regression-findings).

At that point, `runtime/skullgirls-main-menu.exe` matched the CMake output byte
for byte, with SHA-256
`fe98e781a8c71b71e934bdee78a031c0028b90175ce731ff0cb36a4b7ca00570`.

## Story

Single Player → Story Mode now starts all 129 fights in the 18 selectable
routes. They reference 117 distinct INI files. The old preview stopped at 19
BossMarie appearances and six additional fights with modified resources.
Marie opens with the boss under player control. The other 18 boss appearances
use the CPU. Each route now proceeds through those encounters.

Space or Z advances a line. Enter skips cinematics and pauses a fight.
After the result delay a win advances to the next node. After a loss or
draw, confirm to retry the same fight. Escape during play exits the route.
The [Story regression](../tests/story_moves_test.cpp) exercises the menu,
pause, retry, draw, victory, input during loading, boss handoff and load errors.
It forces KOs for the progression checks.

The [encounter reader](../src/encounter.hpp) follows the slot and team
assignments in `FUN_005ab1f0`. It keeps the selected protagonist when the
file omits player one. A health multiplier belongs to the preceding fighter
and starting super belongs to the side. The setup in `FUN_0058a190` raises the
maximum life of boosted fighters and keeps the normal maximum for a fighter
starting at half health. For example, Annie's fifth fight starts her point at
21,450 and each reserve at 7,150 with a 14,300 maximum. Final Filia starts
with 42,900 life, five stocks and an unlimited clock.

In the ordinary offline setup, `MatchLength -1` uses the selected limit,
`-2` gives the standard 99 count and `0` disables the limit. A positive
limit starts at 125 ticks per count minus one tick. The separate Marie 300%
encounter uses the file under `arcade/extras`, which specifies `-2` and
retains the selected difficulty.

The [all-fights traversal](../tests/story_roster_moves_test.cpp) loaded each
fight, checked its teams, palettes, stage, assists and resources, then ran
60 simulation ticks with the CPU. The [comparison script](../scripts/compare-encounter-starts.py)
independently reads the route positions and overrides from `core.gfs` and
executes `0x0058a36f` through the boundary at `0x0058a7ba` in the original
executable under Unicorn. It supplies false results for the lobby and forced
timer predicates and shares the 99-count setting and base life inputs with
the test. The clock, point meter on both teams, current life, recoverable
life and maximum life agreed across **129 fights and 283 fighter slots**.
The script compares the numeric setup only. Base life, team scaling and
later simulation do not receive an independent check from this block.
As a negative control, changing the clock, point meter and reserve life
in a separate log produced three mismatches. Replacing a fight filename
with another valid encounter failed the route check.

### Assists

The [FOIT reader](../src/foit.cpp) pairs version 9 command labels and signed
placement offsets with the outgoing links of `Assist_Called_DoAction` in
file order. Duplicate labels use the first case-sensitive match as in
`FUN_00450dd0`. All 29 Story assignments across 13 encounters resolve.
The gameplay check for Annie's fifth fight resolves Heavy Brass Knuckles to
move 179 with offset −180. The offset is currently relative to facing.
Live placement, timing and transitions still need a retail trace.

## Challenges

Training → Challenges lists all 26 installed entries. Select with Up and
Down, then press Enter. Some entries allow a team choice. Others assign
both sides, including per-slot colors and assists. S at results returns to
the list. A win adds the challenge key once to `rough-cut-challenges.txt`
beside the Rough Cut preferences and marks the entry when the list reopens.
This file is separate from retail saves.

The [challenge reader](../src/arcade_run.hpp) uses the installed
`ui/config/MainMenu/challenges.ini`. The following comparisons guided
the [runtime](../src/arcade_menu.inc).

| Original routine | Behavior implemented |
| --- | --- |
| `FUN_005aa6d0` | Apply team slots, colors, assist choices, starting resources, stage and opponent script. |
| `FUN_005a9fe0` | Block specified move categories, carry fractional life changes of 3.2 per eligible tick, regenerate meter by 0.1, and hold configured meter where requested. |
| `FUN_005a9900` | Filter damage by category and minimum combo hits while preserving hit counts. |
| `FUN_0059c150` | Surviving the clock awards Challenge 7 to player one. Timing out in a knockout challenge awards the fight to the opponent. |

The [challenge regression](../tests/challenge_moves_test.cpp) starts all 26,
checks the opponent script after 60 ticks, then shortens the clock to test
each timeout and the resulting record. It also checks selected jump and
attack locks, the twentieth-hit boundary, mixed category and hit gates,
regeneration on reserves, held meter, duplicate colors, a player-controlled
boss, and saving, reopening and deduplicating the winning record. Some
checks inject hits directly to isolate the rule. They do not exercise every
possible attack source.

The separate x86 startup comparison read team sizes, health percentages,
meter and time limits from `ui.gfs`. The test selected solo Filia for each
open team slot and kept all fixed teams. The setup block matched all 26
encounters and 83 fighter slots with the same base life assumptions as Story.
Together the two comparisons cover 155 starts and 366 fighter slots. The
Windows previews of entries 7, 16 and 26 showed the saved star, the wrapped
list of locked moves, the combo requirement and the last page of the list.
Pass `--preview` after the data directory to save those images locally.

The challenge parser in `FUN_005e7410` clamps AI levels to 1–6. The current
implementation maps those to Lua levels 0–5. The mapping still needs a live
comparison. The original stage search tries the listed worlds in order
and checks availability with `FUN_0045b220`. Challenge 15 lists
`Sound_Stage` and `River_King`. This build uses the first, which is installed
here. Fallback for a missing or locked stage remains open. Unspecified colors
default to palette one. Rule hints and controls use the development layout.

## Local Versus

The completed-match menu uses the installed labels for Play Again, Change
Characters, Change Stage and Return to Main Menu. Use Up and Down, then Enter,
A or Z. Player two can use I and K, then F or V. R rematches, S opens character
selection and Escape exits. Between rounds, Enter retains the score.

Change Stage highlights the actual stage and variant, including after Random.
Cancel restores the prior result and selection. Confirming keeps both teams
and palettes, resets the score and starts the new intro. The
[Versus test](../tests/versus_moves_test.cpp) checks the result delay, wrap,
both keyboard layouts, simulated controller input, stage change and cancel.
The Windows result screen was also rendered and inspected at 1280 × 720.

## Reference and scope

All 17 GFS archives in the runtime's `data02` directory matched the
installed game and the runtime manifest by name, size and SHA-256
(7,604,127,586 bytes total). The table lists the three archives used for
the encounter comparison. The executable hash matches the decompiler listing.

| Input | SHA-256 |
| --- | --- |
| SkullGirls.exe | `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509` |
| core.gfs | `f147e670d6de460ea4b7ddf4753eb55dce1001e28493a2fd12ffa20df8a4206f` |
| characters-foits.gfs | `2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20` |
| ui.gfs | `b2f8e5c4fe9be8f0b2b60c7cb495a92992d0989d48e209687a9b4a32a30929e3` |

The existing comparison scripts produced zero mismatches against the
rebuilt runners in the following cases.

| Comparison | Cases |
| --- | ---: |
| Unclipped movement | 25,920 |
| Damage arithmetic | 10,824 |
| Captured-fighter operands | 19,504 |
| Last-contact operands | 19,504 |
| Attachment geometry on fixed poses | 672 |
| Meter arithmetic | 6,912 |
| Numeric script operands | 48,598 |
| Static palette queries | 5,584 |
| **Total** | **137,518** |

Separately, the Beowulf capture, timer, transient reset and immediate repeat
checks passed. The original silent event-forwarding probe passed 259 inputs.
These figures count selected branches and inputs. They give no estimate of
the percentage of the game completed.

## Regression findings

The first full run passed 65 of 70 checks. Five failures fell into three
groups. The reference and rollback checks retained their 15-hit requirement.

### Gregor Samson into Fenrir Drive

The reference and rollback tests lost one of Fenrir's rising hits in the
right-facing sequence. The first four Gregor contacts were pulling
Robo-Fortune toward Filia. The move records supply −24 in the defender's
local X velocity slot `0x9e`. At the fifth contact the wall-bounce script
sets −10. The host expects a positive value for recoil away from the attacker.
Passing the local velocity unchanged reversed the direction.

The Blockbuster handler now converts that sign and supplies the direction
toward the opposing point in slot `0x18`. In the original code at
`0x004983da..0x00498423` the comparison uses integer coordinates, with the
current facing breaking ties. A local x86 check exercised 50 combinations
of positions and facings. For the signed impulses above, single ground
steps in `0x0049ba6c..0x0049bb7d` gave +24 and +10 for a left-facing victim
and −24 and −10 for a right-facing victim. The
[reference test](../tests/reference_moves_test.cpp) checks the direction
on every Gregor contact. The compact fixture produced 15 hits and 6,650
damage in both directions. The original movement blocks check the direction
and the free step. They do not check the entire combo.

The [rollback check](../tests/netplay_moves_test.cpp) used that sequence
with subsequent input on both sides. Both simulated peers matched the
confirmed-input state after 1,000 frames. The focused run triggered 23 and
14 rollbacks respectively. The local multiplayer check also ran two combat
processes and a late spectator through pause, resume and a rematch. These
tests use one machine.

### Squigly and Fukua

In the encounter build both launcher tests started 180 units from Parasoul.
At that distance the first two hits pushed her out of range. On the first active launcher tick
the closest vertically overlapping attack and hurt boxes were 23 units
apart for Squigly and 39 for Fukua in the right-facing trace. The hit data
and collision rules were left intact. The [Squigly](../tests/squigly_moves_test.cpp)
and [Fukua](../tests/fukua_moves_test.cpp) checks originally retained the 180-unit case
as an explicit two-hit whiff and added a 120-unit case for the launch and air
follow-up. Both orientations produced five hits for Squigly and ten for
Fukua at the closer spacing. This establishes regression coverage for those
positions. The exact retail range still needs a live comparison.

The [combat follow-up](combat-runtime-2026-12-14.md#training-reproduction)
identified two errors in the earlier traces. Squigly's medium punch pulls
Parasoul back into range. Fukua's medium punch had used the stronger block
impulse on hit. The updated tests retain both spacings and check the
misses separately. Fukua's launcher connects at 201 units and misses at
202 in this sequence.

### Tournament HUD

Both tournament animations in `ui/Win/InGame.gbs` contain four tracks.
The two group tracks (`0x174`, `0x175`) move the win labels, and two text
tracks (`0xc2`, `0xc3`) move the gamertags. The old test expected only the
groups. The [settings test](../tests/settings_data_test.cpp) now checks the
four track identities and positions for both tournament settings.

## Reproduce the Windows checks

Run in an x64 Visual Studio developer PowerShell from the repository root.
The comparison script uses Python with `pefile` and `unicorn` available on
the Python path or via its optional `--module-dir` argument.

```powershell
$game = (Resolve-Path ../steamapps/common/Skullgirls).Path
$data = Join-Path $game data02
$build = 'build/parity-release'
cmake -S . -B $build -G Ninja -DCMAKE_TRY_COMPILE_CONFIGURATION=Release -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON "-DSKULLGIRLS_TEST_DATA_DIR=$data"
cmake --build $build --parallel 2
ctest --test-dir $build -C Release --output-on-failure --parallel 3
& "$build/story_roster-moves-test.exe" $data --all-fights | Set-Content -Encoding UTF8 build/parity-story-starts.log
python scripts/compare-encounter-starts.py --exe "$game/SkullGirls.exe" --data $data --gfs "$build/skullgirls-gfs.exe" --log build/parity-story-starts.log --report build/parity-story-starts.json
& "$build/challenge-moves-test.exe" $data | Set-Content -Encoding UTF8 build/parity-challenge-starts.log
python scripts/compare-encounter-starts.py --challenges --exe "$game/SkullGirls.exe" --data $data --gfs "$build/skullgirls-gfs.exe" --log build/parity-challenge-starts.log --report build/parity-challenge-starts.json
```

To repeat the eight bounded combat comparisons, use the same variables.
These scripts read the installed executable locally. Each writes its own
scope and mismatch count into the build directory.

```powershell
$common = @('--exe', "$game/SkullGirls.exe")
$checks = @(
    @('movement', 'movement-data', '--data', $data),
    @('foit-damage', 'foit-damage'),
    @('foit-capture', 'foit-capture', '--relation', 'capture'),
    @('foit-capture', 'foit-capture', '--relation', 'contact'),
    @('capture-position', 'foit-capture'),
    @('foit-meter', 'foit-meter'),
    @('foit-digits', 'foit-digits'),
    @('foit-palettes', 'foit-palette')
)
foreach ($check in $checks) {
    $script, $runner = $check[0], $check[1]
    $extra = @($check | Select-Object -Skip 2)
    $label = if ($extra -contains 'contact') { 'foit-contact' } else { $script }
    python "scripts/compare-$script.py" @common --runner "$build/$runner-test.exe" @extra --report "build/parity-$label.json"
    if ($LASTEXITCODE) { throw "Failed comparison for $label" }
}
```

Remaining comparisons include full victories and losses on each route,
boss phases and callbacks, team scaling, damage from assists and independent
effects, challenge restrictions at move boundaries, the Story `AltVO`,
`ForceReplace`, `OverrideForceReplace`, `Music` and `ContinueMusic` directives,
presentation timing, unlocks and progression. Linux gameplay, real controllers
and real-network matches require independent testing.
