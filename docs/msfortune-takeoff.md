# Ms. Fortune takeoff input comparison

The first-airborne-frame audit adds 56 inputs and 6,080 original ticks, separate from Ms. Fortune's frozen 1,056-input combat survey. Six aerial normals cover the mirror and Filia, both player slots and both physical directions. Eight further controls walk backward before holding crouch. Inputs and reports are under `build/msfortune-agent/takeoff-w53`.

W53 trace `ddd61772` has 48 differences, all first observable on tick 8. After four idle ticks and four held Up ticks, a fresh attack enters the requested aerial normal in the original. For LP this is move 127, record 1, pose 327. The host remains in JumpRise_N 73, record 1, pose 123 and loses the attack edge. Both already have height 32 and vertical speed 30.5. Every original completes, and ordinary and restored host playback agree with each other throughout all 6,080 ticks.

The eight walk-to-crouch controls agree in full. Their requested Crouch destination is not separately displayed in the original, so they retain their `unreached` grades and carry no intended-action credit.

`tick_msfortune` now reuses the existing `animate_with_takeoff` handoff. The ordinary command scan and the scan after the authored launch marker share the same transition selector, normal dispatcher, meter gates and entry function. Existing Axe Kick, Rekka and TailDive immediate meter checks remain in the same rescan callback. No new move-specific aerial input exception or second motion integration is introduced.

The character suite adds all six normals in both facings, checks their first record and the native rise values, and repeats the takeoff from a saved fighter state. The focused mode loads only animation data:

```powershell
build/roster-w57/msfortune-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w57 --cases build/msfortune-agent/takeoff-w53/inputs.jsonl --out build/msfortune-agent/takeoff-w57
```

The snapshot must contain the rebuilt trace and the unchanged pinned exporter. Original bank `befa680726f195fbb778b867e38df6a7fc83e86147348f69abd0bdba456cc900` is reusable from `build/.roster-reference`. Input SHA-256 is `976af0042769f5bc7520530cef9420e4fbfb03582361d06211ff5d2437224f8e`. Preserve the W53 report as the failing baseline.

The final W57 trace `887b0298` matches all 56 unchanged inputs through 6,080 ticks, with 48 confirmed actions, eight equal original crouch misses and no rollback differences. See `build/roster-takeoff-w57/msfortune`. A separate [unseeded double-jump comparison](roster-takeoff-mobility.md) also confirms all eight Ms. Fortune assignments over 872 ticks on the same trace. The shared ordered takeoff handoff preserves this movement command as well as normal attacks.

This work does not establish the full head/recall lifecycle, simultaneous head and assist contacts, live combo-earned burst or OTG opportunities, full team interruption, or rendered head/HUD behavior. Earlier head and recall evidence retains its recorded scope in [the head setup notes](roster-head-setup.md) and [recall audit](msfortune-recall-cancel-2026-12-03.md).
