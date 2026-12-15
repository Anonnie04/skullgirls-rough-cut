# Captures by spawned actors

These are offline checks of the supplied Windows executable. They cover the attacker in either player slot, facing either direction, against itself or Filia. Each input label contributes eight cases. A native capture requires the link between the child and the opponent. A hit counter or the parent fighter entering its summon is insufficient.

On the frozen `643de77a` host, **all 96 inputs differed**. The original now covers all 20,368 requested ticks. The 7,976 original ticks saved in `build/roster-full24` were identical to the corresponding prefixes in `build/roster-spawns`, adding 12,392 measured ticks. Eight Umbrella back throws retained their earlier first differences. The remaining 88 inputs had previously stopped before a difference could be measured. These cases are included in the roster totals.

## How the reference advances

The ordinary native collision routine stops at `004A0F82` after selecting the opponent's `Throw_Stun` definition. The selected child owns the link, while its point keeps advancing independently. The reference confirms the incoming child move and the grab move the game actually selected. The child uses the parent's sprite library for named attachment points. The camera uses the child as the thrower and reads the opponent's selected record.

A bound opponent samples its input once per tick. The child advances the original script, timers and attachment. The existing throw fixture uses `004978C0` for attachment, `0049DD80` for damage and `00497850` for release on a negative record selector. Throughout the hold, the pointer at child offset `0x338` must identify the opponent and the pointer at opponent offset `0x334` must identify the child. Both must be clear on release. Squigly also uses the native carrier update at `0049C4C0` and motion commit at `0049C7B0` for the attached child.

Umbrella's ground throw starts the emission with child 74. The bubble that takes the opponent is child 64, also emitted by her air throw. A late Wishmaker begins with child 68 and hands off to child 69. The fixture retries from the paired random seed if a draw preceded the first random child. It checks every previously emitted tick during that retry. It does not rewind the stream at the child emission.

## Timing

Ticks start at zero. The release column gives the first tick on which both links have cleared. Life starts at 15,500. Hit counts include the earlier point throw or projectile strike when present.

| Input | Child | Capture | Release | Hits | Opponent life |
|---|---:|---:|---:|---:|---:|
| Parasoul Soldier Call Point | 45 | 111 | 135 | 2 | 15,000 |
| Parasoul release, mirror | 45 | 197 | 229 | 2 | 15,000 |
| Parasoul release, Filia | 45 | 196 | 230 | 2 | 15,000 |
| Umbrella forward or back throw | 64 | 80 | 178 | 1 | 14,700 |
| Umbrella air throw | 64 | 76 | 198 | 1 | 15,000 |
| Umbrella late Wishmaker | 69 | 182 | 280 | 2 | 15,500 |
| Squigly Whip Stance M, mirror | 51 | 44 | 88 | 1 | 14,900 |
| Squigly Whip Stance M, Filia | 51 | 42 | 84 | 1 | 14,900 |
| Fukua Shadow Clone M | 10 | 54 | 80 | 2 | 14,750 |
| Eliza Servant Summon H | 35 | 43 | 71 | 1 | 15,500 |

The corresponding release inputs for Squigly, Fukua and Eliza shift both times by 90 ticks. Parasoul deals 200 on capture and 300 on release. Fukua's first marker does no damage and the second deals 750. Wishmaker's two markers and Eliza's single marker leave life unchanged.

The ground throw releases its point link at tick 76 and the air throw does so at tick 72. The opponent remains on throw stun record 20 for four ticks after the point link clears. The new child link then selects record 45.

The 169-tick ground throws and 177-tick air throws end while the bubble still holds the recipient. A fresh offline x86 pass reproduced the 20,368 cached ticks and verified both native links across all 96 inputs. Extending each of the 24 short bubble inputs by 145 neutral ticks verified the releases and subsequent departure from throw stun. These 3,480 extra ticks are outside the host comparison. A complete input window does not establish a full wake-up sequence.

## Where the frozen Windows trace diverges

The following samples use trace build `643de77a` and the saved `build/roster-spawns` reports. The first differing fields describe observations at the end of the tick. They cannot establish the order of calls inside the Windows executable by themselves.

