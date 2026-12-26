# Cerebella default fixture correction on C61

The complete default Cerebella C++ suite passes privately against the pinned
C61 runtime sources and link inputs. This milestone changes only
`tests/cerebella_moves_test.cpp`. The common C62 build is still pending;
its result must be recorded separately. Wider character acceptance remains
open.

## What failed and what changed

The first mirrored public lunge fixture called `reset_practice()` using the
old starting positions, then teleported both fighters across one another.
Reset had already initialized their facing and camera bodies. Its first
three motion samples therefore entered LP 98 instead of lunge 187; camera
clamping moved the original test positions from 1200/800 to 935/1062.
The corrected fixture supplies `practice_starts` before reset, then restores
the setting for subsequent tests. It keeps the exact quarter-circle input,
strength assertion, damage, one-hit, whiff and recovery requirements.

After this correction, the default suite passed defense, throw tech and
visual effects, then reached obsolete mixed-projectile assumptions:

- Parasoul light shot 210 really reflects at delay 9: Deflector enters at 9,
  Reflect_Success at 25, and the diamond hits the shooter at 32. The old test
  classified this as an incoming counter-hit and began its success window at
  10. The corrected light window starts at 9.
- The seven small Peacock items use the shared original RNG stream.
  Varying `practice_stage_tick` does not select those items. The fixture now
  supplies an explicit match RNG seed immediately before the prepared
  shooter starts. Every exact item assertion remains.
- Teacup 8 and flowerpot 12 at delay 38 can select 182 and 183 in the same
  simulation tick. An observer looking only for visible move 182 lost the
  input entry. It now recognizes either the live Deflector or its immediate
  success. The original table reaches 183 only through 182's response links.

The maintained 416-trial fixture now contains 146 successful reflections,
52 counter-hits by returning diamonds and 86 incoming counter-hits. The
old input streams, reference files, Gorilla range misses and startup branch
misses are unchanged.

## Original controls

`scripts/cerebella_lunge_controls.py` compares immediate public QCF motions
on both player slots and physical directions at gaps 400 and 1300 versus
Filia. All 24 original and restored timelines agree across 4,392 frames.
The twelve hit controls retain damage 900/1150/1400, twelve controls miss,
and both actors finish at Stand. The native flat-stage controls and the
C++ suite's custom Training stage are separate fixtures.

`scripts/cerebella_deflector_controls.py` uses legal charged Parasoul shots
and public Cerebella DP inputs in 144 streams covering both players and
physical directions. All 17,248 observable native prefix frames and every
native success time agree with C61 and restored execution. The report
preserves its actual grades: 20 complete matched controls, 28 complete
unreached controls, and 96 positive prefixes with the existing unsupported
diamond child-2 request. The original selects Reflect_Success before this
observer limit. No later native diamond trajectory, damage or recovery is
claimed for those positive prefixes.

The same script separately dispatches the installed small-item random
assignment through original `004918C0`, then tests its ordered predicates
with the original evaluator. A real post-Stand Peacock supplies the parent
state. No item index is assigned:

| Match seed | Native draw | Selected small item |
| --- | --- | --- |
| 0 | 0 | Fish 4 |
| 12 | 16 | Jippo 6 |
| 22 | 30 | Teacup 8 |
| 21 | 79 | Sandbag 10 |
| 27 | 87 | Flowerpot 12 |
| 1 | 51 | Boot 14 |
| 9 | 62 | Bowling ball 16 |

`scripts/cerebella_deflector_items.py` independently runs legal Peacock
QCB+MP and Cerebella DP inputs with these seeds, both player assignments
and physical directions. It records 252 original controls, 26,688 native
frames, 156 success prefixes and 96 complete negative controls. These are
original observations, not complete host/native diamond comparisons.
Eight actual selector sequences prove same-tick 182 → 183 at tick 44:
teacup and flowerpot at relative delay 38 in all four assignments. The
success prefixes retain the child-2 limit. Initial diagnostics remain in
`items-c61`; corrected observation of the item's earlier live choice is in
`items-c61-r2`. The earlier bank was not rewritten.

