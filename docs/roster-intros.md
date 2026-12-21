# Mirror entrance and resource checks

The entrance check selects each installed character-specific intro for
the 17 scripted fighters. It pairs the fighter with the same character,
exercises both player slots and facings and measures one selected actor
per replay. Each input runs normally and again after a save, six ticks
of speculation and a restore at one third of the measured interval.

```powershell
python -B scripts/roster_intros.py --fast --build build/roster-w46 --dump build/roster-w42/skullgirls-foit-dump.exe --out build/agent-character/p14/release/w46-points
python -B tests/roster_intro_comparison_test.py
```

Use `--character peacock` or repeat the option for a subset. A run writes
an aggregate `report.json` for the selected fighters and a subdirectory
per fighter with native traces, host input and output, restored output
and per-entrance results. Use a separate output directory to retain the
aggregate from a different selection. The native cache includes the
original image, archive, exporter, Python and emulator versions and the
reference sources. A matching digest permits reuse across host builds.
Use `--fresh` for a fresh measurement. An incomplete native stream or
any difference returns a nonzero exit status.

## W53 corrected replay

The W53 host matched all 220 selected entrances on the
[corrected birth-order bank](roster-intro-birth.md). The result
includes 50,554 body samples and 55,636 paired prop samples.
Every restored host output matched the corresponding normal run.
The [held-button comparison](roster-intro-choices.md) separately
checks each single-button route through the first entrance cue.
Automatic choice falls outside both checks.

## W52 launch-order correction

The W52 executable (`43d9ea4fec5989e1b18bcaa5965069cf9e89ed8b3ce6c94e23b0f509226725fe`)
matched **208 of 220** inputs when the native launch marker ran
inside its spawner's creation call. The complete corrected set is
`build/agent-character/p14/release/w52-birth/combined.json`. It has
50,554 body samples, 55,488 paired prop samples and zero restore
differences. A second replay against the same executable reproduced
all totals. The earlier `w52-combined.json` file recorded 220 matches
under a staged prop clock. Keep that intermediate report separate
from the corrected results.

The [birth-order comparison](roster-intro-birth.md) replaces twelve
native references and retains each earlier digest. The first
differences are Beowulf Finger Point on tick 32 or 36, Marie Walk on
tick 11 and Marie cMK Dash on tick 5. The original and replacement
rows describe the same twelve inputs.

## W51 replay

The W51 executable (`226d590fa71cef6fcaf42fc11ec979ebcd11569d12e85075ebf2d208963ad9ba`)
matched **212 of 220** selected entrances, with 49,710 paired body
samples, 51,400 paired prop samples and zero rollback differences.
The eight differences were Marie's Walk and cMK Dash. The latter
also reached the 64-prop allocation limit after an earlier difference.
The `w51-before-rider.json` report recorded 198 matches. The
[rider check](roster-intro-rider.md) raised that count to 204 and
the [paired Beowulf check](roster-intro-beowulf.md) raised it to 212.
The combined copy is `build/agent-character/p14/release/w51-combined.json`.

Annie matched all twelve entrances including the Wave to Audience
camera. Its first proxy sets the point's timer to 170. The second
proxy reads it from the point on the next immediate marker and adds
25. The earlier host read zero, ending the camera loop too soon.
At tick 69 the first flash takes its Flash_A birth link directly.
The seed-zero and seed-one controls agree on these samples.

## W50 replay

The W50 executable (`51b64c5740a2cd178326d4d4b54c7d1f766794327548929ac85b9dc3186a7491`)
matched **200 of 220** selected entrances after the
[paired rider check](roster-intro-rider.md). It retained 49,710
body samples, 49,454 paired prop samples and zero restore differences.
The inputs that differed were Beowulf (8), Marie (8) and Annie (4).
The saved `w50-before-rider.json` records 194 matches before the
additional link check. The checked overlay in `w50-combined.json`
preserves the earlier digest and counts only 220 distinct inputs.

The [paired Beowulf fixture](roster-intro-beowulf.md) is a separate
check of the partner's early draw and the flash viewport.

## W49 replay

The W49 executable (`167eb1601352cd1a2f0386d37f6089b6abacd452a88dcda2dd642b674b3afdf2`)
matched 176 of the 220 ordinary inputs. The optional ending fixture
added 20 matches, for **196 matched and 24 different** in
`build/agent-character/p14/release/w49-combined.json`. The merge
verified 50,922 body and 48,934 prop samples and reproduced every
restored host trace. The remaining differences are Beowulf (8),
Marie (8), Annie (4) and Black Dahlia (4).

