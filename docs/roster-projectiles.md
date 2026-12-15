# Parasoul and Peacock in paired roster replays

The [roster adapter](../scripts/roster_projectiles.py) lets the offline
original continue past selected gameplay spawns while preserving the
absolute input samples for both points. The generated point cases still
belong to the roster report. The [supplemental projectile checks](parasoul-peacock-projectiles.md)
provide the separate child trajectory comparisons. Do not add these
two sets of totals.

The W24 results below describe the earlier projectile fixture.
The [spawn extension](roster-spawn-contacts.md) continues the 88 live
tear requests and eight nested weight requests from that run. Of the
tear inputs, 80 match and eight differ. All eight weight inputs differ.
The [current report](roster-spawn-results.md) retains those differences.

## Supported paths

| Owner | Root move | Children | Behavior exercised |
| --- | --- | --- | --- |
| Parasoul | 189, 193, 197, 201, 205, 209 | 33, 34 | Ground, air and repeat tosses with the owner's actual input history. Spawn a separate set tear and follow its timer, owner counters and unopposed expiry. |
| Parasoul | 210–212 | 32 | Napalm Shot selects straight or diagonal flight. The spawn extension handles the live flame request for child 66. |
| Parasoul | 224 | 60 | Six independently moving Motor Brigade actors with native hit checks. |
| Peacock | 140, 125 | 8, 9 | Delayed j.MK and standing heavy punch projectiles. |
| Peacock | 142 | 17, 18 | j.HK and its tracker. The tracker reads the spawning actor's Land category and can write to that actor. |
| Peacock | 167–169 | 22 | Bang and its successive shots, including the native post-hit random choice. |
| Peacock | 190, 194, 198 | 28–30 | George, kart and plane including launch, flight and owner flags. |
| Peacock | 178 | 32, 33 | Shadow, held charge, item selection and falling item. The new child reads its immediate spawner before the charge marker clears. |

The initiating move and child number must both match. A spawn in a
different context goes through the ordinary roster checks. Every live
actor has a separate native register bank, record clock and link to its
point. The actor list can grow during a tick. A newly set tear or
dropped item begins on the same scan as its creation. A child can
advance while its point is in hitstop. A consumed point descriptor is
kept separate from the projectile's own contact history.

The fixture uses the installed x86 expression dispatcher, condition
evaluator, record clock, viewport, floor routine and contact procedure.
The shared paired replay updates the points and separates their bodies.
The adapter then submits eligible projectile contacts to 0049E470.
The procedure selects the incoming script and the defender immediately
executes its reaction. The fixture contributes resulting hits and
blocks to the absolute attacking side. The optional test observer
records live child samples without changing the roster fields.

For each pair the adapter starts with empty actor and contact lists.
Each new actor clears its 128 KiB scratch bank before receiving the
new definition. The base reference resets the scene generator to zero.
For the first eligible random-consuming Peacock projectile, the adapter
checks that the stream is still untouched and seeds it with one, the
same starting value as the paired host. Successive shots share the
advanced stream. An earlier unknown draw stops replay. The fixed pool
holds eight actors per trial, including retired actors whose state
might still be referenced.

## Limits

* The adapter rejects opposing projectile timelines, incoming attacks
  against a live projectile, unresolved point and child attacks on the
  same tick, captures during flight and masked child contact.
* An ignited tear can request child 66. Unopposed playback continues
  only if the original world rectangles are strictly disjoint and
  the original contact procedure independently misses. A possible live
  callback stops the baseline fixture. The extended replay binds the
  native recipient predicate and runs the accepted flame manager.
* The arc omits visual palette lookups. An externally triggered ignition
  and an unaudited nested item are outside this fixture. It is not a
  clash, assist, team or stage-object simulator.
* The adapter cannot convert a missed expected hit into a pass. In the
  neutral jumping medium kick setup, a short gap can miss completely.
  The descending setups check actual strike and guard counters.
* Other unresolved summons include Parasoul's capturing rider (45),
  sniper hitbox (47) and soldier firing tree (53 → 49). Peacock's
  child 5 reads the last contact, child 20 uses an unresolved script
  operation, and the paired fixture does not implement the full Argus
  (49) or Lenny (52) scene. The separate projectile checks do not
  establish equivalence of these two-point timelines.

## Napalm Shot boundary

