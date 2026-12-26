# Umbrella input transitions

`scripts/umbrella_transition_audit.py` adds 176 inputs and 33,936 original ticks, separate from the frozen combat survey. Each of its 22 families covers the mirror and Filia, both player slots and both physical directions. The fixture calls the existing original x86 selectors and records their immediate destinations as well as the displayed frames. It does not reconstruct a hidden input branch from its visible successor.

The frozen W53 trace (`ddd61772`) produced 88 confirmed comparisons, 24 equal-frame notes and 64 gameplay differences. Every original reached the final input. Ordinary and restored host playback were compared across each entire timeline. The original banks and raw selector events are under `build/umbrella-agent/native`; the inputs and report are in `build/umbrella-agent/transition-w53`.

Two implementation errors account for the first differences:

- On tick 8, Jump_Start_N 77 selects Jump_Start_EndBranch 81, JumpRise_N 84, Normals 122 and the requested aerial attack during one original update. W53 displays JumpRise_N for an extra tick. This affects 48 inputs covering the air kara throw, held j.LK, j.MK reverse chains and float release. Umbrella now uses the existing `animate_with_takeoff` handoff before motion integration.
- On tick 51, leaving WalkBack_Loop 31 for Crouching 23 retains the incoming horizontal speed for the original drag update. W53 clears it early. In the P1 right-facing mirror, the original moves from X 1,383.5 to 1,382.5 while the reported velocity reaches zero. W53 stays at 1,383.5. This affects 16 charge-to-snap attempts. The Umbrella driver now lets Crouching retain that speed until the authored movement update.

The integrated W55 trace `75d5dfdb` agrees on all 176 complete timelines and all 33,936 ticks, including restored execution: 108 confirmed outcomes and 68 equal-frame notes. All 112 earlier behavioral agreements remain intact and all 64 earlier differences now agree. The input bytes, reference key, original frame hashes and raw selector events are unchanged from W53. W55 also retains every W54 result exactly. The frozen W53 report remains a failing baseline.

The eight immediate charge-release inputs select 138 and 139 in the same tick. Their conservative existing outcome check cannot find a separately displayed source 138, so they retain a note despite the raw selector evidence. The post-roll attempts also retain their existing original outcome grades. The second kara snap target 261 has no incoming input link in the installed table; its attempts are negative observations, with no intended-action credit. The first kara snap target 259 is selected from Slurp 'n Slide 218.

The independent test reads every compressed original, checks the executable and fixture identities, and repeats ordinary and restored host playback. Its optional review output preserves the candidate input ordinals for each observed source and destination. It never identifies a particular ordinal from the destination alone. Historical differences require the explicit `--allow-differences` option; omit it when validating the corrected build.

```powershell
python -B scripts/umbrella_transition_audit.py --build build/roster-w53 --out build/umbrella-agent/transition-w53 --cache build/umbrella-agent/native
python -B tests/umbrella_transition_audit_test.py --build build/roster-w53 --reports build/umbrella-agent/transition-w53 --cache build/umbrella-agent/native --review build/roster-first53/review --allow-differences

# Use a fresh report folder with the rebuilt trace. Reuse only the pinned original bank.
python -B scripts/umbrella_transition_audit.py --build build/roster-w55 --out build/umbrella-agent/transition-w55 --cache build/umbrella-agent/native --cached
python -B tests/umbrella_transition_audit_test.py --build build/roster-w55 --reports build/umbrella-agent/transition-w55 --cache build/umbrella-agent/native --review build/roster-first53/review
```

Both W55 commands exited zero. The validator repeated ordinary and restored host execution against every saved original and regenerated the input review: 29 of the 76 residual destinations have point selector observations in this audit. The other 47 still need separate evidence. Candidate input ordinals remain individually addressable.

The final common W57 trace `887b0298` retains all 176 branch comparisons
through the same 33,936 ticks, including 108 confirmed outcomes and 68
identical notes. Its independent validator repeats ordinary and restored
execution against the unchanged originals and passes. See
`build/umbrella-agent/transition-w57/report.json` and
`build/roster-umbrella57.log`.