| Sample ID | Tick | Original | Windows trace |
|---|---:|---|---|
| `parasoul.vs-filia.p1.s-soldiercall-point.special.r` | 110 | Filia move 20, record 9, facing 0 | Move and record −1, facing 1 |
| `umbrella.vs-filia.p1.back-grab.throw.r` | 43 | Point X 1479, recipient X 1559.5 | Point X 1480.66663, recipient X 1561.16663 |
| `umbrella.vs-filia.p1.forward-grab.throw.r` | 76 | Recipient hitstop 3 | Recipient hitstop 2 |
| `umbrella.vs-filia.p1.air-grab.throw.r` | 72 | Recipient hitstop 3 | Recipient hitstop 2 |
| `umbrella.vs-filia.p1.wishmaker-late.release.r` | 182 | Second hit, opponent move 336 record 45 at (2280, 57) | One hit, move 213 record 1 at (2281, 64) |
| `squigly.vs-filia.p1.whipstance-m.special.r` | 41 | Filia move 20 record 12, facing 0 | Move and record −1, facing 1 |
| `fukua.vs-filia.p1.s-shadowclone-m.special.r` | 54 | First hit, move 336 record 0, pose 702 at X 2333 | Zero hits, move 20 record 16, pose 15 at X 2280 |
| `eliza.vs-filia.p1.s-servantsummon-h.special.r` | 43 | First hit, move 336 record 2, pose 710 at (2277, 29) | Zero hits, move and record −1, pose 12 at (2280, 0) |

### Native attachment evidence

In `scripts/roster_spawn_captures.py`, `capture` and `_HelperLink.attach` check the link owner and opponent. In `scripts/filia_reference.py`, `_Throw.attach` reads child slot `0x6F` before taking its absolute value. A negative sign releases the link. The selected target record is the absolute value minus one. `_Throw.settle` handles the count in `0x73` independently of damage in `0x74`. A child can add a hit without changing life. The point's `holding` field stays clear during the child attachment.

On Squigly, slot `0x39` selects carrier motion. `_follow_carrier` uses the spawner at offset `0x2E4` and the previous position at `0x304`. Measured along the attack direction, the opponent moves 49.5 units from capture to record 31 in the mirror and 45.5 against Filia. At release the respective offsets from the initial capture position are −567.5 and −511.5. These observations cover the neutral recipient inputs in this set.

### What remains to isolate

* In `tests/filia_trace.cpp`, `Observation::sample` handles the grabbed state without selecting a move cursor. `replay` reconstructs `Throw_Stun` from the opposing point's `throw_playback` and checks its sprite. That path does not inspect an independently capturing effect. A −1 cursor can therefore be an observation gap. A diagnostic should identify the active effect, record its selector and validate the opponent's actual sprite before assigning a cursor. Cursor reporting alone cannot explain wrong positions, pose or hit counts.
* In `src/main_menu.cpp`, `resolve_scripted_projectiles` marks the shadow, Albus, Silver Chord and Parasoul capture branches as attached. The separate `capture_entries` path calls `advance_practice_effects(false, id)` before the tick returns. The listed branches do not enqueue that call. `advance_practice_effects` applies capture damage, pose, positioning and release. A same-tick update is a candidate explanation for the missing initial pose and count in Eliza's and Fukua's traces. Validate the actual entry tick, link selector and motion before applying a change. The Parasoul and Squigly samples already differ one tick before their measured child contacts.
* The two Umbrella hitstop differences occur on release of the point link, four ticks before the child recaptures. Inspect point release and the pause decrement separately. The back throw's first X difference occurs even earlier, before child emission.

## Reproduction

```powershell
python -B tests/roster_spawn_captures_test.py --reports build/roster-spawns
python -B tests/roster_spawn_captures_test.py --reports build/roster-spawns --live --build build/roster-w24
```

The first command reads saved inputs, host results and independently generated original traces. It checks all eight placements per input, the exact record changes, hit and damage timing, and the intended move or throw. It reports host differences separately. The optional second command replays the original offline, checks both pointers on each tick and extends the 24 short bubble cases. It leaves the saved traces unchanged.

The adapter stops on an unrecognized grab route, an overlapping capture, a paused helper, unsupported carrier relations or non-neutral recipient input during a child hold. This sample does not establish escape behavior, arbitrary interruptions, overlapping helper captures or cross-matchups against any other unfinished fighter.