The W21 control starts centered at gap 780 with P1 Parasoul facing
right and P2 Filia idle. Hold back for 36 ticks after four neutral
ticks, press forward and punch for one tick, then release for 155
ticks. The move starts on zero-based tick 40. The test runs all
196 ticks for medium punch and verifies the exact stopping point for
the two straight shots.

| Punch | Move | Child 32 first appears | Original behavior |
| --- | --- | --- | --- |
| Light | 210 | 55 | The first possible live contact on tick 87 requests child 66. |
| Medium | 211 | 56 | Start at (1377, 130), select diagonal move 6 with 375 damage, reach height 30 at tick 61 and rise to 54 at tick 62. The shot passes above Filia and exits after tick 98. |
| Heavy | 212 | 57 | The first possible live contact on tick 76 requests child 66. |

The medium control matched the W21 paired point fields with no hit
or block. The live requests were verified separately by installing
the original child index and post-contact predicate chain at 0049E470,
clearing the active point's reserve slot with 0058D43C and stopping
at the native request site 004A1211. The regular adapter stops before
submitting those overlaps. Simulating the flame manager and its
descendants remains outside the measured result.

The W22 roster run matched all 16 medium-shot cases. The 32 straight
shots stopped at the child 66 boundary. For the delayed release
controls the stop moves to tick 177 for light and 162 for heavy.

## Reproduction

Run in the repository root with the installed data and offline
dependencies. The original-only tests use the static table exporter
and do not launch a host gameplay binary.

```powershell
python -B tests/roster_projectiles_test.py --dump build/roster-w21/skullgirls-foit-dump.exe -v
```

The tests cover mirrored input assignment, variable button holds,
attachment handoff, simultaneous opposing summons, random-state
contamination, reuse after an interrupted trial, and equivalence of
the normal instruction-counted backend and fast backend on a shot.
The roster extension registry attaches the adapter to each worker.
Only a legacy stop naming one of the supported move/child pairs
qualifies for new measurement. Recompute the complete affected input
from its first tick. The old prefix and the host never supply positions
to the original.

## Reaction timing observed on the W21 host

The following P1 right-facing examples use Filia as defender. Each
input sequence begins with four neutral ticks. The point trace prints
the live sprite via `f.sprite()`. Its move and record cursor can be
absent when the host uses the older general hurt animation.

| Stream | Native impact | First differing visible pose |
| --- | --- | --- |
| Bang, gap 780 | Tick 34, move 213, pose 702, stop 11 | Tick 47, original 703 and host 702 |
| Descending j.MK, gap 180 | Tick 34, move 217, pose 710, stop 9 | Tick 45, original 711 and host 710 |
| Heavy item, gap 780 | Tick 42, move 209, pose 694, stop 9 | Tick 53, original 695 and host 694 |

For Bang, the original contact record is already installed with one
tick left when stop begins. Tick 45 consumes the last stop tick.
Tick 46 consumes that remaining record tick. Tick 47 enters move
214. The earlier host does not reach pose 703 until tick 49. The
impact cursor of −1 is a reporting limitation, but the two-tick pose
delay is observable in the fighter itself. The comparison keeps both
differences.

## W22 Peacock impact regression

In [the host](../src/main_menu.cpp), `resolve_scripted_projectiles`
now calls `enter_point_impact` during unblocked ordinary grounded hits
and air launches with response code 0 or 4. This installs the first
authored reaction record before hitstop, preserving the projectile's
contact and the pause selected by its incoming script. Sweeps, bounces
and slides retain their own dispatch paths.

The [impact regression](../tests/roster_projectile_impact_test.py)
checks the same 156 inputs against the same cached x86 bank on both
hosts. Each input reaches its requested move and produces the expected
damage events. The test also checks freeze length, the first resumed
motion, and the tick on which the first reaction expires. The 228
damaging contacts include earlier point hits in strings. The j.HK
sample against Filia includes hits on ticks 25, 42 and 50.

| Host | Evidence | Cases | Frames | Contacts | Matched |
| --- | --- | ---: | ---: | ---: | ---: |
| W21 `49669b5e` | Saved extended report | 156 | 33,200 | 228 | 0 |
| W22 `7c081458` | Fresh host and rollback replay | 156 | 33,200 | 228 | 156 |

W22 had zero rollback differences. These cases are a subset of the
paired roster. The local reports are
`build/agent-coverage/impact-W21-156.json` and
`build/agent-coverage/impact-W22-156.json`. To repeat the W22 check
using the same x86 inputs and cache, run

