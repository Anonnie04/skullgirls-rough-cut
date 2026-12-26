# Beowulf complete default suite on C63

The complete Beowulf default suite passes on a private copy of sealed C63 plus fixture corrections. All existing assertions remain, including command/meter selection, chair entities/pickup, damage/capture/recovery, Hype, presentation freeze, rollback, tags/assists, launcher chains and the EX Fisherman regrab route against Annie in both facings. One new assertion checks that the grab has an authored owner clock before configuring its synthetic resource.

The runtime and adapter sources are unchanged. The patch changes only `tests/beowulf_moves_test.cpp`:

1. Set each fixture's intended `practice_starts` before `reset_practice`, so reset establishes the intended facing, stage and camera state. The old sequence reset at the preceding fixture's positions and teleported the actors afterward. Commands failed with `expected=191 got=112`; after the mirrored combat panel, a subsequent grab also inherited the wrong facing.
2. Set the EX fixture's injected Hype on the authoritative `f.throw_playback` state as well as its public adapter mirror. The authored grab clock owns the captured sequence. Setting only `a.state` was replaced by the active clock's zero Hype on the next tick. The EX flag, victim retention, regrab and final hit-count assertions are retained.

Original instruction execution provides two bounded checks. QCF+LP after seven neutral ticks selects move 192 in both facings at X800 against X1400/X200, within the unchanged 191..193 command assertion. A synthetic captured-owner setup with Hype 3 runs the original selection/evaluator through `312 -> 313 -> 317` with local bit 16 true in both facings. The latter is a selector/record control, not a complete legal capture-route comparison. The relation operand follows original `FUN_0048bec0` at owner `+0x2dc`; local flags read original `FUN_0048bf30` at `+0x2c4`. Selection reuses the existing original ranges `0049876d..00498ab1` and `00499ef5..0049a1ec`.

The host's final route reaches regrab 318, returns to controllable 267, accepts the final slam, finishes with three hits and 1,912 damage, releases its victim and recovers to Stand 21 in both facings.

Artifacts are under `build/beowulf-agent/default-c63`:

- `beowulf-default-fixtures.patch`: unapplied to shared tests at collection time; clean `git apply --check`.
- `receipt.json`: hashes for copied source/tests and every consumed library/support object. It verifies that only the Beowulf test differs from the sealed C63 copy.
- `default-final2.log`: complete default pass, exit 0.
- `native-command.json` / `native-command.py`: original command control and exact inputs.
- `native-ex.json` / `native-ex.py`: original synthetic EX selector control.
- `compile.rsp`, `compile-final2.log`, `beowulf-default.exe`: private MSVC x64 C++17 `/Od /MD` build.

Baseline source aggregate: `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`.

Private binary SHA-256: `a75295ae3dcc1070c446a31ee9da40639c1d3ff57f96e370efbba7a682720d1a`.

Reproduction from the private directory:

```powershell
cmd /c '"C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\Tools\VsDevCmd.bat" -no_logo -arch=x64 -host_arch=x64 && cl @compile.rsp'
.\beowulf-default.exe F:\Steam\skullgirls-decomp\runtime\data02
```

This is the complete existing host default suite, not full original-match or presentation acceptance. The separate 64-case earned-Hype and 24-case tag resource panels retain the scope described in [the Hype report](beowulf-hype.md). Full pin/referee behavior, broader legal EX/regrab comparison, contact team behavior and remaining presentation requirements remain open.
