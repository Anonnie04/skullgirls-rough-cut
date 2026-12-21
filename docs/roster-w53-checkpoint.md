# W53 checkpoint and W54 restart

Paused at the user's request on 20 December 2026. The working tree is local and uncommitted on `main` at `3af4191`. Preserve existing edits and the local `build` directory. Do not reset, clean or publish. The original installation remains read-only.

## Verified on W53

Filia is the only fighter signed off, so each of the other 17 can face themselves or Filia. Continue in both slots and both physical directions. Review Parasoul first, then Peacock and Umbrella. Add an opponent only after completing the wider pass. Keep [other matchups](../DEFERRED_MATCHUPS.md) separate.

| Check | Result |
| --- | --- |
| Combat survey | 20,166/20,166 matching inputs over 3,174,528 original frames. Filia accounts for 622 inputs and 99,792 frames. |
| Filia | Passed the optimized suite, including all 176 additional team and intro checks. |
| Parasoul | [2,440 point inputs](parasoul-transition-audit.md) over 390,913 ticks. The original confirmed 2,294 actions and missed 146. |
| Peacock | [1,840 point inputs](peacock-transition-audit.md) over 286,096 ticks, including 96 equal misses. All 40 previously different cases now agree. Another 72 item-drop replays passed over 21,624 ticks. |
| Reserve and recovery | 5,836 confirmed outcomes and 168 identical misses over 224,900 reserve ticks. All 3,264 recovery checks matched over 307,904 ticks. |
| Selected intro playback | All 220 matched over 50,554 body and 55,636 prop observations. The corrected child order resolved four Beowulf and eight Marie differences. |
| Windows | 29/30 in the historical selection. The mixed interception count remains open. All 584 eligible samples agreed independently. |

The [per-fighter results](roster-first-results.md) and [parity ledger](../CHARACTER_PARITY.md) describe overlapping suites. Count equal original misses only as behavioral agreement. Keep them in the notes and withhold intended-action credit.

W53 uses trace `ddd61772`, intro `abc150ca` and playable `d2c936bc`. The working source includes later changes. The executable in `runtime` is still W53. See `build/roster-w53`, `build/roster-full53`, `build/filia-parity/roster-w53/summary.json`, `build/roster-first53/review` and `build/roster-windows53.log`. The review excludes Windows evidence, held-button selection and the new throw panel.

## Resume with four agents

Start in `D:\Steam\skullgirls-decomp`. The following local handoffs contain the exact commands. No W54 host build ran before the pause.

1. **Integration** uses `build/roster-p10-dev/RESUME-W54.md`. Check the working tree first. The air-grab award owner and paused reaction meter fixes are already in the shared source. The W53 zero-meter pilot matched 28/48, with eight Parasoul and twelve Umbrella differences. The isolated fixes matched all 48 over 8,240 ticks. Review the cumulative intro patch below before a single owner builds and snapshots W54. Repeat the focused pilot and the wider suites on that build.
2. **Character** uses `build/agent-character/p14/release/W54-RESUME.md`. W53 differed on 408 single-button entrances and 32 separate Peacock button combinations. The isolated ci26 fix passed 408/408 singles and 144 protected-mode checks but missed the 32 combinations. Review `build/agent-character/p14/ci27-ci24.patch` (SHA-256 `c0e8693bdc94a52052a6c6efa1e53d920c9e51147fb86b0e0d008a7f0d50edbc`). It includes ci26. It is unapplied and uncompiled. Verify singles, combinations, the 220 selected entrances and Filia's existing controls separately.
3. **Original reference** uses `build/agent-reference/p19/RESUME-W54.md`. Preserve `build/roster-first54/resources/captures`. The original bank already contains 408 zero-meter throws over 70,888 ticks. Compare restored and ordinary W54 playback against it. Keep the 16 extra held aliases as diagnostics. Recheck the 216 resource controls, 128 meter selections and 816 Stunt Double cases.
4. **Coverage** repeats the Parasoul and Peacock audits on W54, including the 31 historical controls and the 72 item selector cases. Continue the remaining first-pass inventory in order. Use the original move tables and the latest review queue. The queue counts items to inspect, including internal states.

## Windows evidence to finish

The 750 samples against an expected 748 in `peacock-interceptions` include unfinished opponents. Retain the original assertion and defer the mixed test until eligible. See `build/roster-p10-dev/guards53.json` for 584 eligible samples, 260 interceptions, 160 protected points and zero differences. W53 did not run the new separate CTest.

The W54 source adds `roster-interceptions`. Before certifying it, correct the roster-only report in `scripts/compare-projectile-clashes.py` to record zero full projectile trials and 38 helper trials. Add an explicit scoped mode to `tests/roster_windows_test.py` that validates the 29 eligible historical tests plus this separate test, the original sample data, counts, binary identity and deferred test name. Preserve the default historical suite. Do not use a scoped result to close the original failure.
