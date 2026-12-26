# Beowulf earned Hype and tag continuity

The held-LP Hype panel agrees with the original in all 64 cases and 9,568 ticks. A separate regular-tag panel confirms that the original retains earned Hype while Beowulf is benched and after he returns. The frozen host lost it when the incoming fighter was reconstructed. A private persistence prototype passes all 24 tag cases.

These are bounded resource and recovery milestones. Beowulf's full acceptance remains open.

## Earned Hype

`scripts/beowulf_hype.py` drives four neutral frames, LP held for 15, 16, 17, 18, 35, 121, 122 or 180 frames, then 80 neutral frames. Every hold is tested in both player slots and facings, against Beowulf and Filia, at a gap of 1,300. No character resource or move is injected.

The 15/16-frame controls reject Hype, giving 16 explicit negative controls. The remaining 48 cases reach the original held move 113 and earn Hype. The first gain occurs at tick 20 (zero based), with binary32 `1/35`. The gauge reaches 3 at tick 125. Releasing the 180-frame hold enters move 114 at tick 184 and Stand at tick 190. Release preserves the earned resource.

The standalone observer `tests/beowulf_hype_trace.cpp` reuses `filia_trace.cpp` and the actual `practice_tick`. It compares both fighters' move, record, remaining ticks, pose, position, velocity, facing, stop, life, meter, hits, blocked hits, Hype (slot `0x64`) and chair flag (slot `0x8b`). Float comparison uses exact binary32 values. Restored execution also compares the complete observed rows and the shipping state checksum, with divergent predictions around startup, first gain, cap and release. Equal original action misses receive no positive credit.

Evidence is in `build/beowulf-agent/hype-c61`: `report.json`, `inputs.json`, `host.json`, `restored.json` and hash-pinned `.reference` banks. The observer is a pinned private C61 working candidate, not the final shared C61 executable:

- Binary: `build/beowulf-agent/hype-source/beowulf-hype-trace.exe`
- SHA-256: `46f088285a2c511554833de3cd868e5cbb41b42f15adb16cd459077ac09f79e0`
- Source/library manifest: `build/beowulf-agent/hype-source/observer-pins.json`
- Compile command: `build/beowulf-agent/compile-hype.cmd`

Recheck the frozen evidence without running the original:

```powershell
python -B scripts/beowulf_hype.py --host build/beowulf-agent/hype-source/beowulf-hype-trace.exe --host-pins build/beowulf-agent/hype-source/observer-pins.json --out build/beowulf-agent/hype-c61 --verify-only
python -B tests/beowulf_hype_test.py
```

Remove `--verify-only` to replay the host using the pinned cached originals. Use a fresh `--out` directory to collect a new original reference. The default exporter is the frozen `build/roster-w57/skullgirls-foit-dump.exe` (SHA-256 `f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d`). The original executable is read only.

## Regular tag persistence

`scripts/beowulf_team_hype.py` measures 24 cases: both player slots and facings, Beowulf/Filia opponents, and LP holds of 0, 35 or 180 frames. The original earns 0, `0.5428571701049805` or 3 Hype through legal inputs. It then receives MP+MK, recovers with Filia active, receives MP+MK again and recovers with Beowulf active. Original handoffs reuse `team_native_handoff.regular_tag`, including its original stage-prefix execution and role/order/pointer checks. The capped controls execute Hype coordinator child 9 and its nested child 8; they are not discarded as visual effects.

All 24 original controls confirm the resource remains exact through both handoffs and every subsequent owner tick (19,360 owner-phase ticks total). A second complete original collection produced identical result rows. These are far, non-contact controls. They measure no Hype spending during these tag sequences; contact-driven tag attacks and Hype spending are still unmeasured.

The independent host fixture `tests/beowulf_hype_team_test.cpp` waits for the outgoing tag, departing body, cooldown and entry ticks to finish, remains benched for another 180 ticks, tags back and reaches Beowulf Stand plus 60 neutral ticks. It compares complete return traces and checksums after a saved benched state is restored. The fixed fixture also checks the reserve CPU query and that changing the independent benched resource changes the shipping checksum. No contact is permitted.

The preserved baseline binary (`e260d2894a8bf2289e13b7a387b62fd149916ae10728cc422f17ca62452c60f1`) returns zero instead of the earned partial Hype. Its failure is recorded in `build/beowulf-agent/hype-team-host-baseline-pilot.log`.

The private prototype adds a per-member optional Hype store to `PracticeTeam`, retains it when a body leaves, restores it to reconstructed Beowulf actors, updates it when effect owners retire, exposes it to original CPU reserve queries and hashes it for netplay. It follows the existing independent-resource lifecycle for other characters. The authored move/Hype functions are unchanged.

Validated prototype artifacts:

- Patch: `build/beowulf-agent/beowulf-hype-persistence.patch` (unapplied to shared source at collection time).
- Binary: `build/beowulf-agent/hype-team-fixed-source/beowulf-hype-team-test.exe`
- SHA-256: `d4aa199c776d2ef2e8bd36d8db31781ff808be309634ba28d30c11ca8fd5813b`
- Source/library manifest: `build/beowulf-agent/hype-team-fixed-source/team-observer-pins.json`
- Compile command: `build/beowulf-agent/compile-hype-team-fixed.cmd`
- Evidence: `build/beowulf-agent/hype-team-fixed/original.json`, `comparison.json`, `host.log`.

The private prototype matches all 24 resource/recovery milestones and restored return timelines. Replay it against the pinned original bank:

```powershell
python -B scripts/beowulf_team_hype.py --out build/beowulf-agent/hype-team-fixed --host build/beowulf-agent/hype-team-fixed-source/beowulf-hype-team-test.exe --host-pins build/beowulf-agent/hype-team-fixed-source/team-observer-pins.json
```

Integration requires applying the persistence patch, building the standalone fixture against that integrated source and rerunning these checks. This evidence does not assert six-actor per-frame collision or presentation equivalence. Chair states, EX/regrab paths, pin/referee behavior, contact tag attacks, assists, Hype HUD/rendering and the remaining team/presentation requirements still need original-backed acceptance.
