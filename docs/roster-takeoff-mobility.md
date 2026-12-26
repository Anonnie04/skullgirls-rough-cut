# First-airborne double-jump inputs

The separate mobility supplement sends four idle inputs, three held Up inputs, one neutral input and a fresh Up input at tick 8, followed by 100 neutral inputs. All 17 scripted fighters cover their mirror and Filia, both player slots and both physical directions. The 136 streams contain 14,824 ticks. They do not replace the frozen combat survey or the earlier normal-attack takeoff inputs.

Ten fighters reuse the source, primary target and visible destination of their frozen `doublejump-neutral.movement` cases. The other seven use the frozen neutral-jump assignments and destinations read by name from the installed table. Parasoul, Painwheel, Eliza, Beowulf and Annie keep their original zero double-jump defaults. Umbrella and Black Dahlia have no ordinary `DoubleJump_Start` input link, so their inputs are explicit negative controls. No ability count, actor pose, bubble, resource or eligibility flag is assigned by this fixture.

The original selector observer records the actual move changes and live slot `7C` before and after each selector call on tick 8. In Peacock's P1 right-facing mirror it observes 60 → 64 → 70 → 67 → 68 on that tick; `7C` changes from one to zero through the authored updates. The ordinary paired original fixture supplies the full point observations. Host values never supply original state.

## Measured result

The final W57 trace is `887b0298d5c28988de41a002efd70716d6e7bb0be0a84621b172702aba0bf391`. The frozen W56 trace is `88fe3737ae7a586d3eedec7531d42672ddfd2a6aeee5b4a9bf8386a8668348c9`. The timer-corrected private candidate `d4b3f10a` has its own retained comparison under `build/roster-mobility-clock57a`.

| Original result | Fighters | W56 | W57 |
| --- | --- | ---: | ---: |
| Double jump accepted | Peacock, Cerebella, Squigly, Big Band | 32 matches | 32 matches |
| Double jump accepted on the takeoff update | Ms. Fortune, Double, Fukua, Robo-Fortune, Marie | 40 differences | 40 matches |
| Request missed by the original | Parasoul, Umbrella, Painwheel, Valentine, Eliza, Beowulf, Annie, Black Dahlia | 64 equal misses | 64 equal misses |

All first differences occur at tick 8. For Ms. Fortune the original has entered `DoubleJump_ForReal` 71, record 2, with Y = 0 and vertical speed 1; W56 instead displays `JumpRise_N` 73 at Y = 32 and vertical speed 30.5. Double, Fukua and Marie have the same lost command with their own indices and jump physics. Robo-Fortune's accepted second jump starts with vertical speed 10. Their corrected full timelines agree through the final input.

The final W57 trace has 72 confirmed actions, 64 unchanged original misses, no differences and no ordinary/restored execution discrepancies across all 14,824 ticks. The original misses retain `unreached` and their original outcome reasons. They supply behavioral agreement without intended-action credit. The saved playback verifier and paired W56 audit both pass on this same binary and original bank.

## Reproduction and identities

`scripts/roster_takeoff_mobility.py` owns the isolated input and reference format. Original banks are under `build/roster-mobility-original`. The failing baseline reports are under `build/roster-mobility-w56`, and the final replay reports are under `build/roster-mobility-w57`.

The complete generated input digest is `41212fb690742cc4db5163b4a78ff56128f6b947e6604f581d3d48449dd56deb`. Its frozen source input digest is `f707a68aeac57a0778ccdfd7524d4918894e623dcaf7e244da8eeca7b513e6dd`. Each character report pins its input digest, executable and fixture dependencies, compressed original files, complete normal/restored playback and simulator. The original banks and earlier source datasets remain separate and unchanged.

```powershell
python -B scripts/roster_takeoff_mobility.py --build build/roster-w56 --out build/roster-mobility-w56-replay --cache build/roster-mobility-original --cached

python -B scripts/roster_takeoff_mobility.py --build build/roster-w57 --out build/roster-mobility-w57-replay --cache build/roster-mobility-original --cached
python -B scripts/roster_takeoff_mobility.py --build build/roster-w57 --out build/roster-mobility-w57-replay --cache build/roster-mobility-original --verify-only
python -B tests/roster_takeoff_mobility_test.py --before build/roster-mobility-w56 --after build/roster-mobility-w57-replay
python -B tests/roster_takeoff_mobility_test.py
```

The W56 comparison and its saved verifier return 1 because the 40 measured differences remain visible. A corrected comparison returns zero while preserving the 64 equal misses. The paired evidence test checks the exact inventory, all native identities, the five affected fighters, the first differing tick and every retained original grade. The five offline tests cover the complete assignment matrix, unchanged frozen expectations, negative ability controls, malformed assignments and missed-action grading.

## Existing timing controls on W57

The same W57 trace also retains all 1,000 earlier timing inputs over 108,592 ticks. The 968 normal/drag inputs have 808 confirmed actions and 160 equal original misses across 105,104 ticks; the separate 32 immediate-dispatch inputs all pass across 3,488 ticks. Both cohorts preserve the exact W55 and timer-corrected prototype inputs, reference dependencies, native banks, original outcome grades and complete per-input results, with zero rollback differences.

Reports are under `build/roster-takeoff-w57` and `build/roster-takeoff-dispatch-w57`. `build/roster-timing-w57-audit.json` records the paired identities and SHA-256 of every linked compressed original. Its digest is `cccadd550bfafddd7a77b1fb165281ba2fc631f055fc66a6d88291daa83e55f0`. All 1,000 originals were cached; none was remeasured or changed. The normal/drag runner returns 2 because its 160 original action misses remain annotated. The dispatcher runner and strict paired audit return zero.

```powershell
python -B scripts/roster_native.py --fast --jobs 2 --batch 128 --build build/roster-w57 --cases build/roster-takeoff-original/inputs.jsonl --out build/roster-takeoff-w57-replay
python -B scripts/roster_native.py --fast --jobs 2 --batch 128 --build build/roster-w57 --cases build/roster-takeoff-dispatch-w57-inputs.jsonl --out build/roster-takeoff-dispatch-w57-replay
```

The 136 mobility inputs measure one neutral second-jump edge at a particular early timing. They do not establish the whole second-jump input window, every direction, ability modifiers, aerial cancels, partner interactions or full-match parity.
