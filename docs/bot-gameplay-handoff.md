# Bot gameplay investigation

Status: completed. The corrected build passed the bounded gameplay gate recorded
in `docs/checkpoints/bot-gameplay.json`.

The accepted bot implementation baseline remains in `docs/checkpoints/ai-completion.json`.
This investigation preserves that evidence and writes its new results under
`build/bot-gameplay/`.

## Baseline

The new instrumented run completed 216 matches with all 18 characters, six
difficulties and two starting orientations. Although the old script/error gate
passed every match, the gameplay observer found 13 prolonged frozen actors:

- Ten armored victims remained marked grabbed after release: seven Painwheel
  and three Big Band occurrences, including reserve slots.
- Two Umbrella recovery-to-Bite sequences overwrote their new capture with an
  older, already released throw controller. Robo-Fortune and Marie froze.
- Filia's released throw controller retained a one-shot opponent pause write.
  Valentine remained at four ticks of hitstop until timeout.

Evidence: `baseline-matches.log`, its manifest and shard logs, the 216 CSV input
and state tapes in `baseline/`, and `baseline-audit.json`. The observer retains
forced button presses separately from held buttons.

## Implementation accounting

New implementation: route Umbrella's existing Bite success records through the
shared authored capture controller. This implements a missing controller
handoff; it adds no move destination or engine API.

Repairs to existing code, grouped by shared cause:

1. Capture ownership and release: do not apply strike armor to an unlink;
   retire an old released controller when a new generic capture takes over;
   retire the victim's previous reaction when Throw_Stun replaces it.
2. Deferred script writes: consume Filia's published writes once; run released
   player-one throw recovery before player two so its opponent writes have
   their original ordering; preserve an already-paused release while allowing
   an unfrozen dispatcher to initialize before a new pause. Remove the old
   late-write timer compensation so the victim consumes each tick once.
3. Shared movement and reaction dispatch: let Robo-Fortune's Stand choose its
   authored turn and use the shared original reaction dispatch for the supported
   heavy responses instead of its older separate clock.

Test infrastructure, not gameplay credit: per-frame telemetry/case selection;
rollback-safe tag counters; capture velocity observation; freeze/resource audit;
24 armor-release controls and one reduced one-shot-pause regression.

Existing code verified: all 18 original bot decision modules, plus the reused
authored capture and reaction records exercised by the native comparisons.
These are not new implementations. This pass adds one controller handoff,
zero move destinations and zero engine APIs. The historical move inventory
and the prior AI acceptance remain separate.

## Original-function evidence

- `scripts/bot_capture_release_contract.py` executes unmodified `00497850`,
  `0049C7B0`, and `0049C840` for 16 armor/link/facing controls. Four more controls
  execute the hitstop countdown in `00499980` (`00499A61..00499AB2`). All 20
  passed; the report pins the original executable and proof script.
- `scripts/bot_capture_chain_contract.py` supplies a 360-tick input-only
  HK → landing → Bite sequence against Robo-Fortune, both absolute players and
  both facings. The original `004A0F82`, `004977B0`, `004985C0`, `00499980`,
  `004978C0`, and `00497850` own the contact, selection, attachment and release.
  The runner compares all published gameplay fields and restored host playback.
  `native-chain-verified/report.json` now matches all four sequences (1,440 ticks)
  and restored playback. Intermediate reports retain differences; they are not
  acceptance evidence. Capture entry preserves the outgoing velocity before
  publishing its new controller, and Throw_Stun clears it on the next scan.
- Eight existing Valentine air-throw controls match the original against both
  Valentine and Filia, both absolute players and both facings (1,416 ticks),
  with no restored-playback differences. Evidence:
  `air-release-verified/valentine/report.json`. These exposed a regression in an
  intermediate candidate: an already-paused release must retain its captured
  pose, and moving the owner earlier removes the need for the old one-tick
  compensation. Both errors are corrected; no new implementation credit.

## Accepted results

| Check | Corrected build result |
| --- | --- |
| Game and affected test binaries | Build succeeded |
| Bot matrix | 216/216 passed; 18 characters, six difficulties, both orientations |
| Match simulation | 1,620,269 ticks; 191 knockouts and 25 timeouts |
| Rollback replay | 19,440 ticks passed |
| Selected CTests | 60/60 passed in 169.82 seconds |
| Gameplay audit | 216 complete traces; zero freeze or resource-bound findings |
| Original Bite comparisons | 4/4 matched, 1,440 ticks |
| Original air-throw controls | 8/8 matched, 1,416 ticks |
| Original release/timer controls | 20/20 passed |

All 13 baseline freeze reproductions are clear in the corrected matrix. Eleven
now end in knockouts; the two remaining timeouts continue simulating normally.
The checkpoint records each baseline case beside its corrected outcome.

Accepted evidence under `build/bot-gameplay/`: `build-verified.log`,
`build-verified-result.json`, `verified-matches.log` and its manifest,
`verified-tests.log`, `regression-selection.json`, `verified-audit.json`, the
216 input/state tapes in `verified/`, and the original-function reports above.
`verified-build/` preserves the tested binaries and their manifest.
`scripts/bot_gameplay_report.py` checks the counts and hashes before writing the
separate acceptance checkpoint.

The `candidate-*` and `final-*` runs and `regression-tests.log` are superseded
investigation evidence, not the corrected gate. The previous full 164-test AI
acceptance is unchanged; this pass rebuilt and ran its own 60-test selection.
This finite matrix and the selected original sequences do not establish that
every possible gameplay interaction is bug-free. No failures remain in the
coverage recorded here.
