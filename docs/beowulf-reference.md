# Beowulf reference clip audit (2026-12-05)

**Native-flow correction verified on 2026-12-10.** The initial function audit
found capture bookkeeping, transient-reset and scheduling mismatches. Those
identified mismatches are corrected and the bounded native comparisons pass.
See [Beowulf function parity audit](beowulf-function-parity.md) for evidence,
implementation scope and the limits of the comparison.

Reference: `8mb.video-wOh-aYnm1u9v.mp4`, supplied locally from
`E:/C-drive-archive-2026-11-03/Downloads/`. The clip is 8.167 seconds,
1920 by 1080, approximately 30 frames per second. It shows Beowulf against
Annie and ends with four hits and 3,143 damage. The recording does not provide
a complete input transcript. Exact route, frame timing and damage parity have
not been established.

The initial audit exposed an EX Fisherman Slam regrab failure. The adapter now
uses generic authored conditional links between immediate evaluator passes,
including self-links, rather than special-casing Fisherman Slam or Bulldog.
Cached eligibility is consumed before the next record clock update.

Capture hit counts and signed damage are independent channels. Each evaluator
pass clears transient values, evaluates the base record and conditional
variants, and settles capture results before subsequent victim reads. Native
timer conversion and the one-update-plus-500-repeat limit are covered as well.

`beowulf-moves-test <data-directory> --grab-sequence` checks normal throw into
EX Fisherman Slam, regrab and a final regular Fisherman Slam against Annie in
both facings. It verifies the EX flag, victim retention, acceptance of the next
slam, independent grab-entry hit accounting, both damage events, final release
and recovery. This is a focused
regression for the exposed regrab bug, not a claim to reproduce the entire
four-hit reference. The check also runs at the end of the regular Beowulf suite.
The focused check passes in both facings with three hits and 1,912 damage:
one zero-damage grab-entry hit and two damaging slams. Its route is not the
clip's complete four-hit route.

Full pin/referee callbacks, Hype resource/HUD parity and the reference's exact
four-hit inputs remain outside the verified coverage.

The broader Beowulf suite currently stops at `Combat damages Parasoul: 124
facing=1`. Rebuilding and running with the pre-audit Beowulf adapter reproduces
the same failure. This audit does not resolve that separate crouching-LK issue.
The FOIT script, capture and damage CTest cases pass.
The new `beowulf-playback` and `beowulf-capture-gameplay` cases pass too, and the
portable Release runtime is updated.