```powershell
python -B tests/roster_projectile_impact_test.py --reports build/roster-extended --build build/roster-w22 --out build/peacock-impacts.json
```

Of the 206 newly differing Peacock cases in the W21 extended report,
eight additional s.HP whiff requests agree on the point trace in W22
but land one hit, so the requested outcome remains unreached. The other
42 still differ. Eighteen j.MK block attempts have no contact and
diverge in guard or movement on ticks 66–67. The 16 forward and back
throws first differ on tick 105 with victim stop 9 in the reference
and 8 on the host. Eight taunt-then-heavy-drop cases first differ on
tick 385 with victim vertical speed +23 in the reference and −23 on
the host. These observations do not establish scene order for a
missing guard or the exact cause of the later timing differences.

## Parasoul recovery after Motor Brigade in W24

Comparing the same input IDs in `build/roster-full21/parasoul` and
`build/roster-extended/parasoul` exposes 20 additional differences.
All are mirrors with both player assignments and facings. The saved
`build/roster-full22/parasoul` results retain the same first tick and
per-field difference counts in every case. Each replay covers 317
ticks and six damaging contacts. Life, stop, motion and contact counts
agree throughout. The only differing fields are the defender's record,
remaining ticks and subsequent pose.

| Mirror input group | Cases | First difference through W23 |
| --- | ---: | ---: |
| `brigade-1600.corner` | 4 | 219 |
| `brigade-3100.corner` | 4 | 222 |
| `s-phalanx.super`, `s-phalanx-min.meter`, `s-phalanx-below.meter` | 12 | 222 |

For `parasoul.vs-parasoul.p1.s-phalanx.super.r`, start at gap 780
with 500 meter per point. After four neutral ticks send P1 masks
4, 6, 386 on consecutive ticks, then 310 neutral ticks. P2 stays
neutral. The six impacts occur on ticks 71, 76, 83, 88, 95 and 100.
The last displayed wakeup frame is move 447, pose 1036 on tick 221.
Both sides of the comparison enter Stand, move 20, pose 2 on tick
222. The original displays record 1 with four ticks left. Through W23
the host reported record −1 with zero left and showed a different
pose on 18 later ticks. W24 preserves the record on tick 222 and
advances to pose 3 on tick 227. For `brigade-1600.corner` the same
handoff occurs on tick 219 and the pose changes on tick 224.

The static child 60 hit descriptor's reaction field is 3. Inferring
a launch at wakeup from this field was incorrect. The host diagnostics
in `build/roster-native/diag.err` and `diag-all.err` show a **sweep,
code 2, type 5** at the end of move 447. The reaction dispatcher has
already entered Stand with internal record counter 2 (displayed record
1) and four ticks left. The W23 launch-only change missed that path.
In W24 [`advance_reaction_playback`](../src/main_menu.cpp) passes the
consumed record and its clock to the scripted fighter when an authored
sweep has entered Stand or s.Stand. Calling
[`start`](../src/cerebella.hpp) again had reset the record and ticks.

The two focused reports used identical inputs, both player assignments
and both facings. Each checked 12,680 frames across 40 streams with
zero rollback differences. The reports are in
`build/roster-native/brigade/parasoul/report.json` and
`build/roster-native/brigade24/parasoul/report.json`.

| Host | Matched | Different | Unreached |
| --- | ---: | ---: | ---: |
| W23 `d93129e3` | 16 | 20 | 4 |
| W24 `643de77a` | 32 | 0 | 8 |

All compared W24 point fields agree on all 40 streams. The 32 matches
include eight controls at exactly 100 meter. The remaining eight
controls, four mirrors and four against Filia, request rejection at
99 meter. As the [meter probe](roster-inventory.md) shows, standing
light kick brings the meter to 100 during tick 6 before the next
command scan. Both engines enter move 224 and score six hits. Those
eight requests remain unreached even though the traces agree.

## Current regression checks

W24 also repeated the 156 Peacock impact streams against the installed
reference. All 33,200 frames and 228 damaging contacts matched. The
separate seeded child checks passed 232 inputs over 67,704 paired ticks
and 70,542 child samples. These totals overlap the main survey.

```powershell
python -B tests/roster_projectile_impact_test.py --reports build/roster-full24 --build build/roster-w24 --out build/peacock-impacts24.json
python -B tests/roster_brigade_recovery_test.py --reports build/roster-full24
python -B scripts/verify-peacock-projectiles.py --build build/parity-release --out build/roster-peacock24
```
