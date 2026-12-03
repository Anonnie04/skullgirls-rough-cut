# Ms. Fortune recall cancellation audit (2026-12-03)

The authored root move 161 (HeadRecall_Loop) has two links to 162
(HeadRecall_Cancel). Both require slot 0xa8 to equal zero and slot 0x1b to
be nonzero. Their input conditions require the Any Punch slot to be released
(state 1) or inactive (state 4). Startup move 160 sets 0xa8 to -1; records
in the loop clamp/decrement that value before cancellation becomes eligible.

The earlier host shortcut used only the originally held LP/MP mask and could
cancel regardless of this timer. During this audit concurrent workspace edits
removed that shortcut and enabled the authored link; those edits were retained.
This audit adds regression coverage for the current implementation: timer -1,
0 and +1 with released or neutral input, in both facings, plus replacing the
initiating LP with a freshly pressed MP. Only timer zero cancels; a fresh MP
keeps the call active through the native Any Punch input slot.

Evidence comes from the installed data02 Ms. Fortune FOIT transitions and
records. The native command comparison evaluator FUN_0048ce00 interprets the
slot-equality/nonzero tests, and FUN_0046c5b0 synthesizes Any Punch states.

Validation: rebuilt msfortune-moves-test and ran its entire suite successfully
(8.38 seconds). This includes the new cancellation boundaries and existing
head detach/recall/attachment, combat, team and save/restore scenarios. This
is not a frame-by-frame equivalence proof for the head's full movement path.
