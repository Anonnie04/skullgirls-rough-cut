# Roster command inventory and team selectors

The 17 remaining fighter tables contain 9,931 root moves and 241,122 authored root transitions. Of those transitions, 204,592 read input and 36,530 test game state alone. The input-bearing links lead to 2,415 distinct destinations across the roster. A further 1,005 child tables contain 3,277 moves.

The default generator emits 19,544 two-player scenarios containing 3,074,736 input ticks. These are proposed tests. Consult [the parity log](../CHARACTER_PARITY.md) and each comparison report for the verified counts. An original trace can reject a requested input, stop at an unsupported child, or produce a different contact from the one requested.

## Frozen Windows verification

The `build/roster-w19` trace has SHA-256 `4ec4e588919b208b887923f1d9f82a38c17fbc051145a5aff6fc18da0868a53e`. It repeated the results of `build/roster-w18` (`dbc537f0`) in all three audits. Each audit reused 17 original reference banks. All 51 reference keys and recorded original observations were unchanged. The counts overlap the combat inventory and must stay separate.

| Audit | Matched | Measurement boundary |
| --- | ---: | --- |
| Team commands | 1,088 / 1,088 | 5,848 input ticks through selection, covering tags, Stunt Double and assist calls |
| Named assists | 1,924 / 1,924 | First visible action tick for 481 distinct labels across both slots and facings, including 40 child initializations |
| Mirror trades | 136 / 136 | 1,660 ticks through the first simultaneous impact, with both native contact orders and restored host replay |

The named assist audit ends before subsequent motion or contacts. The trade audit covers 68 distinct physical streams with both tested-player labels. The contact trace leaves later recovery and cancel timing open.

### W21 validation

The trace in `build/roster-w21` has SHA-256 `49669b5e88c2506f047c438a1435b8bef64b7ae7ecb655287f2654bff7e55200`. All three audits repeated the W19 counts and measurement boundaries above. All 51 reference keys and original observations remained unchanged. Use `--build build/roster-w21` in each audit command to reproduce this run.

The separate combat comparison retained all 11,633 W19 matches and added 116 across the same 19,544 inputs. Of the other former discrepancies, 10 lacked the requested block in the original and two reached an unsupported reference operation. These 12 remain open. W21 matched 1,486,546 frames in complete cases and checked 2,203,452 frames in total, with no rollback differences.

## Reproduction

Use the local game data and the updated `skullgirls-foit-dump` and `filia-trace` executables. All output goes into the build tree.

```powershell
python -B scripts/roster_inventory_test.py --dump build/parity-release/skullgirls-foit-dump.exe
python -B scripts/roster_inventory.py --dump build/parity-release/skullgirls-foit-dump.exe --inputs --out build/roster-inventory
python -B scripts/compare-roster.py --build build/parity-release --character parasoul --jobs 4
python -B scripts/roster_team.py --build build/parity-release --out build/roster-team
python -B scripts/roster_named_assists.py --build build/parity-release --out build/roster-assists
python -B scripts/roster_trades.py --build build/parity-release --inventory build/roster-inventory
```

Use `--character` repeatedly to select a subset. The inventory script writes one JSON file per character. Add `--inputs` for the JSONL accepted by `compare-roster.py --cases`. The `--base-only` switch reproduces the initial 16,224 attempts. The complete set retains each base input and appends additional contacts, cancel attempts, meter controls, trades and character-specific follow-ups. The `--include-context` switch adds 1,832 separate intro and team setup requests. These requests have a nonempty `requires` field and cannot pass in the solo fixture.

## Installed data

The destination column counts unique root moves reached by at least one authored input link. The targeted column counts destinations requested by one or more ordinary scenarios. Both counts are static. The last two columns give generated inputs including both player assignments and both horizontal orientations.

