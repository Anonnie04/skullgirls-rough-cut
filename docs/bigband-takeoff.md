# Big Band takeoff and crouch timing

The separate first-airborne-frame comparison contains 56 inputs and 6,080 original ticks, covering Big Band mirrors and Filia, both player slots and both facings. The frozen W53 host `ddd61772` differs in all 56 inputs and has no restored replay differences. The ordinary 1,072-case combat survey remains separate.

The inputs are `build/roster-takeoff-w53/bigband/inputs.jsonl`, SHA-256 `2e231b56b024f9fdb44f72d01e86274d44107921c8523e82836461d68e6423be`. The original bank is `5d38c9c1d951282c81c84d06f9d08640fa7909c054e4a5e9ba69c178f9c5c24f` under `build/.roster-reference`. Every original reaches its final input.

At tick 8, the original selects each fresh aerial normal during the jump-start handoff. W53 instead displays JumpRise_N 72 and loses the input. Across 48 cases the native moves are 129, 130, 131, 132, 133 and 135 for LP, MP, HP, LK, MK and HK. Their first visible records are zero-based record 1, with poses 256, 256, 256, 276, 283 and 299 and remaining durations 1, 2, 3, 1, 3 and 2. Height is 35 and vertical speed is 33.16666793823242. The C++ playback cursor points to the next record, so native record 1 corresponds to cursor 2.

Big Band now reuses `finish_takeoff` after his existing animation update. His original ordered command links and normal dispatcher select the attack before motion integration. The existing parry eligibility filter, five-bar costs, snap choice and animation method remain in the same path.

The other eight cases enter Crouching 23 after walking backwards. At tick 51 the original local horizontal speed is −2.5, followed by −1 on tick 52 and zero on tick 53. The reported world velocity mirrors with facing. W53 cleared this speed before the original drag update. The driver now lets Crouching retain it. These eight complete original traces still miss the requested displayed Crouch 22, so they receive no positive action credit even when playback agrees.

The focused `--takeoff` mode adds 12 first-frame and restored-continuation checks for the six normals in both facings, plus two crouch/restoration checks. Source changes require a rebuilt comparison before counting any corrected case as matching:

```powershell
build/roster-current-release/bigband-moves-test.exe runtime/data02 --takeoff
python -B scripts/roster_native.py --fast --jobs 1 --build <final-snapshot> --cases build/roster-takeoff-w53/bigband/inputs.jsonl --out build/bigband-agent/takeoff-final
```

Expected agreement is 48 confirmed takeoff inputs and eight full equal original crouch misses, with no rollback difference. These controls do not establish complete parry windows, every five-bar performance callback, team interruptions, presentation or full-match equivalence.
