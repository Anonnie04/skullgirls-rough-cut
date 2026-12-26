# Squigly charges through a regular tag

The private candidate preserves Squigly's Dragon and Serpent charge counters when returning from the bench. The prior host retained the charged flags but rebuilt both progress slots as zero. All 16 candidate round trips match the independently measured original resource milestones and reproduce their complete host return timelines after restoration. The unchanged private baseline matches four uncharged controls and differs on the 12 charged controls.

The matrix covers no charge, Dragon, Serpent and both charges in each player slot and facing. Charges are earned with down, down-forward, forward plus LP or LK, 180 held-button updates and a fresh same-family button to cancel the stance. No charge flag or counter is assigned by the fixture. Both tags use MP+MK. The host waits for a recovered Filia, then requires the return to recover through Squigly's authored entrance into Stand, with no pending tag, departure or entrance. Its observed return path includes moves 545, 546 and 21; a slot assignment alone cannot pass.

The original actors keep their memory throughout both outgoing requests and the stage handoff. Original local `63` is the Dragon progress counter; `64` is the Serpent counter, and both cap at the installed threshold 40. Bits 15 and 16 indicate the charged stances. The original retains each earned counter and flag on the bench and after the incoming animation. The native fixture executes Flame child 56, including its owner-presence bookkeeping; it does not silently omit the Dragon helper.

The original panel has 16 complete owner timelines, 32 stage handoffs and 13,488 ticks. It uses `team_native_handoff.py` for the recovered stage prefix and actor handoff callers. These are owner-phase and handoff controls, with a declared two-member team. They do not represent a complete six-actor stage/contact loop. Host waits are adaptive, so the original and host tick totals are not presented as frame-for-frame collision parity.

The standalone host observer records every tick through both recovered tags and then repeats the full return timeline from a saved state. The candidate's 16 comparisons pass; its full log contains 12,768 ordinary ticks and 3,488 repeated return ticks. The frozen source and library inputs were copied from the authoritative patched Valentine snapshot manifest, then pinned separately for the unchanged and corrected Squigly candidates. That snapshot already includes Valentine's separate persistence changes and has no prior Squigly counter persistence.

The proposed patch stores both progress slots per team member, restores them before incoming authored records, retains a living owner's latest values and includes the saved counters in the shipping logical checksum. The resumed actor exposes them through the existing scripted-state path; this adds no separate AI model or special resource arithmetic. Runtime checksum perturbation and independent AI-decision comparisons are separate checks for integration.

The private correction is in `build/agent-squigly/charge-persistence-c60.patch`. It applies to the read-only C60 source without changing that source during this audit. `build/agent-squigly/counters-baseline/manifest.json` and `counters-fixed/manifest.json` pin all 136 inputs for their private compiles. The private milestone records binary, source, patch and result digests in `build/agent-squigly/charge-milestone.json`.

```powershell
python -B tests/squigly_team_charge_test.py
python -B scripts/squigly_team_charge.py --build build/roster-w57 --out build/agent-squigly/native-replay
python -B scripts/squigly_team_charge.py --build build/roster-w57 --out build/agent-squigly/candidate-replay --reference build/agent-squigly/native-charges/report.json --host build/agent-squigly/charge-counters-fixed.exe --host-manifest build/agent-squigly/counters-fixed/manifest.json
```

The owned observer source is `tests/squigly_charge_team_test.cpp`; an optional CMake target patch is `build/agent-squigly/charge-team-target.patch`. Recompile it against the final common source and repeat the same 16 original milestone comparisons before adding this result to a shared-build ledger. The four Python verifier tests reject missing or altered input matrices, invented starting charges, changed stage resource transfers, omitted Flame execution, missing host cases, false grades and failed restoration.

This milestone does not establish partial-charge interruption behavior, every assist or DHC route, incoming tag contacts, charge HUD pixels, audio, arbitrary team order or complete Squigly acceptance. Those remain separate from the confirmed full-charge regular-tag resource continuity.
