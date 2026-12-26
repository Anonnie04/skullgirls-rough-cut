# Legal Hatred Guard contacts and release timing

The additional armor fixture starts from neutral with zero meter and sends ordinary held HP and a single opponent LP input. It does not seed a move, armor budget, damage bank or contact. Each stream continues for 300 ticks through the strike or interruption and both fighters' grounded recovery.

There are seven families: an unopposed charged HP, an incoming jab before armor activates, and five jab timings during the armored charge. The complete panel covers Painwheel mirrors and Filia, both player slots and both physical directions: 56 inputs and 16,800 paired ticks. The input identity is `6cf5f1f3cabd70e2d679164c1b701b4462ee6063e596a2f0e822ecbde361683c`.

## Verified milestone

On C58b trace `da27d7dc`, **all 28 Filia inputs match over 8,400 ticks**, including both team meters, ordinary playback, restored playback and reversed case order. Every original supplies a positive witness for its requested path. The four early jabs interrupt the entered HP before armor starts. The twenty armored contacts preserve s.HP_Normal 117, consume the original armor budget from three to two, store damage, retaliate and recover. The four unopposed controls strike and recover without an incoming hit.

The full mirror-and-Filia panel has 36 matches and 20 differences, with all 56 intended original paths confirmed. Every original reaches its final input. Both restored and reversed host runs agree with their ordinary host runs. The 20 differences are all mirror charge-release cases; they remain open and are not counted as matching evidence.

The matching scoped report is `build/agent-painwheel/armor-filia-c58b/report.json`. The full diagnostic is `build/agent-painwheel/armor-final-c58b/report.json`. Their saved inputs, ordinary host output, restored output, reverse-order output and keyed original files are retained alongside the reports. Neither report closes the wider first pass.

## Original execution

The existing roster fixture conservatively stops on temporary incoming-script records. The optional `painwheel_armor_reference.py` helper admits only the installed s.HP_Normal 117 armor override. It executes the original `0049ADD5..0049AFD1` block, including the native float save/restore loop and pending incoming expression evaluation. Six independent synthetic controls confirm that only slots 54, 56, 5B and 5D survive that temporary pass, while other float writes and the pending-script pointer are restored. Those controls verify the adapter and carry no gameplay credit.

The armor contact reevaluates the current authored record without spending a second animation tick. The ordinary paired continuation advances its clock to start a new hurt record; an absorbed hit has kept the current move. The reference still uses the original predicates, expression engine, collision, damage, meter and motion routines. It reads no host outcome. Both the fixture and this explicitly scoped helper are hash-pinned in the original-bank identity; the historical roster fixture and its banks are unchanged.

The original witness records include armor and stored damage. The common host trace exposes their resulting life, damage, animation, timing and meter behavior, but does not expose the host's raw armor and bank slots. Direct equality of those two raw host resource slots is not claimed.

## C60 correction and private validation

At tick 44, a mirror jab's eight-tick hitstop changes the charge-record alignment when HP is released. The original reaches record 29, pose 212. C58b retains record 24, pose 209. The first proposed held-record correction was integrated into C60, but C60 still differed on the same twenty cases. Its failing report remains in `build/agent-painwheel/armor-c60`.

The remaining error was the ordering of the per-record override. On tick 44 the original first enters immediate record 23, runs its tick override and clears charging bit 22. Records 24 onward therefore see the released state and can request further immediate passes. C60 ran that override only after the immediate-record loop, so record 24 saw the old charging bit and ended the loop too soon. Rechecking the previous held record cannot correct this ordering.

`build/agent-painwheel/painwheel-immediate-armor60.patch` adds move 117 to the existing immediate-marker `apply_tick_override` gate. It adds no release constant or new state. Its SHA-256 is `80c6af826af24c1715ffb2196f14041de7b9f4815f528622b5b4c72509818891`.

Private trace `ebe45bd5` passes **all 56 inputs and 16,800 ticks**, with 56 positive original witnesses, zero restored-playback differences and zero case-order differences. The saved verifier passes. Its inputs, original dependency identities and every compressed original file are identical to C60's failing panel. A separately rebuilt private C60 baseline reproduces all twenty failures using the same copied libraries and auxiliary objects.

The sixteen additional controls in `painwheel_armor_release.py` check an earlier release on tick 42 and a fully charged HP into ordinary guard. All sixteen match in C60 and the corrected candidate over 4,800 ticks, including ordinary, restored and reversed execution. C58b fails four mirror early-release cases at tick 43; C60's held-record rescan fixes them. This demonstrates why that earlier rescan remains necessary alongside the immediate-marker correction. All eight charged-block controls agree, including active descriptor eligibility and damage, and each confirms exactly one original block through recovery.

The separate frozen Painwheel survey retains all 1,080 gameplay agreements over 173,144 ticks: 968 confirmed actions, 104 equal original misses and eight missing-positive-control annotations. The annotated survey returns 2 and supplies no positive action credit for those notes. It has zero rollback differences.

The private source copy matches the C60 source manifest except for the single immediate-marker gate. It restores the copied Big Band experiment before building. `build/agent-painwheel/immediate60-pins.json` records the copied source, test includes, libraries, auxiliary objects, compiler/linker response files and resulting executable identities. `build/agent-painwheel/correction60-evidence.json` binds those pins to the baseline, corrected, extra-control and survey reports. The corrected header has been handed back for integration; the common C61 build still requires its own replay.

## Reproduction

The scoped matching milestone and native adapter controls:

```powershell
python -B scripts/painwheel_armor.py --build build/roster-c58b --opponent filia --out build/agent-painwheel/armor-filia-c58b
python -B scripts/painwheel_armor.py --build build/roster-c58b --opponent filia --out build/agent-painwheel/armor-filia-c58b --verify-only
python -B tests/painwheel_armor_test.py --native
```

The full diagnostic returns 1 until the twenty differences are corrected. Its saved verifier also returns 1 after validating that those differences have been retained:

```powershell
python -B scripts/painwheel_armor.py --build build/roster-c58b --out build/agent-painwheel/armor-final-c58b
python -B scripts/painwheel_armor.py --build build/roster-c58b --out build/agent-painwheel/armor-final-c58b --verify-only
```

The corrected private build and its extra controls:

```powershell
python -B scripts/painwheel_armor.py --build build/agent-painwheel/immediate60 --out build/agent-painwheel/armor-immediate60
python -B scripts/painwheel_armor.py --build build/agent-painwheel/immediate60 --out build/agent-painwheel/armor-immediate60 --verify-only
python -B scripts/painwheel_armor_release.py --build build/agent-painwheel/immediate60 --baseline build/agent-painwheel/baseline60 --previous build/roster-c58b --out build/agent-painwheel/release-controls60 --verify-only
python -B scripts/roster_native.py --fast --jobs 1 --character painwheel --cases build/agent-coverage/p10/all.jsonl --build build/agent-painwheel/immediate60 --out build/agent-painwheel/survey-immediate60
```

For the common rebuilt snapshot, use a new output directory. The keyed original cache is independent of the host and can be reused. Require all 56 matching positive outcomes and all sixteen additional controls, no restored or order differences, and preserved earlier combat coverage. These measurements do not close Painwheel's full character acceptance.

Remaining armor work includes exhaustion, sweep or throw interruption, multiple absorbed hits, other armored attacks, Install-dependent modifiers and team interruption. Flight-cancel inventories, full live team collisions and rendered presentation remain separate milestones.
