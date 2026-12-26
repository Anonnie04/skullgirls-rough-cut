# Valentine loaded vials through regular tags

The private candidate preserves a legally loaded vial through tag-out, offscreen waiting, a return tag and the subsequent syringe throw. All 36 controls pass their original resource outcomes and host restoration checks. These are three vial types, levels one through three, both player slots and both physical directions.

The original controls execute 32,904 owner ticks and 72 regular-tag stage handoffs. The same Valentine actor survives both requests. Inputs earn the vial through the installed SyringeLoad move; the original child 33 initializer increments slot `63`, capped by its authored script. After the return tag, the legal Item Toss input selects Syringe 176. Child 35's original initializer inherits the loaded level, then clears the owner's level and type flags. No vial values or selected destinations are injected from the host.

The control uses `team_native_handoff.regular_tag` to consume each actual outgoing request and retain the two actors' original memory. It executes child initializers in x86 using the existing child manager. Child animation, projectile collision, the complete six-actor stage loop and presentation remain outside this native control. It establishes owner resource outcomes at the handoffs and syringe birth; it does not establish frame equality throughout a full team match.

Two host defects interrupted this sequence in the frozen source:

- The command filter excluded the original link from TagIn_Normal_Run 504 to TagIn_Normal_Slash 505. The loop remained invisible and never recovered. The candidate admits authored `TagIn_` to `TagIn_` links through the existing command selector.
- Offscreen state retained the loaded type flags 23–25 but dropped strength slot `63` when no child effects lived. The candidate stores the member's vial strength independently and restores it with the saved type. A cleared type still restores strength zero, preserving the separate DHC clear behavior.

The standalone host observer uses real inputs and normal tag recovery, with no direct tag or resource setters. It waits until the first tag, departure and cooldown finish, then waits another 180 ticks before saving. It completes the return tag, recovers in Stand, throws the syringe and returns to Stand again. Restoring the saved offscreen state reproduces the subsequent resource, meter, point-move and team-state observations. All 36 cases pass on the private candidate, and four grader tests reject incomplete matrices, invented resource outcomes, duplicate host observations and false passing grades.

The reports are in `build/agent-valentine/fixed-vials`: `report.json` contains the original controls, `comparison.json` binds the native outcomes to the host binary and log, and `host.log` ends with `VIAL_SUMMARY 36 0`. The unmodified private host pilot failed to recover from move 504; its diagnostics remain in `build/agent-valentine/host-baseline-pilot.log`. The source and linked libraries were copied before compilation and pinned in `build/agent-valentine/frozen/manifest.json`. The candidate source is pinned separately in `build/agent-valentine/fixed-source-manifest.json`.

The runtime and standalone target are integrated in C60. Its 36-case CTest and independent comparison against the unchanged native report pass; the observer SHA-256 is `9599c0430a4b0828cccc5977a2479573fb2c1d4597eea35337d35f61abfb0e80`. The shipping checksum includes saved vial strength, and the original AI bench-state publication reads the same authoritative member resource and type flags. Additional host assertions check both paths. The integrated report is `build/agent-valentine/vials-c60/comparison.json`. The original proposal files remain `build/agent-valentine/vial-tag.patch` and `build/agent-valentine/vial-test-target.patch`.

```powershell
python -B tests/valentine_team_vials_test.py
python -B scripts/valentine_team_vials.py --build build/roster-w57 --out build/agent-valentine/vials-integrated --reference build/agent-valentine/fixed-vials/report.json --host build/roster-current-release/valentine-vial-team-test.exe
```

The `--build` argument supplies the unchanged pinned exporter for original identity; `--host` selects the separately rebuilt observer. Omit `--reference` to repeat the original measurements. The script explicitly hashes the scoped handoff and child helpers without adding global original adapters or relabelling older combat banks.

This milestone does not close Valentine's wider character acceptance. Loaded-vial assist and DHC consumption boundaries, live poison contacts through team interruption, revival and counter recovery across all legal team states, complete original stage parity, and presentation still need independent comparisons.

The later [default-suite acceptance report](valentine-default-suite.md) records the complete default pass and keeps these remaining live-team and presentation requirements explicit.