Big Band's Landing emits a prop before its spawner commits its
position. On the right-facing P1 trial at tick 35, the prop starts
at integer X 1575 plus 27 from the scaled offset. It moves with the
spawner by 19.7185 to reach X 1621.7185. At tick 150 the prop starts
at X 1499 before following the spawner by 0.00293. Landing's
descent reads absolute height and sets its apex relative to the
owner's absolute height. Robo-Fortune's Intro_Parts also uses
staged world coordinates. These changes fixed four inputs each.

## W48 replay

The W48 host (`74e5355247aa2fd802211b0c4df6e8ec1c2f2c508abffac7e5e220bef21f2afb`)
matched 168 of the original 220 inputs. Another 32 differed and 20
stopped at the original fixture boundary. The [ending fixture](roster-intro-endings.md)
completed those 20 comparisons using the same executable. The
validated combined report records **188 matches and 32 differences**
across 50,922 body samples and 48,934 paired prop samples, with no
restore differences. Four of the differing inputs also have gaps in
prop comparisons. This test checks selected script records and positions.
It does not verify automatic intro selection, rendering or audio.

## W47 replay

The W47 executable (`28ed7e00dc2dfd8702e0dc9d7236b13d88c2ad6f39bec60ac60dd80f4b5f41a0`)
used the same 17 native trace digests as the W46 named-point run.
It matched 154 of 220 inputs, with 46 differing and 20 incomplete,
across 50,900 body and 48,904 paired prop samples. All 140 earlier
matches held and all 220 host restores reproduced the original play.
Results are in `build/agent-character/p14/release/w47-intros/report.json`.

Three changes account for the gains. Beowulf's chair scans its
immediate link on the setup marker. The other entrant can read the
scripted character identity from slot 2F. Proxy birth scripts can
write timer 81 through the spawner operand 91 before the next
immediate record inspects it.

In a right-facing P1 Messatsu, child 21 changes the timer from 1 to 50
on tick 14. The original timer pass reduces it to 49 that same tick.
At tick 63 it reaches zero and record 5 appears on tick 64. In From
Pieces, child 40 changes the timer from 15 to 88 on tick zero. It
reaches zero on tick 87, and record 2 appears on tick 88. These
time points come from a second native run with the original samples
checked against the saved inputs. All four Fukua Twins probes now
reach the unhandled Glowball attachment without an earlier difference.
The [optional ending fixture](roster-intro-endings.md) revisits all
20 incomplete verdicts, including that attachment, in a separate report.

## W46 result with named points

The W46 host (`829cdbdf8af12c9bd2d909c785d34fdaf60ec5f50aed0f30f593e456c0633eb6`)
matched **140 of 220** selected entrances. Another 62 showed at least
one difference and 18 stopped without an earlier difference. The
comparison covered 50,866 visible body samples and 48,764 paired prop
samples. The restored host reproduced every emitted row. Each case
belongs to one status only. A fixture stop after a difference still
counts under Different.

| Fighter | Equal | Different | Incomplete |
| --- | ---: | ---: | ---: |
| Parasoul | 12 | 0 | 0 |
| Peacock | 16 | 0 | 0 |
| Umbrella | 12 | 0 | 0 |
| Cerebella | 12 | 0 | 0 |
| Ms. Fortune | 2 | 10 | 0 |
| Painwheel | 4 | 0 | 8 |
| Valentine | 8 | 4 | 0 |
| Double | 12 | 0 | 0 |
| Squigly | 12 | 0 | 0 |
| Big Band | 12 | 4 | 0 |
| Fukua | 6 | 8 | 2 |
| Eliza | 12 | 0 | 0 |
| Beowulf | 0 | 12 | 0 |
| Robo-Fortune | 4 | 8 | 0 |
| Annie | 0 | 4 | 8 |
| Black Dahlia | 8 | 4 | 0 |
| Marie | 8 | 8 | 0 |

The incomplete rows include Fukua's mode-4 Glowball attachment,
Painwheel's marker limit and Annie's shared prop 65535. Some Marie
measurements reach the 64-prop limit after an earlier difference.
Those observations stop there. Named reads changed native samples
for Beowulf, Black Dahlia and Marie. Eliza and Robo-Fortune retained
their exact native rows.

## What a result means

