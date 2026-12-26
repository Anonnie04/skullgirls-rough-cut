# Beowulf takeoff and crouch timing

The separate W53 comparison contains 56 inputs and 6,080 original ticks against Beowulf and Filia, in both player slots and both facings. All 56 inputs differ on frozen host `ddd61772`; restored host playback agrees with forward playback. These controls are separate from the existing 1,040-case combat survey.

The input file is `build/roster-takeoff-w53/beowulf/inputs.jsonl`, SHA-256 `c6293019af54cf37ae3b2473ed6e59f29249115baf3135e5648f929171880bdf`. The original reference key is `4f9eedcf5c1fed5427713a9a77cb9d0ca50532dabb698e594223fc898c67daef` under `build/.roster-reference`. Every original reaches its final input.

In 48 cases the original accepts an aerial input on takeoff tick 8 while W53 remains in JumpRise_N 72. LP, LK, MP, MK and HK select moves 149, 150, 151, 152 and 162. Their first visible records are zero-based record 1, with poses 286, 292, 300, 308 and 325 and remaining durations 0, 1, 2, 4 and 1. Height is 33 and vertical speed is 31.33333396911621. The baseline's j.D+HK-labelled input also selects 162 and remains a separate recorded input; it does not cover a down-plus-HK command at takeoff.

The generic panel filters immediate dispatchers and therefore omits physical HP. The separate `build/roster-takeoff-dispatch-w53/beowulf` panel adds eight HP inputs over 872 ticks, all with a takeoff difference and no restored replay difference. Two overlapping original-only HP controls, one per facing, are saved in `build/beowulf-agent/hp-original.json` with executable, exporter and table hashes. Their 218 ticks select dispatcher 156, then chair-equipped j.HP 157. Tick 8 displays zero-based record 1, pose 311, five remaining ticks and the same height and velocity. The C++ cursor points to the next record, so native record 1 corresponds to cursor 2. Beowulf's attack evaluator decrements its clock before the next update; the raw C++ tick count is one above displayed `ticks_left`, as recorded by the existing trace observer.

Beowulf now reuses `finish_takeoff` after his existing animation call. The command and entry callbacks retain the authored ordered links, self-link selection flag, super prices and snap choice. Both animation calls keep the existing captured-damage settlement callback and trailing-threat pointer. World displacement and motion integration continue through the original driver path.

The eight walk-to-crouch inputs enter Crouching 23 on tick 51. The original retains local horizontal speed −1.5 for that update and reaches zero on tick 52. W53 cleared it before authored friction. The driver now lets Crouching consume the incoming impulse. These full original traces do not display the requested Crouch 22, so they retain their missed-action grade even when gameplay agrees.

The focused `--takeoff` mode adds 12 first-frame and restored-continuation checks for all six physical normals in both facings, plus two crouch/restoration checks. The source requires a rebuilt comparison before any corrected input receives passing credit:

```powershell
build/roster-current-release/beowulf-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-w53/beowulf/inputs.jsonl --out build/beowulf-agent/takeoff-final
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-dispatch-w53/beowulf/inputs.jsonl --out build/beowulf-agent/hp-final
```

W55 agrees throughout all 56 inputs: 40 confirmed takeoff actions, eight complete equal j.D+HK-labelled misses and eight complete equal crouch misses, with no restored replay difference. Its separate eight-input HP panel also matches throughout. The initial focused C++ test used displayed remaining ticks as a raw playback clock; its corrected assertion retains the exact native duration while accounting for the established clock phase. A private rebuild of the corrected focused test passed all 14 takeoff, crouch and restoration checks. The common CTest executable still requires rebuilding with that test correction. These controls do not establish all chair states, EX regrabs, native pin/referee callbacks, Hype presentation, live recovery opportunities, team interruptions or full-match equivalence.
