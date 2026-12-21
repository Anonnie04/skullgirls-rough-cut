# Immediate launch and prop retirement in selected entrances

The W53 Release binary
(`abc150ca43f86980c883de17a2b807bb4eb87efe59cb6545c7f8701a4b568609`)
matched all **220 selected mirror inputs** in the corrected native
bank. The comparison covers 50,554 body and 55,636 paired prop
samples, including a second host run after restoring an earlier
state. No restore differences occurred. This is the selected clip
comparison for the 17 scripted fighters. Automatic selection, rendered
frames, audio and every possible random sequence remain separate.
The last hidden Glowball position in Fukua's Twins is observable
only in the original fixture.

## Which inputs changed

The paired stage comparison modeled each prop clock in creation
order. That alone missed an earlier script execution inside the
factory. The original dispatch path at `0049ADBA → 0049A650 →
0049A69E → 0049A260` tests slot 3A at `0049A60D`. A nonzero value
enters `00498AE0` through `0049A62B`. The initial record runs before
the next sibling's spawn script and the parent's remaining record
script. The actor list built at `0058BA98–0058BFF5` already has
its existing prop suffix sorted by creation serial. A newborn
does not get another clock update from that list during the tick.

The additional fixture applies the original first clock inside the
spawn callback and retains its pending motion until the stage pass.
It replaces twelve earlier native references. The comparison checks
the common prefix, every random draw's seed, the release boundary
and all unchanged controls. Only one result per input contributes
to each report.

| Entry | Inputs | First difference on W52 | Corrected observation |
| --- | ---: | --- | --- |
| Beowulf Finger Point | 4 | P1 tick 32 or P2 tick 36 | The flash draws bounds 100 and 300 before the owner draws 12 for its next delay. |
| Marie Walk | 4 | Tick 11 | The particle detaches before its carrier moves. Facing right, X is 888.291565 and Y is 195.672363. |
| Marie cMK Dash | 4 | Tick 5 | The first particle keeps the pre-step X. Facing right it reaches 2635.708496. |

For Beowulf, P1 sees the first flash at (2900, 488) when facing
right and (850, 488) when facing left. P2 sees (2913, 406.399994)
and (837, 406.399994), respectively. These supersede the staged
[Beowulf positions](roster-intro-beowulf.md). The physical launch
ticks and the inputs before launch are unchanged.

## Marie's paired stage

The ordinary actor pool stopped at 64 props on cMK Dash. The larger
fixture allocates independent scratch slots, checks the old seed-zero
prefix and then runs both actors with the scene seed set to one.
The companion continues its Stand clock while the other entrance
finishes. That clock can also emit flames. When an attachment
ends, `0044E389` decodes the destruction flag, `0049AC9C` and
`0049B318` set the retirement bit, and the pointer update at
`0058CB3A` transfers a surviving child to the removed object's
own spawner. This occurs after the dying actor's last attachment.
Walk's flame is still in move 2 on tick 190 at Y 0, switches to
move 16 on tick 191 and disappears on tick 194. Dash follows the
same sequence on ticks 271, 272 and 275. The paired extension also
covers both assignments of the previously unmeasured later dash.

## Evidence and reruns

The earlier W52 staged report is retained as `w52-combined.json`.
The corrected W52 report `w52-birth/combined.json` recorded 208
matches, 12 differences and no restore differences. Its normal
and restored host outputs have their own files. A second W52
replay reproduced those totals. W53 used the corrected bank with
a new normal and restored host run. Its report is
`build/agent-character/p14/release/w53-combined.json`.

The [ordinary fixture](roster-intros.md), [ending extension](roster-intro-endings.md),
[rider control](roster-intro-rider.md) and [paired Beowulf extension](roster-intro-beowulf.md)
supply the preceding reports. Use the same installed data, exporter
and occupancy reader as the original measurements, with fresh output
directories. The Marie and birth steps below target the W52 host
to retain the before-fix evidence. The last command can be repeated
with a later host and a new output directory.

```powershell
$p = "build/agent-character/p14"
$e = "$p/release"
python -B scripts/roster_intro_marie.py --build build/roster-w52 --baseline "$e/w52-intros" --combined "$e/w52-paired/combined.json" --out "$e/w52-marie"
python -B scripts/roster_intro_birth.py --build build/roster-w52 --combined "$e/w52-marie/combined.json" --out "$e/w52-birth"
python -B scripts/roster_intro_replay.py --build build/roster-w53 --reference "$e/w52-birth/combined.json" --reader "$p/roster-intro-occupancy.exe" --out "$e/w53-checked"
```

The birth command returns nonzero for W52 because that executable
differs. The final command validates the original inputs and script
digests, reports each prior verdict and writes `combined.json`
under its new output directory.

