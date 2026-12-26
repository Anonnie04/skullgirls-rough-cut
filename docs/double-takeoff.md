# Double takeoff inputs

The additional input panel covers six aerial normals against Double and Filia, in both player slots and physical directions. Eight walk-to-crouch controls stay separate from intended-action credit. The 56 inputs contain 6,080 measured original ticks and do not overlap Double's frozen 1,080-input combat survey. Inputs and failing W53 evidence remain in `build/roster-takeoff-w53/double`.

W53 trace `ddd61772` loses all 48 aerial inputs on tick 8, after four idle ticks and four held Up ticks. The original already starts the normal while the reconstruction displays JumpRise_N. Original j.LP enters move 126, record 1, pose 264, with one record tick remaining. Both versions have height 34 and vertical speed 32.16666793823242. The eight crouch controls agree throughout but do not display their requested destination, so their `unreached` grades remain notes. All original timelines complete and ordinary/restored W53 execution agrees.

Double now sends its existing command selector and meter-gated entry through the common post-launch handoff. The shared `finish_takeoff` helper preserves the earlier `animate_with_takeoff` behavior while letting Double retain its returned displacement. Morphing, Moai, Rush Hour camera fields, health settlement and pending motion still use the existing animation and integration functions. The extra scan only follows an authored Jump_Start-to-JumpRise transition.

The character suite adds six normals in both facings, checks their original first move, record, pose, duration and rise values, and repeats 32 frames from a restored pre-input fighter. Focused validation loads only Double's animation table:

```powershell
build/roster-current-release/double-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build build/roster-w55 --cases build/roster-takeoff-w53/double/inputs.jsonl --out build/double-agent/takeoff-w55
```

Use the rebuilt trace and unchanged pinned exporter. The original reference bank is `c244049b5fa82f23a1a94ca190357667f277e7b6c3d0dbd1f0c7cfb1eb839a1b`, and the input SHA-256 is `57b58786b0da2174abfc665ca90c0b0779ea177bcfcb7a31448d62ce9c757e8a`. W57 trace `887b0298` subsequently matched all 48 aerial inputs and retained the eight equal crouch notes through all 6,080 ticks, with no restored-execution difference. The verified report is `build/roster-takeoff-w57/double/report.json`.

This panel does not complete Double's wider first pass. Existing transformation, Moai, reserve, throw and team measurements retain their finite scopes. Live combo-earned burst and OTG, full team interruption, arbitrary transformation chains, additional opponents and presentation need separate evidence.
