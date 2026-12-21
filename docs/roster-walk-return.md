# Holding a direction through attack recovery

[The input generator](../scripts/roster_walk_return.py) starts each fighter in an eligible mirror or Filia matchup at a gap of 1,300. The actor presses LP from standing or crouching on tick 4, then holds forward or back for 91 ticks. Each of the four paths runs with both physical facings and in either slot. The intended jab must be visible, miss the opponent and give way to the requested walking action in the original. The full trace and rollback checks include the first step, facing, velocity and position.

The plan has 32 streams per fighter, or 544 streams across the 17 fighters. It reuses the action IDs from the installed jab and walk controls. Keep its results separate from the frozen combat survey.

## Parasoul

On W52 the standing jab gave 16 differences at tick 35. The original took its walking link on the first Stand marker while the host displayed an extra Stand tick. All 16 crouching controls already agreed. A separate held charge experiment reproduced the same delay on the LP shot at tick 80, LK Egret at 61 and MK Egret at 89. A late attempt to repeat an Egret additionally exposed a difference in when the previous child cleared its lock.

Routing the first standing record through the existing movement player allowed its immediate link to execute before motion. The isolated `walk53b` build matched all 32 inputs over 3,072 ticks against the prior original bank in both execution orders. The earlier walk-only pilot also preserved all 1,360 survey grades over 215,880 ticks. Those pilots provide no coverage for a new playable release.

The original child initializer branches on slot 3A at `0049A60D`. Egret children 42 and 44 have zero there and enter the scene on its next update. The independent viewport check and restored pilot agree that these two locks clear on ticks 293 and 319. The repeat at tick 350 is then accepted. A child whose initializer sets 3A requires a separate immediate birth check.

## Reproduction

Use the [roster native runner](roster-native.md) and the original input inventory. The following commands build and check the W52 baseline. The baseline reports differences where observed. Supply `--before build/roster-hold52` and `--require-match` to the last command when checking a new build and its own output folder.

```powershell
python -B scripts/roster_walk_return.py --survey build/agent-coverage/p10/all.jsonl --emit build/roster-p10-dev/held53.jsonl
python -B scripts/roster_native.py --fast --jobs 1 --batch 48 --resume --build build/roster-w52 --cases build/roster-p10-dev/held53.jsonl --out build/roster-hold52
python -B scripts/roster_walk_return.py --survey build/agent-coverage/p10/all.jsonl --reports build/roster-hold52 --build build/roster-w52
```