Finally, `compare-projectile-reactions.py` checks all 416 emitted fixture
outcomes against the original predicates and reaction/life evaluator. It
reports 192 response-link cases, 32 repeat conditions, 416 reflection
trials, incoming/returned counter counts 86/52 and zero mismatches.
This check receives contact timing and vulnerability from the C++ fixture;
it is not an independent full mixed-scene collision replay.

All three scoped scripts bind their own source and explicit native helper
dependencies. Their `--verify-only` modes repeat the saved evidence checks.
They do not change the global roster's accepted opponent list or its caches.

## Pins and commands

Private evidence lives in `build/agent-cerebella/default61`. Its runtime
copy was verified against every normalized source hash in
`build/roster-source61.json`, aggregate
`4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`.
Annie's immutable C61 objects and libraries supplied the link inputs.
`pins-final.json` records all copied raw source/link hashes, test/fixture
hashes, response file, object and private binary. `handoff.json` records
the actual exits and hashes for eleven checks.

The final owned test SHA-256 is
`901ee421a836018ffb020ae7dc60f32600262afcfc344543fba840a55a9bb893`.
The private executable is
`e14143819cb9921958ada85117b41ce7ca80c89be882f413bd4a2c38df09a2b6`.
`default-fixture.patch` contains only this task's changes relative to the
preserved C61 test. Its SHA-256 is
`51f885f9a7fb78f67fb8c50cf5885d809051def6fb0740a3ae0b9b07cb471783`.
Default, `--takeoff` and `--gorilla` all return zero on this private build.

```powershell
build/agent-cerebella/default61/cerebella-final.exe runtime/data02
build/agent-cerebella/default61/cerebella-final.exe runtime/data02 --takeoff
build/agent-cerebella/default61/cerebella-final.exe runtime/data02 --gorilla

python -B scripts/cerebella_lunge_controls.py --build build/roster-c61 --out build/agent-cerebella/default61/lunge-c61 --cache build/agent-cerebella/default61/lunge-reference --verify-only
python -B scripts/cerebella_deflector_controls.py --build build/roster-c61 --out build/agent-cerebella/default61/deflector-c61 --verify-only
python -B scripts/cerebella_deflector_items.py --build build/roster-c61 --out build/agent-cerebella/default61/items-c61-r2 --verify-only

python -B scripts/compare-projectile-reactions.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/roster-c61/peacock-moves-test.exe --data runtime/data02 --dump build/roster-c61/skullgirls-foit-dump.exe --module-dir output/native-compare-deps --deflector-runner build/agent-cerebella/default61/cerebella-final.exe --report build/agent-cerebella/default61/projectile-reactions.json
```

For a new common candidate, use its immutable executable and fresh output
directories. Keep the C61 source copy, successful evidence and diagnostic
banks unchanged. Common C62 validation remains the coordinator's task.

## Finite remaining acceptance queue

1. Reconcile the remaining ordered-link inventory with legal positive
   controls. In particular, the 24 identical run-startup Stop, punch
   Kanchou and Showtime misses do not establish those startup branches.
   Successful loop controls stay separate.
2. Extend the native mixed-projectile adapter past the actual diamond
   child-2 request. Compare reflection, returned contact, hitstop, meter,
   object disposal, full recovery and restoration. Include simultaneous
   objects and relevant armor/deflection exclusions.
3. Earn Cerebella knockdown/OTG, IPS and burst opportunities through live
   inputs, including recovery and fresh post-recovery controls. Prepared
   defense and fall/catch tests are separate evidence.
4. Follow live assist calls, tags, guard switches and DHCs through contact,
   whiff, interruption, departure and playable incoming recovery. Check
   health, shared meter and living objects over repeated handoffs.
5. Compare original automatic/held entrances and match presentation:
   body/attachments, HUD, effects, camera, hitstop and audio timing. Current
   sprite visibility and synthetic effect rendering do not close this item.

The existing complete Gorilla Throw and transition banks remain required
regressions. Full acceptance is not granted by the corrected default suite.
