# Cerecopter and Eliza category callbacks

The [original adapter](../scripts/roster_action_categories.py) handles three
point moves that stopped in the paired replay. It admits only the listed
FOIT operands and runs the whole expression chain through the installed
dispatcher. The original game directory remains read-only. A previously
stopped case is replayed from its first input.

| Move | Native category edit | Hash | Result slot |
| --- | --- | --- | --- |
| Cerebella 185, `s.Cerecopter` | Add at record 27, variant 1 | `69A3DCA5` | `92` |
| Eliza 178, `s.Twirl_M` | Add at 4 and remove at 9 | `7714004E` | `3A` |
| Eliza 207, `s.Sek_Summon` | Add at 3 | `EB2C76F8` | `3A` |

`0048C260` resolves the actor and its current move through slot `27`.
Opcode `76` uses `0069DD30` to insert a tag unless it already exists.
Opcode `77` removes a matching tag. The offline fixture supplies empty
storage using the pinned [registry helper](../scripts/roster_categories.py).
Each point has its own map even in a mirror. A private copy in the move
table arena avoids aliasing Annie's and Marie's registry. The original
`0069DC70` query independently checks insertion, duplicate rejection,
removal, unique actor membership and replay reset. Unrecognized callbacks
still stop.

## Grounded Sekhmet

Moves 217, 220 and 226 can request blood child 65. The adapter checks each
pair of transformed attack and hurt rectangles for strict separation.
It also restores child 65 and the source predicate list at entry to
`0049E470`. The Stab predicate includes a fourth comparison that reads
last-contact slot `AE`. A miss requires the native branch at `0049EBCD`
with AL zero and no strike. Overlap stops the replay except for the
standing Filia case below.

For right-facing P1 at gap 780 the masks at ticks 4–6 are 4, 5 and
17, 33 or 65. The point is its own owner at `+2D4`. Record 2 of moves
220, 217 and 225 charges owner slot `40` by 200, 250 or 500. The separate
controller drains two life each tick. Starting at 15,500 life, the observed
values are 15,298 at tick 23 for light, 15,244 at tick 25 for medium and
14,994 at tick 25 for heavy. The below-threshold Scarab input uses mask
49 and 299 meter and follows the light summon path.

### Grounded Axe against standing Filia

The 1,000-damage hit in move 226 overlaps Filia at gap 780. In the
right-facing P1 trial the post-contact predicate returns true at
`004A120A` on tick 43. At `004A1211`, Filia's last-contact pointer
`+2E0` points back to Eliza. The paired spawn scene snapshots the
request, then runs the original child 65 with the attacker's unchanged
category, count, timer and random state. The adapter checks these inputs
again after the reaction. It rejects pre-existing blood, a changed owner,
guarded contact, missing requests and unexpected births.

The new drop enters `Blood_Fly_Loop` at (2197, 41) relative to the floor,
with local horizontal and vertical velocities 13 and 15. Eliza's slots
`8B` and `43` read 1 and 720. By tick 120 the drop is in
`Blood_Ground_Loop` at floor height. The timer and movement run on
the existing native child clock. This trial does not establish behavior
for collecting the drop, a second summon or an occupied blood manager.

The incoming script on Filia writes through the last-contact relation
`81:40`. Opcode 8 reads the source's [FOIT default](gameplay-accuracy-2026-12-02.md)
through `0048C0D0` and `00491950`. The offline comparison starts both
fighters at 15,500 life and retains Eliza's 14,300 default. In this setup
Eliza has 14,958 life on tick 42 and 14,300 after the cap on tick 43.
Filia has 14,500 and the two stop counters read 13 and 14. These are
fixture-specific life values.

## Focused measurements

Fresh runs used the W37 frozen inputs and FOIT exporter, with both absolute
assignments and facings, in mirrors and against Filia. Each earlier original
prefix was checked before comparing any added ticks. The table reports
original replay coverage separately from host agreement.

| Family | Inputs | Complete | Previously checked ticks | Freshly checked ticks |
| --- | ---: | ---: | ---: | ---: |
| Cerecopter | 16 | 16 | 1,536 | 3,312 |
| Twirl M | 16 | 16 | 896 | 3,312 |
| Grounded Sekhmet L | 16 | 16 | 992 | 3,312 |
| Grounded Sekhmet M | 16 | 16 | 992 | 3,312 |
| Grounded Sekhmet H | 16 | 16 | 992 | 3,312 |
| Scarab below threshold | 8 | 8 | 136 | 2,536 |
| Standing LP controls | 16 | 16 | 1,688 | 1,688 |
| Total | 104 | 104 | 7,232 | 20,784 |

The first pilot stopped at tick 43 or tick 133 for the delayed heavy
summon against Filia. The second pilot preserved all 704 ticks of those
eight prefixes and completed all 1,656 ticks. The other summons stay
separated. The local host and restored replay matched every checked
tick. The first host pilot also matched all 4,080 ticks of 24 aerial
summon controls. The second host pilot measured only the newly expanded
eight inputs.

Held records in the aerial Lunge, Axe and Cartouche update motion every
tick. In the medium aerial trial, Axe reaches the floor on tick 53 in
move 230, record 1, with 492 ticks left and vertical velocity −60.
The next scan enters move 231, record 2, with two ticks left and the
same vertical velocity.

Run the [original-only checks](../tests/roster_action_categories_test.py)
from the repository root with the local exporter.

```powershell
python -B tests/roster_action_categories_test.py --dump build/roster-w37/skullgirls-foit-dump.exe -v
```
