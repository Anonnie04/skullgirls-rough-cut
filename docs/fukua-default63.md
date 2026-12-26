# Fukua default suite on C63

The complete Fukua default suite passes on the sealed C63 runtime after correcting its initial-position fixtures. The runtime, all 38 existing `check(...)` expressions, input masks, observation durations, meter expectations and recovery requirements are unchanged.

The old fixture reset at the previous `practice_starts`, then teleported both fighters. This retained reset-time body and movement history for different coordinates. The fixture now declares its existing coordinates before reset for commands, held shadows, direct combat, grabs, the five-bar throw replay and chain spacings.

The original x86 command and actor functions confirm the first blocker in both physical directions against Parasoul: with the declared 600-unit gap and the same six neutral ticks followed by down, down-forward and forward+LP, tick 8 selects `24 → 158 → 161`. Move 158 is the direct Love Dart command and 161 is its visible successor. These two nine-tick controls use the actual Fukua and Parasoul tables. The character-scoped observer calls the existing original paired engine directly with those tables; it does not change the shared roster opponent guard or inject a selected move.

The private test preserves shadow holding and release, all capture/damage/recovery checks, five-bar throw interruption and rollback, team entry and assist exit, meter/freezing checks, and all eight chain edge/miss cases. Its full run exits zero with the existing success banner. In particular, each grab captures and releases, and each facing retains the one-unit launcher miss at distance 202 and the ten-hit continuation at distances 201, 180 and 120.

The reviewable patch, source/link pins, native observations and complete logs are under `build/agent-fukua/default63`:

| Artifact | SHA-256 |
| --- | --- |
| Fixture-only patch | `c0bda2db7d35402bef2a6b8b6b4ef9f04b36660a4008c0b5d4b6beef4918a5c6` |
| Private test source | `7f4fe6ac8ce438b0d2cd42d3d520a6766beab444b9edea78a784b94d9c9a13d6` |
| Private executable | `bd9f6eb2f02c395549cc60680ade627985e6b609159ea3c02023f970c1ba0644` |
| Full default log | `503f2bdee41114b058e340f577381ac3cc3aa10211f6f4ea3a7e69bde6438d9a` |
| Original command-context observations | `62a752989143d63990aaebb8fbb425df5b0297566950231f8a621291ab50cfd1` |

All 226 unchanged raw source, support-object and library inputs were checked against the sealed C63 manifests. The source aggregate is `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`. `result.json` records the exact build arguments, inputs, log and binary identities.

```powershell
build/agent-fukua/default63/bin/fukua-moves-test.exe runtime/data02
python -B build/agent-fukua/default63/native_context.py
```

This closes the existing default-suite fixture blocker on the measured C63 runtime. Broader shadow/tag acceptance and presentation beyond these existing assertions remain separate from this narrowed first pass.
