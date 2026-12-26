# Parasoul guard switch from a real jab

The [live comparison](../scripts/parasoul_live_stunts.py) starts both points at neutral and gap 95. The enemy presses jab on tick 4. Parasoul holds back and requests Stunt Double with forward plus the matching punch and kick. The original earns the block, hitstop, meter and reaction through paired contact; neither implementation receives a seeded reaction or a successful command.

## Verified common W57 results

The final common W57 trace `887b0298d5c28988de41a002efd70716d6e7bb0be0a84621b172702aba0bf391` passes all three panels below. The exporter is `f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d`. The frozen source manifest is `build/roster-source57.json`, aggregate `45b3df9e9c538cc12070a960c19368b4121b1d290637d808ba1d487f5fc1ac42`; every listed source still agreed during validation.

| Panel | Result | Evidence |
| --- | --- | --- |
| Live command on tick 20 | 48/48, 3,360 full ticks | `build/agent-parasoul/common57/live` |
| Late funded commands on ticks 31 and 32 | 32/32, 2,448 full ticks | `build/agent-parasoul/common57/late` |
| Counter deadline decisions | 128/128, following 3,808 original prefix ticks | `build/agent-parasoul/common57/deadline` |

All three offline validators passed on this common binary. All 208 original files remain byte-for-byte identical to the private candidate banks; their dependency and input identities also agree. The audit is `build/agent-parasoul/common57/validation.json`. Ordinary host execution agrees with reversed execution after snapshot restoration. The first two panels compare the actual displayed point move and pose, guard state, hitstop, health, block count, meter, pending and active slots, and the incoming move, pose, position, velocity and facing through the assist's first record. Their viewport observations also agree independently.

The earlier optimized private observer `fbce96d4` and its `live-visible57`, `late-visible57` and `deadline-fixed57` reports are preserved separately under `build/agent-parasoul`. Its immutable candidate source manifest remains in `live-observer57/source-manifest.json` with gameplay source identifier `458724d37ba954bd68161610cf4851af2de278c7e11288caac3fa25a491dfbb3`.

Every panel covers mirrors and Filia, both player assignments, both physical directions and both reserve slots. The 48-case panel starts at 99, 100 and 500 meter. Its 16 below-meter controls earn the block and reject the counter throughout 80 ticks. The 32 funded controls enter AlphaCounter 523 on tick 20, hand off on 35 through `523 → 532 → 532 → 532 → 533`, and reach light or medium Napalm Shot through `531 → 524 → 504 → 504`. The late panel repeats the funded path at ticks 31 and 32 through their respective handoffs and assist starts.

Do not add the prefix observations in the selector panel to a full-playback combat total. Those measurements stop after the original reserve decision and before the outgoing point's next scan.

## Original execution and observation phases

The reference uses these original operations:

- `0058A190` orders the two offscreen actors before the point when actor byte `+366` bit 2 is clear. The fixture follows that order and shares one team input history. It also propagates the original slot-95 team latch between members.
- `00589975..005899A6` supplies the stage's actual meter cap. The live actor receives this operation before contacts. A private copy supplies the capped balance corresponding to the host's `exact_meter()` observation. An uncapped contact balance is retained separately as `raw_meter`; no numerical cap is substituted in Python.
- `0058CF20..0058CF65` publishes the current point's integer origin and facing to the reserve's `1F`, `20` and `21` fields before handoff. This removes the earlier fixture's stale entrance position.
- `0058D4FB` through `005A6C9D` performs the active slot, opponent pointer and meter transfer. The existing original team latch and immediate rescan then select the entrance record.
- `0057F150` computes the camera using the actual incoming move's category vector, including CameraIgnore on hidden DHC records. The native camera supplies launch fields `0F` and `10`. Host viewport values are compared only after native measurement and never enter the original replay or its cache key.

The raw original slot `35` and the host's `blockstun` member have different phases. Original `00498EFF` decrements `35` when the last frozen update reaches zero stop. The host retains the final displayed guard tick in `blockstun` and explicitly dispatches recovery afterward. Both raw counters are retained as diagnostics. The comparable guard state comes from the original BlockStun move and the host's displayed guard span; the separate visible protocol additionally compares the actual move and pose throughout recovery. There is no numerical counter offset in the comparison.

Original-only cache identities contain the inputs and reference dependency hashes. Host observations and host executable hashes do not determine native results. The cache and validators retain original file digests, full measured prefixes, normal/restored output and host identities. Earlier failed banks remain unchanged.

