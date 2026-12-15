# Filia command inventory

Run from the repository root with a built `skullgirls-foit-dump` and the installed game data. This produces local diagnostics without launching the game.

```powershell
python -B scripts/filia_inventory_test.py --dump build/filia-parity/skullgirls-foit-dump.exe
python -B scripts/filia_inventory.py --dump build/filia-parity/skullgirls-foit-dump.exe --data runtime/data02 --inventory build/filia-inventory/inventory.json --out build/filia-inventory/inputs.jsonl
python -B scripts/filia_inventory.py --dump build/filia-parity/skullgirls-foit-dump.exe --include-context --category team --category intro --out build/filia-inventory/setup.jsonl
python -B scripts/compare-filia.py --build build/filia-parity --category recovery --check-order --out build/filia-inventory/recovery
python -B scripts/compare-filia.py --build build/filia-parity --category movement --check-order --out build/filia-inventory/movement
python -B scripts/compare-filia.py --build build/filia-parity --filter 'j-.*-to-airdash-(forward|back)' --out build/filia-inventory/airdash
```

The Python interface is `generate_scenarios(table, include_context=False)`. Pass the already decoded Filia table to avoid reloading the archive between groups. `build_inventory(table)` gives a static coverage report. Only the comparison report can show whether a frame sequence matched the original. A right-facing probe and a left-facing probe count separately.

## Reading the inventory

The installed table has 529 root states and 10,105 authored transition entries. Of those entries, 8,275 inspect a direction, button or rejection condition. They lead to 126 distinct destinations. The other 1,830 entries test game state alone. The inventory separately counts input checks in frame variants and per-tick overrides. It also reports the 13 child tables and 22 child states.

| Destination status | Count | Interpretation |
| --- | ---: | --- |
| `generated` | 104 | At least one default scenario asks for this transition. 94 destinations have probes from neutral. Ten more require a recovery state. |
| `needs_setup` | 12 | The scenario requires a team or intro state. |
| `indirect` | 8 | A branch inside another action, such as ending a walk, choosing a dash direction or dispatching a normal. |
| `disabled` | 1 | The initial air jump allowance in slot `0x7c` is zero. Super jumps reuse some double-jump animation states. |
| `configured_assist` | 1 | The reserve dispatcher selects assist taunt 169 by the configured header ordinal. |

The [original-only tests](../tests/filia_original.py) follow two transitions that are invisible in a frame snapshot. A jab enters dispatcher 95 and displays move 97 on the same tick. Releasing forward enters 28 before displaying Stand. The tests also feed all 4,096 pairs of previous and current attack masks to the original button builder. Slot 13 stays neutral in every pair.

The [named assist verifier](../scripts/filia_named_assists.py) exercises the other selection path. Move 458 sets `PlayAssistMotion` in slot `0x97`. The native selector at `0x00499FA1` reads the configured header ordinal. With neutral input, zero-based ordinal 28 selects `Filia_Taunt_Info` (169) and immediately enters 170. The inventory records this separately and leaves the list of input scenarios for 169 empty.

The 403 states without a direct input-bearing incoming link include scripted successors, reactions and other internal states. Reaching a destination once does not exhaust its input windows, rejection rules or every possible source state. `input_shapes` groups control requirements independently of state predicates and timing. It lists directions in chronological numpad notation. `*` accepts any direction, `!` inverts the direction set, `~` adds held samples and `reject` marks an excluded input. Brackets contain FOIT button slot and comparison code pairs. Slots 0 through 5 are LP, MP, HP, LK, MK, HK. Higher slots include aggregate buttons. Codes 0 through 4 mean press, release, either edge, held, and neutral respectively. The matcher in `src/foit_script.cpp` defines the remaining comparisons.

## Replay cases