The independent fixture loads the selected entry directly, using the
`_ForReal` clips where provided. The original x86 routines advance
record selection, conditions, marker scripts, timers and motion. Props
receive separate actor storage and true parent and spawner references.
The placement probe executes 0049A320–0049A406 on the spawner's integer
origin with scaled offsets. Each entrance has a maximum of 1,000 ticks.
A missing completion signal, unhandled shared prop, unsupported
attachment or unresolved marker loop retains its measured prefix with
a reason. An earlier observed difference remains visible when the
fixture stops.

The host uses the ordinary presentation start and practice tick. The
comparison checks move, zero-based record, remaining ticks, pose,
position, facing, scales, opacity, completion signal, cursor, local
horizontal speed and vertical speed for the body and each measured prop.
A prop's first serial binding must persist through later paired samples.
The host removes the intro objects when both entrants have finished.
On that final tick the observer sees an end marker. The report's body
and prop counts exclude that marker. The restored comparison uses the
entire emitted sample, including host serials and spawner IDs.

This is an entrance record check. It excludes menu selection, loading
input, variant probabilities, textures, audio and rendering. A different
result warrants investigation on both sides. In particular, a terminal
prop emitted by an isolated actor may depend on an unmodeled startup
latch. The fixture does not establish live scene order for every callback.
No missing prop is dropped from the general comparison.

## First pass

The W42 host (`4847fdf3762f6c371c1b7460db3ac1d46be7f885a7d0352ec478eb12c3db330d`)
matched 82 of 220 streams. The W44 host
(`c3bbdd9669fb1b761128d120a900c1b524e8a1a6bbea344e754d309717477117`)
matched 86, with 118 differing and 16 incomplete without an earlier
difference. Both runs produced 48,952 paired body samples and 34,024
paired prop samples. The restore replay reproduced every host sample.
The first pass uses a stationary opposing actor for native command
reads, so opponent-dependent transitions such as Fukua's Run In
require a paired entrance probe before attributing the cause.

| Fighter | W44 equal | Different | Incomplete |
| --- | ---: | ---: | ---: |
| Parasoul | 12 | 0 | 0 |
| Peacock | 16 | 0 | 0 |
| Umbrella | 12 | 0 | 0 |
| Cerebella | 8 | 4 | 0 |
| Ms. Fortune | 2 | 10 | 0 |
| Painwheel | 4 | 4 | 4 |
| Valentine | 8 | 4 | 0 |
| Double | 4 | 8 | 0 |
| Squigly | 8 | 4 | 0 |
| Big Band | 0 | 16 | 0 |
| Fukua | 0 | 16 | 0 |
| Eliza | 6 | 6 | 0 |
| Beowulf | 0 | 12 | 0 |
| Robo-Fortune | 4 | 8 | 0 |
| Annie | 0 | 4 | 8 |
| Black Dahlia | 2 | 10 | 0 |
| Marie | 0 | 12 | 4 |

Of the 118 differences, 46 were confined to the final tick, when one
character has already reached Stand while the other remains in its
entrance. The original Stand setup marker can branch to move 20 on
that same tick and create persistent objects. The initial host entered
Stand and continued past the immediate setup link. The fixture stops
at the actor's own completion signal. This check does not prove later
control handoff, skip behavior or retention into combat.

## Follow-up measurements

The first pass is retained as a historical comparison. The revised
fixture uses a distinct dependency digest. It creates props at each
marker before the following script or timer can change their inputs.
It also samples the owner's slots again after the prop queue. In
Fukua's Twins, child 7 writes the owner's scale during tick 44. An
earlier sample reported a spurious scale difference on the first side.

For Fukua the revised probe sets up both bodies and both sets of props
at their actual starting positions. The controllers are linked through
their opposing-actor pointers at 2D8h and visited in player order.
The opposing character identity is read by Twins and the live completion
signal by Run In. Other fighters retain the stationary counterpart for
command reads. The fixture compares the selected body through its own
completion and keeps the opponent's completion value available.

For mode 7 and 8 attachments the revised fixture loads the original
parent or spawner record's sprite and its points. It runs 0049C4C0 and
0049C7B0 to position the attached prop. In the right-facing P1 Beowulf
Flex probe this places the newly created chair at (1453, 166) on tick
165, where the earlier isolated measurement left it at (1500, 0).
Unsupported branches still retain the prefix actually measured.