## Guard-counter deadline correction

The [deadline panel](../scripts/parasoul_counter_deadline.py) measures the actual offscreen selector at the last hitstop tick and on ticks 33, 34 and 35. It tests standing and crouching guards in every assignment and facing. On the old W56 host, 96 decisions matched and 32 differed. Every difference was a funded request on tick 35: the original saw zero remaining stun and rejected AlphaCounter; the host accepted it and charged 100 meter.

The runtime correction is confined to `sample_practice_team_actions`. The final unfrozen display of a scripted ordinary guard is no longer a Stunt Double opportunity. It does not decrement or retime the displayed reaction. Positive requests during hitstop 1 and on ticks 33 and 34 retain their original selection. Filia's separate legacy clock keeps its existing gate.

Both the corrected private candidate and common W57 match all 128 decisions against byte-for-byte identical original files from `build/agent-parasoul/deadline-original56`. The [deadline validator](../tests/parasoul_counter_deadline_test.py) independently verifies the unchanged inputs and original bank, exact meter debit or rejection, hitstop boundary, both guard types, all assignments and restored execution.

The dedicated C++ regression is `parasoul-moves-test runtime/data02 --counter-deadline`. It earns an actual jab block in 16 representative contexts and checks three request times in each: hitstop 1, the last valid counter tick and the first invalid tick. The 48 controls verify the exact debit or rejection, pending reserve, delayed handoff, configured Shot and first-record meter. A separate uninterrupted run is compared with the complete state-checksum timeline after divergent predictions are restored before the request, during the pending counter and during the incoming entrance. The optional mode uses combat metadata directly and does not run the older full mixed-character suite.

The optimized private executable in `build/agent-parasoul/counter-test57` passed all 48 controls in approximately one second. Its source and binary fingerprints are recorded in that directory's `source-manifest.json`. The common W57 `parasoul-counter-deadline` CTest also passed in 1.82 seconds; all 18 focused CTests passed in `build/roster-focused57.log`.

## Reproduction

Use fresh output directories. `--visible` selects the new `--roster-live-stunts-visible[-restore]` observer protocol. The older four-field `--roster-live-stunts[-restore]` protocol remains available unchanged; its saved reports are separate evidence.

```powershell
$b = 'build/roster-w57'
python -B scripts/parasoul_live_stunts.py --build $b --visible --out build/agent-parasoul/replay-live57
python -B tests/parasoul_live_stunts_test.py --build $b --reports build/agent-parasoul/replay-live57
python -B scripts/parasoul_live_boundaries.py --build $b --visible --out build/agent-parasoul/replay-late57
python -B tests/parasoul_live_boundaries_test.py --build $b --reports build/agent-parasoul/replay-late57
python -B scripts/parasoul_counter_deadline.py --build $b --visible --out build/agent-parasoul/replay-deadline57
python -B tests/parasoul_counter_deadline_test.py --build $b --reports build/agent-parasoul/replay-deadline57 --before build/agent-parasoul/deadline-original56
```

The independent six-case native control also passed after the reference corrections. It measures 420 original ticks with separately declared, fixed viewport controls and supplies no host comparison credit.

The existing W53 Parasoul transition audit was rechecked independently: 2,440 point inputs and 390,913 ticks, with 2,294 confirmed actions and 146 equal original misses. Its 256 guard scans, 48 priority ties and 16 double-jump checks also passed. These overlapping or supplemental panels retain their own totals.

## Remaining scope

The historical W57 panels left full continuations on ticks 33–35 open. The
later [full continuation work](parasoul-full-acceptance.md) supplies the
missing original stage availability publication and resolves ticks 33 and
34. Common candidate c58 `7310c5c0` matches all 64 standing/crouching controls
over 5,024 ticks through guard recovery, handoff and the first configured
Shot record. Its separate original banks and restored-playback validator are
in `build/agent-parasoul/full64-c58`. This is additional c58 evidence, not a
change to W57's recorded results.

Tick 35 rejects the counter and can select an ordinary TagOut in the
following point scan. Its full two-actor regular-tag continuation remains
open. A separate prefix panel measures that selection before the original
stage dispatch; the new live-team-visible observer reports pending action
kind so an ordinary tag cannot be counted as a guard counter.

These panels also leave later assist contacts, interruption by an active opponent, the outgoing actor's complete offscreen retreat, arbitrary block strings and additional opponents to separate checks. They complement the common build's separately reported Windows, Filia and full combat regressions.