Each JSONL row contains both players' absolute masks for every simulation tick. Bits 0–3 are left, right, down, up. Bits 4–9 are LP, MP, HP, LK, MK, HK. The generator mirrors both players horizontally for each `.l` case. Meter is expressed in hundredths of a bar. Both players start at 500 unless explicitly changed.

- `source` is the authored transition owner. It describes the command being tested.
- `recovery_source` starts the first player at a specific recovery branch before its first record. Only the 50 recovery cases with this field use a seeded game state. The remaining 572 start in neutral.
- `primary_target` is the requested destination. `expected_move` is the observable move after immediate records run. For example, directions and strength select Ringlet branches 140–145, which enter move 146.
- `requires` describes missing state for optional probes. A row with a nonempty value is outside the ordinary one-on-one fixture.
- `gap` describes starting separation. Long-range forward movement needs room to approach. Backward movement starts closer to keep both fighters inside the camera limits.
- `x` optionally sets the initial P1 stage coordinate and enables paired camera simulation. Mirrored coordinates sum to 3,750. The corner throws and heavy Ringlet release probes use it.

The default batch has 622 probes and 99,792 input ticks. That includes 95,102 ticks from neutral and 4,690 from recovery setups. The optional setups add 44 probes.

| Group | Cases including both facings |
| --- | ---: |
| Movement | 56 |
| Whiff, close, block | 36 each |
| Throws and tech attempts | 40 |
| Specials and snapbacks | 54 |
| Supers | 16 |
| Super spacing, cancels and follow-ups | 12, 60 and 8 |
| Cancels | 124 |
| Knockdowns | 12 |
| Defensive inputs | 30 |
| Tech roll recovery from neutral | 16 |
| Button release specials | 36 |
| Seeded roll, guard dash and burst | 32, 2 and 16 |
| Optional team and intro | 38 and 6 |

The throw group includes moving, drifting and corner starts. For an unbuffered forward throw on tick 4, the native defender can still tech on tick 24. The same input on tick 25 is late. The two recovery setups use a crouching sweep and an airborne heavy kick against player one. One press on tick 42 tests the early tech window and a press on tick 58 tests the late window. Releases use a held normal followed by the final direction of a special without the attack button.

The seeded rolls test both directions from face-up and face-down early, assist-hit, late and revive branches. The airborne guard setup starts 300 units above the floor with an air dash available. Burst inputs start 110 or 1,300 units from the opponent with the corresponding burst permission enabled. These setups isolate command selection and subsequent movement. They cannot establish whether ordinary gameplay reaches the seeded conditions at the correct time.

The far probes leave the second player idle. The trigger timing uses attack records, conditional variants and immediate markers as estimates. Check the contact, guard, tech, meter and recovery fields before treating an attempted outcome as successful.

`--inventory` always describes the whole table, including setup-dependent probes. `--category` only filters the JSONL output. An unsupported or unreached comparison remains open even if the recomp appears to perform the expected move.

## Team and intro checks

The 44 optional rows use separate fixtures. From a build with `filia-trace` and `skullgirls-foit-dump`, run the two team checks below. The intro check also requires `filia-intro-trace`. See [the comparison guide](filia-comparison.md) for the original executable, game data and Python dependencies.

```powershell
python -B scripts/filia_team.py --build build/filia-parity --report build/filia-parity/team.json
python -B scripts/filia_sequels.py --build build/filia-parity --report build/filia-parity/sequels.json
python -B scripts/filia_intro.py --build build/filia-parity --seed 0 --seed 1 --report build/filia-parity/intro.json
```

`filia_team.py` invokes `filia-trace DATA_DIR --team` with two healthy Filia reserves. The original selector runs for each candidate reserve with its own roster position and the active fighter's status. The report checks the first accepted tick, action, selected teammate and meter. It includes the native sequence of move IDs in `selected_path`.

