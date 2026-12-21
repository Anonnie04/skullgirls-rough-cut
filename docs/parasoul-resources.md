# Parasoul resources and charge timing

The [resource comparison](../scripts/parasoul_resources.py) runs 216 paired inputs in the supplied executable through the offline x86 fixture. All cases use a Parasoul mirror or Filia, test each player assignment and begin in each facing. These are supplemental checks. The existing roster move count is unchanged.

## What the probe measures

The panel starts with both teams at zero meter. In addition to the usual paired movement, attack, health and capture fields, it observes slot `42` for both actors, Parasoul's `63` and `64`, owner flags 22 and 24, and every live tear's move, record, `7c`, `86`, `ae`, X and Y. Slot numbers are hexadecimal and flag indices decimal. It samples the original actor memory after the paired update, independently of the host. The host exposes these columns in `--roster-resources`. A second run restores snapshots in `--roster-resources-restore`, checking all host fields including the state checksum. Floating point comparisons use binary32 equality.

The three consecutive launch groups require nine arc actors and nine settled tear actors. The probe reserves 18 separate actor regions for the duration of each trial. It never reuses an earlier actor's storage. More than four concurrent settled or dissolving bodies would stop the probe. No timing, command, award or contact outcome is injected into the original.

### Tear count and rotating slot

The 24 rotation trials enter the ground Toss chain three times. Each trial uses a single kick strength for all nine launches at gap 1,080. The move grants 0.5 per launch, reaching 4.5 on tick 200. The owner counter increments at each tear placement. The new tear stores the counter plus two as its threshold and the previous rotating slot as its index. The owner slot wraps after seven placements and ends at two.

In a light-kick stream the first placements occur at ticks 44, 61 and 78. A fourth body briefly coexists with the previous three on tick 124. On the next tick the oldest tear transitions to GroundDissolve 14. Subsequent placements use the same rule. Medium and heavy tears use AirDissolve 7. The test observes the retiring body's record until it disappears. The light and medium runs end with no direct hits at this spacing. Heavy air tears land three strikes on ticks 346, 357 and 358, leaving the target at 15,100, 14,500 and 13,900 life. The two final native meter balances are 12.972221374511719 and 2.7430553436279297. The [earlier tear chain diagnostic](roster-tear-chain.md) independently covers the hit order of overlapping ground tears.

### Commands and repeat locks

The 144 charge trials use 35 and 36 held samples after four neutral ticks. They finish back charge with forward and any punch for Napalm Shot or any kick for an Egret. Down charge finishes with up and any kick for the three Quake entries. The shorter controls never enter the target. Every 36-sample input enters on tick 40 and grants 2.5. Positive cases continue for 180 ticks after the trigger. The target is a stationary dummy at gap 970.

The 48 repeat trials hold back through recovery and request a second action. Shot LP at tick 87 and Call LK or Dive MK at tick 95 stay locked. Shot at tick 111 and both Egrets at tick 350 succeed. The two Egret locks clear on ticks 293 and 319 respectively. These command samples establish the two sides of the lock, without claiming that each successful repeat is the earliest buffered input.

The original factory copies child defaults at `00491BF5` and runs the spawn's assignments at `0049A4B1`. Slot `3a` stays zero for both 42 and 44, so `0049A60D` bypasses the immediate marker and returns at `0049A630`. With a nonzero control it enters `00498AE0` and the marker at `00499980`. The normal stage actor queue has already been assembled before the creation. The subsequent Leap predicates inspect slot `0e` for the vertical camera exit. The comparison obtains that value from the original `0049BC5C..0049BFC9` pass on the current child and viewport, alongside `0d`. Omitting that field can leave the lock active indefinitely.

### Egret Charge and team meter

The heavy Egret captures the stationary target on tick 116 in the mirror and tick 115 against Filia. Its Grab record awards both teams 4.166666507720947 through `19:42` and `11:42`. The owner had already earned 2.5 at command entry. The first impact leaves 15,300 life and the slam on tick 133 leaves 15,000. There is no independent ordinary hit record awarding an additional 0.625 to the victim or 2.5 to the owner. The check includes the carried victim's observed pose, facing, world position, velocity and health. The earlier [projectile fixture](parasoul-peacock-projectiles.md) covers 432 tear placement and 32 Motor Brigade cases with distinct camera and actor observations.

The [ordinary throw supplement](roster-capture-meter.md) measures the two team balances on successful forward, back and air capture separately. Its inputs and results are outside this 216-case panel.

## Measured results

W52 (`3873f44c`) produced 160 matches. The eight heavy Egret contacts exposed the extra ordinary strike award. All 48 held repeats first diverged when the host waited in Stand for a tick before walking back. The corrected W53 host (`ddd61772`) matched all 216 controls over 38,056 ticks with the same 216 original traces and zero rollback differences. Separate W53 [meter selection](../scripts/roster_meter_trace.py) checks passed 64 Parasoul and 64 Peacock inputs, including direct thresholds, intermediate gains and rejection. The [Stunt Double](roster-stunts.md) comparisons also repeated on all 17 fighters, matching 816 inputs over 28,208 ticks.

## Reproduction

Use the normal local build and original-data locations. The commands below create independent reports under the selected output root.

```powershell
python -B scripts/parasoul_resources.py --build $build --out "$run/resources/parasoul"
python -B tests/parasoul_resources_test.py --reports "$run/resources/parasoul" --require-matched
python -B scripts/roster_meter_trace.py --build $build --out "$run/resources/meter"
```

For a fresh original run, add `--fresh` to the comparison scripts. The input and dependency keys select the original bank separately from the host executable hash. Each resource result includes the digest of its original trace. Reusing that original bank does not reuse host output.

This panel checks the listed one-sided inputs against neutral targets. It leaves simultaneous opposing projectile timelines, challenges involving active assists, arbitrary charge interruptions and charge lengths outside the measured samples to separate checks.
