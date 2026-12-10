# Cerebella hitbox continuations

The 2026-12-05 audit found an active-descriptor reset in the shared fighter
adapter. `CerebellaPlayback::start` cleared the descriptor on every move change.
The original `FUN_0049cdf0` resets contact counters and retains the descriptor;
`FUN_0049a7f0` clears or replaces it when the authored record requests that.

Cerebella's Light/Medium/Heavy Rush Punch entries (187/189/191) install their
900/1150/1400-damage descriptors in the final immediate record. Their active
poses are in `RushPunch_Loop` (192). Clearing the descriptor at that boundary
left the original collision boxes unable to hit. The adapter now retains it,
and the original recovery record in move 193 clears it.

The base Cerebella timeline also omitted native per-tick overrides. The lunge's
contact alternative sets `a9`, which lets its recovery link end the attack.
Those independent alternatives now execute with their sounds, spawns, hit
changes and temporary expression modes. This keeps the restored hit from
repeating when the animation loops.

Grab Bag carries its capture descriptor from move 157 into the falling move
158. The host now recognizes 158's authored catch successor (162) and its
airborne-target requirement, allowing the falling collision boxes to catch.

The change uses the shipped descriptors and sprite collision boxes. Regression
coverage checks the descriptor handoffs, strength-specific damage and explicit
recovery clear, then exercises public lunge inputs and falling catches in both
facings in Training and Versus. The handoff regression failed on the old code
with `s.RushPunch_L must retain its descriptor into RushPunch_Loop`.

Validation: the x86 MSVC Release build succeeded and all 50 CTest checks passed
in 128.01 seconds, including the new Cerebella regressions and Fortune's bite.
The runtime preview matches the verified build with SHA-256
`28BF2D3BD67FEADC319E6804618116246AE8DA0325F6573045AAC1F8E6766C63`.