| Input | Cases | Additional checks |
| --- | ---: | --- |
| Regular tag | 4 | The outgoing fighter displays 34 startup ticks per tag. Compare all 136 poses and horizontal coordinates through moves 437 or 438 and 439. |
| Assist | 24 | Test three button pairs for each teammate, pressed together or one tick apart. Both the command and slot checks must succeed to reach 461. |
| Stunt Double | 4 | Start in blockstun. The selected reserve must enter 477 and charge 100 meter on the same tick. |

These 32 probes end after selection or outgoing tag startup. They leave incoming assist travel, attack collisions, interruption and full swaps unverified. The other six team commands are reserve supers. `filia_sequels.py` checks the super choice, handoff, leap and meter separately. The six intro choices run for both teams with each requested seed.

## Named reserve attacks

```powershell
python -B scripts/filia_named_assists.py --build build/filia-parity --report build/filia-parity/named-assists.json
python -B scripts/filia_named_assists.py --build build/filia-parity --contacts --report build/filia-parity/assist-throws.json
python -B scripts/filia_named_assists.py --build build/filia-parity --strikes --report build/filia-parity/assist-strikes.json
python -B scripts/filia_named_assists.py --build build/filia-parity --filter '^Filia_Taunt_Info[.]'
```

Filia's 41 header entries represent 27 distinct names. The inventory records the first ordinal and the complete list of ordinals under `configured_assist` for each applicable target. The verifier checks each entry's target against move 458 and replays the first ordinal for each name in both directions. These 54 cases run separately from the 622 default and 44 optional input streams.

The fixture uses a Filia mirror match with one Filia reserve on the first team. It starts on the ground at x = 1,500 facing right or x = 2,250 facing left. The opposing point fighter stands 780 units away, or 1,300 for Hairball and Ringlet Spike to allow a miss. The verifier drives `filia-trace DATA_DIR --named-assists` with the configured name and compares the host against the original executable from the first visible action tick to the end of recovery.

The 2,676 visible ticks cover all twelve grounded normals, forward and backward dashes, both ground throw misses, all strengths of Hairball, Updo and Ringlet Spike, Ringlet Psych and the taunt. Comparisons include selected move, pose, facing, position, velocity, active hit descriptor, base damage, attack eligibility, spike count and spike position. The report includes the native dispatch path, move changes, frame counts and first difference.

### Reserve throw contact

`--contacts` runs a separate set of 12 Filia mirror cases using `filia-trace DATA_DIR --assist-throws`. The fixture begins at the grounded reserve dispatcher (458) with the defender 95 units away. It isolates the reserve and defender from the active teammate's pressure. Both the forward and backward throw run in each facing with three defensive choices.

| Defensive input | Original outcome |
| --- | --- |
| None | Capture on tick 7. Damage follows on ticks 37, 45, 53 and 59. Release occurs on tick 79 for a forward throw or tick 75 for a back throw. |
| LP + LK on tick 20 | The last successful tech breaks the grip on tick 21 without damage. |
| LP + LK on tick 21 | The first late tech attempt leaves the throw uninterrupted. |

The 972 checked ticks include both fighters' positions, poses and facing, the capture flag, hit count, defender life and release velocity. Comparison ends before the reserve enters departure move 440.

### Reserve normal contact

`--strikes` runs 48 Filia mirror cases through `filia-trace DATA_DIR --assist-strikes`. Each grounded normal runs in both directions against a neutral defender and a guarding defender. The guard starts on tick 0. The defender holds down-back against c.LK, c.MK and c.HK, and back against the other nine normals.

The reserve starts at the grounded dispatcher. Its teammate stands 215 units behind it, while the defender starts 95 units ahead. The defender tracks the opposing point fighter's facing and attack status. This matters when standing MK carries the reserve across the defender before contact.

The 560 checked ticks end on the first hit or block, including both fighters' poses, positions, facing and hitstop, the hit and block counts, defender life and velocity. This check does not cover later hits in a multi-hit move or the rest of the reaction. Incoming travel, departure, interruption and active teammate pressure remain outside these three named-assist fixtures.