| Fighter | Root moves | Input links | State links | Child tables | Child moves | Destinations | Targeted | Scenarios | Input ticks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parasoul | 568 | 13,943 | 1,938 | 69 | 163 | 150 | 58 | 1,360 | 215,880 |
| Peacock | 548 | 7,654 | 1,942 | 67 | 195 | 136 | 52 | 1,224 | 194,168 |
| Umbrella | 612 | 13,967 | 2,340 | 84 | 400 | 131 | 48 | 1,144 | 179,336 |
| Cerebella | 564 | 12,419 | 1,968 | 13 | 39 | 139 | 52 | 1,144 | 167,288 |
| Ms. Fortune | 545 | 10,354 | 1,918 | 56 | 196 | 138 | 52 | 1,056 | 153,816 |
| Painwheel | 578 | 8,885 | 2,058 | 65 | 91 | 135 | 48 | 1,080 | 173,144 |
| Valentine | 589 | 13,932 | 2,086 | 70 | 129 | 144 | 58 | 1,168 | 184,720 |
| Double | 565 | 8,609 | 2,062 | 84 | 141 | 126 | 52 | 1,080 | 168,264 |
| Squigly | 627 | 15,712 | 2,303 | 94 | 169 | 158 | 58 | 1,184 | 188,064 |
| Big Band | 578 | 12,142 | 3,132 | 64 | 135 | 132 | 51 | 1,072 | 169,016 |
| Fukua | 538 | 15,081 | 1,848 | 23 | 69 | 129 | 52 | 1,136 | 185,368 |
| Eliza | 645 | 11,298 | 2,186 | 66 | 159 | 168 | 52 | 1,112 | 170,688 |
| Beowulf | 688 | 11,916 | 2,286 | 34 | 100 | 167 | 48 | 1,040 | 154,008 |
| Robo-Fortune | 545 | 9,315 | 2,288 | 75 | 203 | 142 | 52 | 1,096 | 163,384 |
| Annie | 582 | 14,286 | 2,050 | 37 | 185 | 145 | 65 | 1,312 | 215,968 |
| Black Dahlia | 604 | 15,059 | 2,131 | 55 | 560 | 142 | 59 | 1,216 | 202,984 |
| Marie | 555 | 10,020 | 1,994 | 49 | 343 | 133 | 56 | 1,120 | 188,640 |
| **Total** | **9,931** | **204,592** | **36,530** | **1,005** | **3,277** | **2,415** | **913** | **19,544** | **3,074,736** |

Each JSON inventory retains every root and child move's name, index, scripted successor, state-link destinations, record count, child spawns and the number of input checks in frame variants and tick overrides. The `links` entries list source move, zero-based link ordinal, input shape, window and buffer. The ordinal locates the full predicate in the installed dump even where multiple links share a shape. For input notation see [the Filia inventory](filia-inventory.md).

With `--include-context`, 913 destinations have ordinary probes, 229 require a separate setup and 1,273 remain unprobed. The last group includes internal transitions, character resources, follow-ups, defensive recoveries and moves disabled in the initial state. A target may be reached through an immediate selector with no visible tick. `primary_target` identifies the requested link, while `expected_move` gives the visible state to check. A visible successor shared by several branches does not prove which immediate branch was taken.

## Interpreting scenarios

- `player` is the tested character's physical slot, either 1 or 2. The two inputs and meter values are always ordered P1, P2. The optional `x`, `facing_right` and final `.r` or `.l` suffix describe P1. For example, `parasoul.vs-filia.p2.s-lp.close.r` starts Filia on the left and tests Parasoul facing left as player two.
- A standing, crouching and jumping command is generated for each of the six physical buttons. The data also supplies directional normals and their alternatives. Separate hit, block and whiff requests retain misses as failed intentions. The `contact` rows add other timings and opponents' guard choices. These include Parasoul's backward air kick after crossing, Peacock's delayed floor trap and an early guard against Umbrella's variable startup.
- The generator interprets the first ordered input for each Stand command destination, including charged directions and button groups. This covers candidate strengths and common press and release paths. Some alternatives require an earlier resource change. A `move` intent only checks the requested action and measured trace fields. It cannot certify all child trajectories, owner flags or projectile interactions.
- Meter probes use the command's comparison against slot `0x42`. The rejection just below the threshold is paired with an otherwise identical positive control at the threshold. A missing positive control leaves the rejection open. A cancel requires the first move and an earlier hit before the new attack. Simultaneous strikes use mirrors.
- The ordinary opponent pool is the current character and Filia. New entries in `VERIFIED_OPPONENTS` require completed first passes and corresponding reference support. Team selector trials use only mirrors.

## Team commands

`roster_team.py` uses the installed Stand and Offscreen_Idle_Loop entries. It tests both available reserve slots independently in the original, then checks the selected path and slot. The practice batch starts with three healthy teammates and one stationary opposing fighter of the same character. Each case is repeated in reversed batch order.

