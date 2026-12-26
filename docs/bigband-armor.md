# Legal Brass Knuckles armor

`scripts/bigband_armor.py` adds complete legal charge, contact, retaliation and recovery sequences. Each starts at neutral with zero meter and a gap of 95, holds down-back for 36 ticks, and presses forward with LP, MP or HP at tick 40. The opponent either remains neutral or presses LP at tick 36. No reaction, armor count, damage, contact or successful command is prepared.

The 48-input panel covers three strengths, two opponent input sequences, mirrors and Filia, both player slots and both physical directions. Each timeline lasts 300 ticks. Eight light-Brass jab controls require a genuine interruption and no retaliation. Sixteen medium/heavy jab controls require actual damage, an armor-count decrement while Brass Knuckles remains active, a later successful punch and recovery of both actors. The other 24 controls require the unopposed punch and complete recovery.

The ordinary paired reference conservatively stops at Big Band's temporary incoming-script record. The scoped `bigband_armor_reference.py` bridge handles only the authored Brass Knuckles tick records in moves 180–183 and 185–187 while a live incoming hit and positive armor count are present. It reuses the original x86 `0049ADD5..0049AFD1` temporary save/restore pass from `painwheel_armor_reference.py`; both files contribute their real source digests to the new original bank. The native record clock, expression evaluator, contact procedure, damage calculation, motion and retaliation remain independently executed by the existing paired fixture. Importing this helper does not install it in the historical roster reference.

The native pilot against a Big Band jab enters medium Brass at tick 40, absorbs the jab at tick 42, reduces armor from two to one and life from 15,500 to 15,350, then retaliates on tick 67 and returns both fighters to Stand. Its full 300 public frames match W57. The same jab interrupts light Brass and deals 450 damage. The original-only armor count is a witness for the requested path; it is not a direct comparison of every hidden host counter.

## Verified candidate

W57 and C59 each matched 46 of the 48 complete timelines. The two retained differences were P1-left heavy Brass mirrors, with or without the earlier armor hit. At tick 124, or tick 131 after the absorbed jab, the original Sliding_Loop victim reached X 741.548095703125 and the host remained at 741.5480346679688. Every earlier public frame agreed. The original `0049C840` clipped the incoming velocity before adding it to the position. The host omitted Sliding_Loop from that path, integrated first, then reconstructed a rounded displacement for clipping.

The candidate adds Sliding_Loop and Sliding_Loop_NoTech to the existing reaction preclip list. It changes no input, reference observation, tolerance or outcome grade. The actual shared source remains with the integration owner; the proposed patch is `build/agent-bigband/sliding-preclip.patch`, SHA-256 `db32d22b285063c2253dc9837c2b5782bdf8142842bedff7b15625b00f0376bf`.

The private build in `build/agent-bigband/preclip60` was copied after verifying all source hashes against C60 aggregate `1c4a44b3e22b0dff0f019a65da173dbe5c009808b08f50826521c9381ff81f66`. Its manifest pins 143 copied source, test, library, support-object and exporter files, the compiler/link response files and the parent C60 trace. The candidate trace SHA-256 is `a085db24eb130e243684ff082ccbbd75ef0219186f7d89b04c8378d354ac536e`.

On that candidate, **all 48 inputs match across 14,400 ticks**, all 48 original outcome checks pass, and restored and reversed-order playback have zero differences. The separate saved verifier also exits zero. This includes 24 unopposed hits, eight light-Brass interruption controls and 16 actual medium/heavy armor absorptions followed by retaliation and complete recovery. See `build/agent-bigband/armor-preclip60/report.json`. The original bank remains `e364336f9da564c5742f3e88054967efca447ee9506c2f2a76113a35673ad3b8`, and the input cohort digest is `59de0656a8b49b4567ce8506120ab8bcff128b440ee712179f6dc6db74df3dc5`. An integrated build must repeat this replay before receiving the candidate's passing credit.

The five offline regression tests check the legal input matrix, require absorption and later retaliation, reject incomplete recovery and changed execution order, constrain the temporary-record scope and verify the reused native helper's dependency hash. The shared native temporary-pass test also passes all six original save/restore controls.

```powershell
python -B scripts/bigband_armor.py --build build/roster-w57 --out build/agent-bigband/armor-w57
python -B scripts/bigband_armor.py --build build/roster-w57 --out build/agent-bigband/armor-w57 --verify-only
python -B tests/bigband_armor_test.py
python -B tests/painwheel_armor_test.py --native --build build/roster-w57

# Passing private C60 candidate; retain the W57 and C59 failing reports.
python -B scripts/bigband_armor.py --build build/agent-bigband/preclip60/bin --out build/agent-bigband/armor-preclip60
python -B scripts/bigband_armor.py --build build/agent-bigband/preclip60/bin --out build/agent-bigband/armor-preclip60 --verify-only
```

Use a fresh output folder and the same original cache to replay a later integrated trace. The saved verifier checks the actual binary, original files, complete case identities, ordinary playback, restored playback, reversed case order and recomputed results. A changed report or a matching replay without its required legal outcome is rejected.

This milestone does not establish all armor-breaking attacks, multiple hits exhausting armor, all cancel boundaries, parry input windows, five-bar performance, live team interruption, audiovisual presentation or full character acceptance. Those requirements remain assigned to Big Band's continuing pass.
