# Marie C63 complete default correction

The sealed C63 `marie-moves-test.exe` reproduces `Marie combat damage move=166 facing=0`. The private correction in `patches/marie-default-starts-c63.patch` sets each combat case's intended `practice_starts` before `reset_practice`, replacing the two position assignments after reset. Every assertion and every other test function remains unchanged. No runtime correction or invented timing is involved.

`reset_practice` initializes each fighter at its start, derives both facings and measures the asymmetric camera boxes. Teleporting the public fighter positions after that sequence leaves the mirrored case with a different reset context. The existing reset routine already provides the required setup when given the intended starts.

The private binary passes the **complete default**, including normals, movement, all commands in both facings, all four captures, all 56 combat cases, Bunny creation/recovery, snapshots, regular tags and assist entry/exit. Captures 138/147/185/192 retain their original assertions and report 1000/1000/1300/650 damage, release and Stand recovery. The unchanged `--preview` path also passes all nine PNG save assertions; the files are retained under `build/marie-default-c63/build/marie-check/preview`. All 14 `--takeoff` checks pass.

Fresh original controls in `scripts/marie_default_native.py` reuse the existing configured x86 roster engine, authored selector, spawn/collision adapters and original contact functions. QCB+MK/HK against Parasoul selects the actual original 166/167 entry before its immediate 168 continuation, for both facings at gaps 550/850 and X 700/1000. Each 620-tick control produces three hits, reduces Parasoul life from 15500 to 14540, and recovers to Stand. These legal controls establish the original move and contact outcome separately from the default test's direct-entry exercise. The native paired harness retains its existing width-3750 stage; these are not a claim of complete frame equality with the width-1700 default fixture.

The worker copied and verified all 212 sealed C63 raw source/test inputs, all 118 normalized runtime source hashes (aggregate `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`) and all 15 link inputs from `build/roster-c63-source`. The only changed copied source/test file is `tests/marie_moves_test.cpp`. The private executable is `f848970a0c81b1294bb336c78e914439f9808c8abb0d886ccc3cc3a6ad819d9d`; exact raw inputs, build responses, native dependencies, logs and preview files are pinned in its manifest. Shared source and tests were not edited by this worker.

```powershell
build/marie-default-c63/marie-default.exe runtime/data02
build/marie-default-c63/marie-default.exe runtime/data02 --takeoff
python scripts/marie_default_native.py
python scripts/marie_default_verify.py
git apply --check patches/marie-default-starts-c63.patch
```

For the existing preview check, run the executable with an absolute data path while the working directory is `build/marie-default-c63`, keeping its hard-coded preview output inside the private directory. The exact compile and link commands use the copied responses after entering the private directory: `cl @compile.rsp`, then `link @link.rsp`, from the x64 Visual Studio 2022 developer environment.

This closes the complete-default fixture blocker only. The independent Bunny40 panel still has **32 strict matches and eight HP-tag stage-context differences**, and the previously documented broader move, team and presentation acceptance queue remains open. Preview save success does not establish original rendered-pixel or audio equality.