Each fighter has 64 selector probes across both player assignments and both orientations. Eight use a regular tag, eight use Stunt Double from blockstun, and 48 use three assist button combinations per slot pressed simultaneously or one tick apart. The comparison covers the first accepted tick, action, selected slot and meter. The selector totals are separate from combat frames and the optional setup requests. Incoming travel, outgoing animation, reserve contact, resource transfer on handoff and full DHC sequences require separate comparisons.

On 15 December 2026 the focused Windows trace build `9f72fdd0` matched 1,088 of 1,088 team selector cases, including 136 tags, 136 Stunt Double selections and 816 assist selections. The same binary matched 32 of 32 Filia team commands and 136 outgoing tag startup ticks. Each result checks the selected slot, action and meter at the first accepted tick. The 5,848 input ticks through those 1,088 selections are excluded from the combat frame count.

`roster_named_assists.py` enumerates the installed header labels using the static table decoder. It tests the first ordinal for each distinct label, matching the configured-name lookup. The original executable receives the ordinal and a grounded reserve. The host receives the name, calls the configured reserve and starts its travel clock on the last landing tick. The first action update checks the selected target and the visible move, record, remaining time, pose, position, velocity, facing and attack descriptor. A missing native dispatch or unsupported child leaves the probe open. Subsequent action ticks and contacts are outside this comparison.

The 905 installed header entries have 481 distinct names within their respective character tables. Both orientations and both assignments yield 1,924 first-action probes. On `61a3a1ff`, 1,748 matched, 112 differed and 64 were unsupported. The mismatches covered Beowulf's end-of-tick clock observation, Ms. Fortune's scripted horizontal offsets when facing left and Black Dahlia's reserve startup.

- Beowulf's remaining time now accounts for the attack adapter's next-tick decrement. The adjustment excludes shared movement, throw playback and visible reaction playback.
- Ms. Fortune's scripted offsets mirror with her direction. The focused `msfortune-moves-test --offsets` cases check both facings on standing light and medium kicks and crouching heavy kick. The ground kick offsets in right-facing coordinates are −63.5, +52.5 and +34 respectively.
- Black Dahlia checks the previous move category from slot `0x28`. Her shot and reload transitions run after the opening marker has initialized the reserve's ammunition latch. The `blackdahlia-moves-test --reserve-startup` cases cover empty and loaded shots in both directions and Empower from idle and throw recovery.

On `d7611dfa` all 1,088 team selectors matched. The named comparison matched 1,860 of 1,924 and retained 64 unsupported cases. Twenty-four of these required dynamic move categories in Annie and Marie. The other 40 emitted a child immediately on Parasoul's Egret Call or Dive, Peacock's crouching medium kick, Umbrella's Hungern Rush or Marie's Gigan Beam or Punch.

On both `06860f58` and the frozen Windows trace `a08ec371`, all 1,088 team selectors and all 1,924 named first-action ticks matched. The reserve fixture supplies the original dynamic category registry for Annie and Marie. For the 40 child cases it runs the original offset and initialization routines. After the host collects its pending children the probe checks identity, position, facing, attachment, scale, slots `0xa8` and `0xa9` as raw 32-bit values and the reserve's Egret flag 24. This covers the child's creation, excluding its later motion or contact. Both the initial and reversed batches use all names. The frozen replay reused all 17 original banks for each suite.

## Super command selection

```powershell
python -B scripts/roster_inventory.py --character parasoul --character peacock --dump build/parity-release/skullgirls-foit-dump.exe --include-meter-paths --inputs --out build/meter-paths
python -B scripts/compare-roster.py --build build/parity-release --cases build/meter-paths/parasoul.jsonl --filter meter-path --out build/meter-paths/check
python -B scripts/compare-roster.py --build build/parity-release --cases build/meter-paths/peacock.jsonl --filter meter-path --out build/meter-paths/check
python -B scripts/roster_meter_audit.py --build build/parity-release
```

