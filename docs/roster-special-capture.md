# Point captures from non-throw commands

`scripts/roster_special_capture.py` extends the paired original executable fixture after its scene and ordinary throw adapters. It handles a successful native capture at `004A0F82`. Both pointers must already link the owner and the victim (`+338`, `+334`). The original selector must resolve the expected success move. A missing link, unknown successor or unavailable helper target stops the measurement. Other capture commands still follow the previous handler.

## W37 comparison

The following counts cover mirrored matches and matches against Filia in both physical slots and both starting directions. The retained ticks were compared field for field with the W37 original measurement before comparing the new, longer timeline against the W37 host.

| Attacker | Attempt → success | Streams | Retained ticks | New total ticks |
| --- | --- | ---: | ---: | ---: |
| Umbrella | 143 → 144 | 24 | 1,040 | 2,824 |
| Beowulf | 229 → 230 | 16 | 1,376 | 3,312 |
| Eliza | 243 → 247 | 16 | 1,664 | 5,072 |
| All | | 56 | 4,080 | 11,208 |

All 56 traces reached the end of the input without an unsupported transition. W37 differed from the extended original in all 56. Beowulf's 16 streams had already diverged before the old stop. The remaining 40 first differed on the handoff.

Independent fresh runs of the forward throw and standing heavy kick whiff with the attacker as P1 facing right against each permitted opponent preserved all 1,452 ticks in 12 existing traces. The two Beowulf forward throws retained their W37 host difference on tick 26. The other 10 controls matched the W37 host.

## Original observations

Times are zero-based. Run `python -B tests/roster_special_capture_test.py -v` with the local reference prerequisites to check the routes, guards, actor order and helper timing.

* Umbrella enters `s.HK_Grabbed` on tick 36 and links the victim's `Throw_Stun` via selector 22, later 26. The medium kick cancel shifts this sequence by 22 ticks. The point lookup at `004971F0` reads the actual record's second sprite entry. The release marker has a null sprite, so using the previous visible pose for its named point changes the release coordinates.
* On tick 59 the paired object queue receives child 45, `FloorSplat_Hit`, with the victim in `+2E0`. Selector −32 unlinks on tick 62. The list traversal at `0058C0A1` retains the victim across the owner's update. The test restores the measured actor bytes on either side of this owner update and lets the original list choose the next actor. It observes a victim visit at `0058C103` with the owner in P1 and `0058C1A8` with the owner in P2. The unfrozen victim enters `Floorbounce_Fly` that tick. Child 45 hits Filia on tick 64 or Umbrella on tick 66 for 1,200 life. The cancel has three total contacts, the standalone attack two.
* RushGrab compares its attack to the defending body returned by `00497670`. At `0049E6F3` the P1 right-facing mirror attack ends at X 2,187 on tick 40, exactly the left edge of Beowulf's body. Filia's body begins at 2,227. The attack reaches 2,222 on tick 41 and 2,257 on tick 42. Filia's outstretched arm overlaps earlier but does not trigger the grab. Releasing held buttons shifts these contacts by 90 ticks. The spent descriptor carries into move 230. In the mirror, propagating the submitted step to the victim yields X 2,232.349853515625 on tick 42. Subtracting the thrower's rounded positions instead introduces a one-unit error in the last place.
* Beowulf's `s.RushGrab_Catch` and `GrabMode_Stand` read the viewport edges in `0F` and `10`. The fixture refreshes them with `00498423..00498456` during linked selection. The measured streams end in GrabMode with the victim still held.
* Eliza's `s.Sek_SuperLunge` enters move 247 on tick 104 and unlinks on the immediate rescan. By tick 316 the attack shows 18 contacts and the opposing point has 14,140 life.
* The first strike of Eliza's move 248 resolves the source's `81:40` cap and leaves a horizontal request in the target's `CA`. In the P1 right-facing run against Filia, the late attachment pass at `0058E750` sees X 2,185, CA −60 and two stop ticks on tick 121. The frozen movement call at `0058C828` consumes the request on tick 122. The live body moves to X 2,125, while script slot `A0` retains 2,185 until a new scan. P1 sees the older value on tick 124 because the target in P2 has yet to scan. With Eliza in P2 the target has already refreshed its script coordinate. The test samples the native actor directly in both orientations and slots against both opponents.
* At tick 219, move 249's last marker sets A8 and A9. The tick override consumes A8 and leaves A9 at zero before the selector enters move 250. Its immediate link to move 251 succeeds on this same tick. The regular and minimum-meter inputs give the same 18-hit sequence.

The measurements only cover these input lengths and the paired fixture's modeled scene. The actor-order check substitutes the measured owner update, then executes the original victim dispatch. It does not run an entire rendered match or establish cinematic and camera parity past the measured ticks.

## Related edge cases

The following checks use the same original actor fixture and both permitted opponents. Ticks refer to P1 facing right.

* Valentine's Izuna Drop uses the same body test as RushGrab. On tick 31 the lower attack reaches X 2,132. At the survey gap of 780 the other Valentine's arm overlaps but the body starts at X 2,211. The attempt stays in move 188 record 3. At gap 700 the body starts at X 2,131 and the original links the victim. Filia's body starts at 2,147 at that gap, so the capture still misses. At gap 650 the original links both opponents. The close controls stop at the reciprocal pointers. They do not establish playback after the throw.
* Beowulf's standing heavy kick takes the grounded stagger path on tick 24. The incoming script uses `9F` to compute 0.34 while `05` is 1 and `5D` is 11. The immediate `Hit_Stagger_Loop` record resets `9F` to zero. Its first pose remains visible through the 12-tick pause.
* Releasing medium Tackle after a held kick puts Beowulf at X 2,280.40576 against X 2,280. The side comparison at `004982FB..0049832C` uses integer origins and retains the facing from `+E0` on equality. The target remains standing on tick 147 and enters `TurnStanding` on tick 148.

## Why Valentine’s Operation needs a separate adapter

All 24 Operation streams remain outside this adapter. In the P1 right-facing trial against Filia, `Operation_GrabAttempt` reaches `Operation_Toss` on tick 60. On tick 66 child 24 requests capture ownership. Running `0049B7CB..0049B8EF` on the live child consumes flag `0x200` in slot `8F` (1,540 → 1,028), clears the point's `+338`, writes the victim into the child's `+338` and changes the victim's `+334` to the child. The point-linked victim was at X 2,095.667 before the claim while the child was at X 1,941. The claim alone does not move either actor.

The point-only fixture must stop at the attempt. The separate [Operation measurement](roster-operation.md) follows the child's attachment, the airborne recapture and the child's release. No post-transfer values from a point-only run count as evidence for that sequence.
