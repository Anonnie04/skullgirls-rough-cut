# Persistent reserve resources and HUD

The continuing character pass is restoring resources that belong to an
individual team member when its active playback is replaced. The old host
keeps living-object owner state and a few command flags, but constructs a
fresh fighter for each incoming tag, assist or DHC. Resources without a living
child need independent storage and must be restored before authored entry
records consume them.

## Black Dahlia ammunition

The candidate stores ammunition per team member, independently of whether a
child exists. A living reload helper can still update its original owner;
its final value is retained when the helper is removed. New entries read the
saved ammunition before their first action scan. Incoming tag attacks can
spend another chamber, so a full tag round trip does not require an unchanged
queue. New matches clear the stored values. Combat snapshots copy them and
the shipping logical checksum includes them.

The reserve HUD uses the installed `P1+P2_Dahlia_Eye_Ammo_GRP` hierarchy.
Eye 02 accompanies the middle reserve life bar; Eye 01 accompanies the upper
bar. The original `FUN_0063d990` selects the small texture for a living
Dahlia's next round. A defeated or different fighter clears that overlay with
the big Empty texture. The point's six-chamber bar remains separately driven
by its live queue.

The native comparison executes unmodified instructions at
`0063dc6d..0063dd66`, intercepting only the renderer texture-binding callback.
All division, life/type branching, node selection and cache publication run
in the original. All 784 combinations agree with the C++ selector: both
teams, both reserve rows, living/defeated, Dahlia/other and the queue digit
matrix. This establishes the selection block; captured-match timing and
rendered-pixel parity remain separate requirements.

```powershell
build/roster-current-release/resource-hud-test.exe
python -B scripts/compare-dahlia-reserve-hud.py --runner build/roster-current-release/resource-hud-test.exe --report build/roster-resource58/dahlia-reserve-native.json
```

The native selection comparison passes. C60's integrated `resource-hud`,
`hud-moves` and `blackdahlia-ammunition` tests also pass. The ammunition test
covers 24 legal host tag-back, shot-assist-back and DHC paths, with restored
execution and bench-resource publication to the original AI frame. The
separate eight native controls measure owner ammunition at 16 stage
handoffs; they do not establish the full six-actor collision timeline.
Captured match pixels and timing remain open.

## Valentine vials

C60 retains each member's loaded vial strength alongside its saved type
flags, restores it before the incoming entry scan, and includes it in the
shipping checksum. Cleared types restore strength zero. The common getter
also supplies the original AI frame when Valentine is on the bench.

All 36 original owner-resource controls and integrated host round trips pass
on C60, including restored execution: three types, three levels, both slots
and both directions. The authored TagIn_Normal_Run to TagIn_Normal_Slash
link now reaches playable recovery. The native controls cover 32,904 owner
ticks and 72 handoffs; projectile contacts and the complete stage loop remain
outside that measurement. See [the vial evidence](valentine-team-vials.md)
and `build/agent-valentine/vials-c60/comparison.json`.
