# Original damage scaling

This pass reconstructs the arithmetic in `FUN_0049dd80` from the local Windows
executable, SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
`src/foit_damage.cpp` returns both the signed damage result and its applied
scaling factor. The original's signed overflow and SSE integer-conversion
behavior are explicit, including INT_MIN and out-of-range conversion cases.

The base minimum is 20% below 1000 absolute damage, and 27.5% from 1000.
A valid hit-descriptor minimum raises that floor. Native move categories can
raise it further:

| Original category | Minimum |
|---|---:|
| Lv3 | 45% |
| Lv3IfFlag25, with bit 25 set | 37.5% |
| Lv5 | 55% |
| Lv5IfFlag25, with bit 25 set | 55% |
| RespectMinScalingAtMaxUndizzy, reciprocal capture | Magnitude of controller's negative slot 78, in [-1, 0) |

The native linked-attacker category fallback is included in the pure
calculation. The host does not yet model its original +3e8 entity relation.
The category names were recovered from the executable's static hash
initializers, rather than inferred from move names.

The larger of the minimum and victim slot 53 is used. An owner's active point
body at its default undizzy limit uses the original 55%/45% branch selected by
slot 83, followed by the minimum clamp. Slot 16 greater than one halves the
resulting factor afterward. The calculation then multiplies and truncates
damage, preserving its sign. These rules operate on live native inputs;
this pass does not reconstruct the complete combo clock that produces them.

`FUN_00484500` reads a four-byte float into hit descriptor +04 immediately
after stun. The decoder previously skipped it; it now retains
`FoitHit.minimum_scaling`. The FOIT dump includes it. The asset-backed test
reads 1,057 root hit descriptors across all 18 playable definitions.

The gameplay damage entry point now calls the shared calculation before
updating life, hit meter and combo statistics. Body attacks read their actual
move categories, helpers supply their own context, and captured-damage paths
provide the held victim's live variables. Fortune's head scales the incoming
strike before its existing 55% transfer, then commits that result without
applying owner scaling again.

Root and child capture requests retain their record-time source and victim
inputs. Later immediate records can change proration or release the victim
without retroactively changing an earlier impact. Daisy Pusher's 500 and
2000 damage records therefore total 2500 before its subsequent 55% scaling
cap. Queued inputs survive snapshots, and produced requests settle even if
the capture relation has since ended. Focused tests cover this alongside the
existing hit/whiff, interruption, meter and release behavior.

Root and child capture damage requests retain their record-time source and
victim inputs. A later immediate record can change proration or release the
victim without retroactively changing an earlier impact. Daisy Pusher's 500
and 2000 damage records therefore total 2500 before its subsequent 55% scaling
cap. Queued inputs are copied by snapshots, and produced requests settle even
when the capture relation has since ended. These checks complement the
existing hit/whiff, interruption, meter and release tests.

`FUN_00496c30` copies the definition then explicitly clears live slot 26.
Binding a fresh actor now mirrors that clear while preserving the definition's
240 limit. Rebinding and saved states retain live values. Legacy Filia starts
with zero live undizzy and factor one as well.

`scripts/compare-foit-damage.py` compares 10,824 cases against the original x86
instructions: signed amounts and edge integers, custom minima, all category
mask branches, capture relations, flag 25, undizzy thresholds and both
integer damage and factor bits. Zero mismatches. Category predicates are
supplied by the harness; the dynamic category registry, later team/difficulty
multipliers, the complete combo clock and whole-match parity are outside that
comparison. The core unit test also checks the important floor boundaries.

`damage-moves-test` checks scaled life and combo totals in Training and Versus,
body versus helper categories, capture-specific inputs, native spawn reset and
deterministic saved-state replay.

Reproduce with the locally supplied original executable:

```powershell
build/Release/foit-damage-test.exe
python scripts/compare-foit-damage.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/Release/foit-damage-test.exe --module-dir output/native-compare-deps --report output/damage-audit/native-scaling.json
build/Release/damage-moves-test.exe runtime/data02
```

Remaining damage work includes the native per-record combo/proration clock,
full capture request ordering and counters (73/74/78), deferred lethal-damage
settlement through victim 77, later team/difficulty multipliers, and exact
fractional life transfers. Existing blocked secondary capture/revival commands
remain blocked. Recovering the shared calculation does not establish parity
for those callbacks.

Final validation (2026-12-05): the x86 MSVC 19.40 Release/Ninja build and all
50 CTest checks pass (182.11 seconds with four parallel tests). The rebuilt
damage runner again matches all 10,824 native arithmetic/factor cases. The
verified build is in `output/damage-audit/verify-build`; its main executable
and `runtime/skullgirls-main-menu.exe` have matching SHA-256
`BF63F40C176BFD63EA5F3B1424367AA00ECDE0755B366E5A7D2307FDE3FED6C1`.
Installer/release packaging remains deferred.