The optional `meter-path` probes end three real ticks after the command edge. They check initial selection only. A successful control at the exact threshold uses the same input, stance, spacing, slot and facing. The zero-meter and below-threshold rows reference this control. The standard 310-tick follow-through and its original rejection requests remain in the default survey. Across all 17 characters the option adds 1,344 inputs. The [dedicated meter trace](roster-reference.md#character-command-details) covers 128 of these, split equally between Parasoul and Peacock.

Starting just below the threshold can produce a super when an alternative attack awards meter. The following original x86 observations use right-facing player one against a mirror. The native selector was sampled before each record and slot `0x42` was read before and after its dispatch. All ticks start at zero. An intermediate move inside a tick can be absent from the final frame.

| Command | Start | Native path | Result |
|---|---:|---|---|
| Parasoul Phalanx | 99 | Tick 6, 22 → 110 → 115 → 224 | Standing light kick record 0 brings meter to 100. |
| Parasoul Phalanx | 98 | Tick 6, 22 → 110 → 115 | The kick reaches 99.38888549804688 and the super stays locked. |
| Peacock Laser | 99 | Tick 6, 22 → 165 → 201 | Bang Flag record 0 raises meter to 101.5. |
| Peacock Fat Man | 99 | Tick 6, 22 → 189 → 190. Tick 7, 190 → 207. | Little Boy record 2 raises meter to 101.5. The probe requires the visible 190 before 207. |

The separate original-only record audit verified 96 paths across both slots and orientations against self and Filia. Parasoul has 32 and Peacock has 64. Each command has an at-threshold control, a 99-unit fallback, a lower failing input and a zero-meter check. The audit stores the pre- and post-record meter values under `build/roster-meter-audit`. These figures are independent evidence of the route taken in the original and add no new combat passes.

## Coverage report

```powershell
python -B scripts/roster_gaps.py --inventory build/roster-inventory --reports build/roster-updated --movement build/roster-movement
```

`build/roster-gaps.json` separates movement results from full surveys. It groups the first divergent tick and fields by action and preserves every underlying case ID. Full surveys list pass counts by intent, failed original outcomes and incomplete references. Supply report folders in order of preference, with the latest first. The movement option accepts complete movement-only batches and falls back to the full survey where needed. A missing report remains pending. The script verifies each report's input hash and coverage before reading its counts and never starts an emulator.

Both this audit and `compare-roster.py --resume` check the measured frame totals, result metadata, target entry, contact counters and positive meter controls through `roster_status.read_report`. A movement subset cannot replace a full survey. The audit can show historical reports under their recorded build hashes. Resuming a run additionally requires identical input bytes, the current trace executable, comparison code and native dependencies. A progress file never qualifies. Run `python -B tests/roster_status_test.py` to exercise malformed reports and filtered controls.

## Simultaneous strike diagnostic

`roster_trades.py` reuses two mirror inputs per character, standing light punch and crouching light kick. Each runs with both player assignments and both facings. The original paired evaluator stops before resolving simultaneous attacks. The diagnostic preserves both live descriptors and both rectangle groups, including when the mirror opponents share the same move record. The mode-1 contact loop in the original calls `005899f0`, which invokes `0049e470` on each pair. The diagnostic invokes the latter routine for both directions on the same pair and dispatches the selected incoming scripts after both contacts. It repeats from the start with the contact order reversed. Any order-dependent result stays unsupported.

Both requested moves must become eligible. The host must score both strikes simultaneously on the original contact tick. The comparison includes every measured startup tick and the first impact's visible move, record, remaining ticks, pose, descriptor, facing, position, velocity, life and stop. Rollback is tested over the host sequence. The diagnostic does not establish the original scene's actor traversal order, later hitstop, combo routes or recovery. Its results stay separate from combat counts.

The [paired recovery extension](roster-simultaneous.md) now runs the same
136 cases through neutral recovery in the full combat survey. The 18,360
frames there include the startup and impact frames above. The recovery
comparison requires the two contact orders to agree throughout.

On trace `872ca627` there were 132 first-contact differences and four unsupported Black Dahlia requests. The trade handler left both fighters' cursors on their outgoing attacks. After installing both reactions at the end of the contact pass, `fff7b7d3` matched 64 first impacts and differed on 68. Four remained unsupported at that point. On crouching kicks the host chose standing reactions after the down input had been released. Black Dahlia's crouching kick installs its 175-damage descriptor on tick 4, eight ticks before the native attack rectangles become eligible. The diagnostic now follows that inactive startup as long as neither side can strike and no other action or freeze intervenes.

On `782383bf` the diagnostic matched 128 of 136 assignments across 1,660 startup and contact ticks. The 136 rows represent 68 distinct paired input streams because both mirror fighters receive identical buttons. All 136 rows reached both requested attacks in both contact orders and had identical restored host playback. The Black Dahlia selector now evaluates the immediate Normals record before the chosen attack. Both crouching kick orientations install the descriptor before contact at tick 12. The focused `--reserve-startup` test on `3160afa9` also passed its 16 reserve and two added normal startup checks.

Robo-Fortune accounted for all eight differences on `782383bf`. On tick 10 of standing light punch the original entered move 234 record 1 and the host still showed 108 record 9. On tick 12 of crouching light kick the original entered move 246 record 1 pose 692 and the host showed move 121 record 6 pose 678. Both sides agreed on life, stop and velocity in both attacks. See `build/roster-trades/robofortune.json` for the latest replay.

On `a08ec371` and release trace `6fd782f7`, all 136 first-contact assignments matched across 1,660 checked ticks per run, including all eight Robo-Fortune cases. Reversing native contact order gave identical measured reactions. The uninterrupted host and its restored replay agreed. The 68 distinct mirror streams appear twice because the tested actor alternates between P1 and P2. The independent comparison ends at first impact. The longer combat requests remain open in the ordinary paired fixture.

The cached contact trace records hit and block counts. It does not expose FOIT slot 3, the ordinary contact latch or buffered follow-up commands. The separate Windows `movement-trades` test inspects those values and checks which fighter can chain to medium punch at different delays after a jab. A matching first-impact trace alone cannot establish cancel behavior.

## Delayed crossover regression

```powershell
python -B scripts/roster_inventory.py --character parasoul --dump build/parity-release/skullgirls-foit-dump.exe --include-crossings --inputs --out build/crossings
python -B scripts/compare-roster.py --build build/parity-release --cases build/crossings/parasoul.jsonl --filter delayed-crouch-turn --out build/crossings/check
```

With a starting gap of 158 the opponent begins a forward jump on tick 42, after the tested character has settled into Crouch. This optional stream retains the earlier 250-gap probes. On `9f72fdd0`, the first divergent frame in all eight Parasoul and all eight Peacock cases was tick 69. The original entered TurnCrouching (25) while the host showed Crouch (21). For Umbrella all eight probes already differed at tick zero, with three ticks remaining in the original Stand record and two on the host. The 24 traces covered 3,360 ticks and replayed without rollback differences. These are diagnostic results on that binary.

All 24 delayed crossings matched on `782383bf` as part of the 584 focused regressions in `build/roster-regression12`. The complete focused set matched all 55,008 measured ticks. The earlier 250-gap requests remain in the full survey, including those that did not reach the intended turn.

## Open work

Robo-Fortune's default jump state cannot demonstrate her Circuit Breaker air dash. The installed JumpRise_N and JumpFall_Loop links require flag 29 and remaining dashes. The DetMode_Timer child (57) sets flag 29. In the `5f69e1cd` paired survey all 32 air-dash requests missed their target. The tap input continued the jump, and the two-punch input entered j.WP (129). Preserve those rows and add an active-timer fixture before treating these air-dash branches as covered.

The separate [Circuit Breaker fixture](robofortune-circuit-dash.md) now earns the timer through the real super command. The final common W57 trace `887b0298` matches 96 active dash inputs and 32 inactive controls through 55,040 ticks, including earliest-marker input and restored execution. Saved-result verification and the four offline regressions pass. These new observations do not relabel the 32 default-mode misses.

The [Headrone team resource panel](robofortune-team-heads.md) adds real c.HK acquisition, two regular tags and post-return Ram spending in both slots and facings against Robo-Fortune and Filia. A pinned private candidate matches all 24 resource round trips across 48,592 ordinary and 43,248 restored ticks; it preserves 16 stricter object/contact timing differences. Its finite audit lists all 142 installed input destinations and 9,315 incoming input links, retaining unproved routes explicitly. These resource observations do not establish full-stage team timing or complete character acceptance.

Review unprobed and setup-dependent destinations before marking a fighter complete. Check hidden dispatches separately, especially charge releases, shared visible moves and delayed child spawns. Confirm whiff and contact spacing with the original. Expand each character's resource, guard, burst, assist attack, intro attachment and recovery fixtures. The existing [reserve super sweep](projectiles-and-menu-2026-12-14.md#team-supers) covers command and leap samples but leaves handoff timing and full match outcomes open.