The W55 `umbrella-moves-test.exe` (`ac218f25`) also preserves the four resource panels from `build/agent-character/p14/release/final53`. Each command used a byte-identical copy of its original bank in a fresh report directory under `build/umbrella-agent/final55-resources`, reported `cached=true`, and exited zero:

| Panel | Matching inputs | Compared ticks |
| --- | ---: | ---: |
| Passive Hunger | 116/116 | 2,512 |
| Input-driven Hunger actions | 48/48 | 5,232 |
| Selected intro bodies and props | 12/12 | 2,220 body and 4,940 prop samples |
| Point and reserve Hunger | 192/192 | 960 |

The resource executable is byte-identical to the corresponding executable in `build/roster-current-release`. The original bank hashes, command exit codes and report identities are recorded in `build/umbrella-agent/final55-evidence.json`. These panels remain separate from the 176 branch inputs and from the wider combat survey.

W57 `umbrella-moves-test.exe` (`1970c20d`) repeated all four resource panels in fresh `build/umbrella-agent/final57-resources` folders: 116/116 passive Hunger inputs over 2,512 ticks, 48/48 input-driven actions over 5,232 ticks, 12/12 selected intros over 2,220 body and 4,940 prop samples, and 192/192 point/reserve Hunger inputs over 960 ticks. All four commands exited zero and reported `cached=true`; the pinned original files, input bytes, dependency keys and result records remain unchanged from W55. Full binary, bank and report hashes and exact commands are recorded in `build/umbrella-agent/final57-evidence.json`. The resource executable and frozen W57 source manifest remained unchanged throughout the run; the 176 transition cases are validated separately.

## Live guard-switch entry

`scripts/umbrella_live_stunts.py` uses the existing paired original contact, reserve selector and stage handoff functions. The point begins at neutral and blocks an actual jab. Both reserve slots, mirror and Filia opponents, both player slots and both physical directions are tested at 99, 100 and 500 meter. No guard state, accepted command or successful handoff is seeded.

All 48 inputs matched W57 (`887b0298`) through 3,424 original ticks. The 32 funded requests select the requested reserve on tick 22, switch the active point on tick 37 and reach the configured incoming assist action on tick 65. The 16 low-meter requests are rejected and match through all 82 ticks of recovery. Ordinary and reversed restored execution agree. The independent validator repeats both host orders and checks every original bank hash, dependency identity, visible point move and pose, life, stop, guard state, meter and incoming motion. Both commands exited zero.

The mirror jab first blocks on tick 13. On tick 20 the original still has one tick of hitstop; it has zero stop and 17 remaining stun ticks on the chosen command tick 22. Against Filia, tick 22 has zero stop and 12 remaining stun ticks. The earlier generic tick-20 pilot is preserved as three equal-frame notes under `build/umbrella-agent/acceptance1/live-stunts-pilot`; it receives no credit for the intended after-hitstop condition.

The positive original bank is `abc20f7b3996d08849296c7c2502893b5eee13a1eeadd9955d98959c50169b57`. Reports, native timelines, full host timelines, reversed restoration and independent evidence are in `build/umbrella-agent/acceptance1/live-guard`.

```powershell
python -B scripts/umbrella_live_stunts.py --build build/roster-w57 --character umbrella --visible --out build/umbrella-agent/acceptance1/live-guard
python -B tests/umbrella_live_stunts_test.py --build build/roster-w57 --reports build/umbrella-agent/acceptance1/live-guard
```

Choose a fresh report directory for a new build. This panel ends on the incoming assist's first action record. Extending those actual switched actors through contact, interruption and recovery remains separate work; the earlier seeded reserve and named-action panels cannot supply that continuation automatically.

This audit does not complete Umbrella's wider first pass. Live combo-earned burst and OTG opportunities, complete actions after a live guard switch, partner-dependent transitions, simultaneous or reflected bubbles, rendered Hunger presentation and unmeasured cancel boundaries still need separate evidence. The common intro selector and zero-meter throw panels are tracked in the [W54 restart notes](roster-w53-checkpoint.md).