With this bank, W45 matched 127 of 220, and W46 matched 141. Every
stream that matched on W45 also matched on W46. This was an intermediate
measurement. Its first Beowulf chair branch depended on the order of
cases because the sprite pointer was populated only by a later
attachment pass.

The current probe installs the actual record's sprite before marker
execution for Beowulf, Eliza, Robo-Fortune, Black Dahlia and Marie.
These tables use named reads or attached props during entrance or
setup. The change applies only to their reference banks. In particular,
the chair reads position with opcodes 44 and 45 before attaching.
All four Flex trials select child 0 move 6, record 7, pose 1157 when
the owner reaches Stand.

## Priority characters

On W42 the probe matched all 12 Parasoul runs across 2,374 visible body
ticks. At either facing, Soldiers signaled completion after 211 ticks
from P1 and 209 from P2. Bow took 179 and Chopper took 207 and 205.

Peacock's Teleport, Paint and Eye produced 12 matching runs. Each of the
four Car probes first differed on tick 9 in the X coordinate of the
new child 66. On the right-facing run, the moving child 65 had X
1354.54565 before its next step. The original placed the prop at 1354
and the W42 host kept 1354.54565. On the left-facing run the values
were 2395 and 2395.45435. Each of three props retained its different
X for 36 ticks. No other compared field differed for this entrance.
The W44 host uses integer placement for those nested props. All 16
Peacock checks then matched across 3,216 body and 1,308 prop samples.

Umbrella reuses the established 185-tick entrance probe, including the
canopy and authored snack, hand and wave effects. For these three
entrances the common observer checks the first eight fields through
horizontal scale. All 12 inputs matched across 2,220 body and 4,940
prop samples. The dedicated probe checks the selector, cursor, opacity
and layer, and the separate resource probes cover the Hunger manager.

```powershell
python -B scripts/roster_hunger.py --build build/roster-w42 --out build/agent-character/p14/release/roster_hunger
python -B scripts/roster_hunger_actions.py --build build/roster-w42 --out build/agent-character/p14/release/roster_hunger_actions
python -B scripts/roster_umbrella_intro.py --build build/roster-w42 --out build/agent-character/p14/release/roster_umbrella_intro
```

On W42 the dedicated checks matched 116 manager probes (2,512 ticks),
48 taunt and missed Bite probes (5,232 ticks) and 12 entrance probes
(2,220 ticks). The entrance intervals overlap the common observer.
The [projectile checks](parasoul-peacock-projectiles.md) cover
Parasoul and Peacock separately.

The W46 optimized Umbrella test
(`7375a688ca840ebe44494fef6f57d35a31f6948e469471f5084493727a4b59f5`)
retained all three results. Its reports are under
`build/agent-character/p14/release/final46` in `roster_hunger`,
`roster_hunger_actions` and `roster_umbrella_intro`. The same folder's
`intros/report.json` reproduces the full W46 matrix above.

## Existing Hunger manager in reserve

The optional `--reserve-hunger-trace` observer tests the point-versus-
reserve predicate on an existing manager. Both Umbrellas begin on
point. The first native manager update publishes tier 3 at gauge 444.
The host uses an ordinary practice tick for that update. The next
five updates isolate the manager while the opposing actor remains
in Stand or s.Hit. The host saves a snapshot before the third update,
advances twice and restores before observing the next state.

The test runs six gauges, zero or one tooth, both opponent states,
both positions in the team, both sides and both facings. The 192
controls matched across all 960 compared ticks on the scratch build
and the W47 optimized host
(`7b4f28300f3ccd40c0bfacbc7c6e669bb5300ff6afe0a9c136aeff81296fc1bb`).
The optimized result is in `build/agent-character/p14/release/final47/hunger-reserve/report.json`.
With the opponent in s.Hit and gauge 1000, the first reserved update
sets tier 1 while the point retains tier 3. At gauge 777 against Stand,
the reserve stays at 777 and the point reaches 777.52002. The manager's
tick variant 17 reads the owner's point status through 09:1B.

The reserve setup calls the normal owner-retention routine, selects
the other team slot and holds the scene for these five manager updates.
It excludes a never-deployed reserve, the actual tag animation, the
timing of replacing a point, and which resources survive re-entry.
In particular, the observed tier 1 cannot be assumed for a fresh
reserve without a manager.

```powershell
python -B scripts/roster_hunger_reserve.py --build build/parity-release --out build/roster-results/hunger-reserve
```
