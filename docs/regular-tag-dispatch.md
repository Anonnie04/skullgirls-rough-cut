# Original regular-tag dispatch investigation

The private candidate matches the measured unopposed Parasoul/Filia round trip and Annie's independent Star Power controls. It is an integration proposal, not full team or character acceptance. This investigation changed no shared runtime source, CMake entry, existing Parasoul test or filia-trace observer.

## Baseline and sealed candidate

The baseline is sealed C61, normalized source aggregate `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`. All 133 raw files in Annie's verified source/support tree were checked before copying it. The receipt is `build/agent-parasoul/regular61/source61-receipt.json`.

The validated source, observer, response file, support libraries and binary are sealed in `build/agent-parasoul/regular61/candidate11`.

| Artifact | SHA256 |
| --- | --- |
| Normalized gameplay source aggregate | `79c1d0c67069baeb19a43d255a7f9583b6736e8da6c913cf3822d4ac205b3293` |
| `candidate11/regular-tag11.exe` | `e58d0c3c5b5be3122ebe6be68ca165cc30e05463ed7add39838eae345eb34bf5` |
| `regular-tag-dispatch.patch` | `31c6ec0cbd632f74dd3ee5cdd0fe6a4bf58accecbbe5cbf6210ba71e331fdefd` |
| Original Parasoul/Filia report | `6fbede747ca613b1b84e8f449c72efd20fba95e84fa52268833724b607362f1f` |

`candidate11/manifest.json` includes raw source, test and library hashes, the binary hash and the normalized gameplay aggregate. The raw compiled inputs were checked unchanged before and after compilation. The proposed patch is against C61 plus Annie's separate owner-resume patch, also included in this candidate. That already validated resource fix is a dependency, not a new regular-tag change.

## Original fixture and setup corrections

`scripts/parasoul_regular_tags.py` runs eight 500-tick controls: Parasoul to Filia and back, or Filia to Parasoul and back, both player assignments and both initial facings. MP+MK is pressed on ticks 30 and 250. Stage width is 3750, floor is 64, declared initial separation is 1600, and team meter starts at 300. Opposing Filia receives a jump input on ticks 60 and 280, identically in native and host. No host result contributes an original expected value or camera bound.

The native fixture retains both actor objects, shares one input history, propagates slot 95 in reserve-before-point order, and runs original post-actor health, availability, rank and integer-origin publications. `team_native_handoff.regular_tag` consumes the real TagOut request through `0058D4FB..005A6C9D` and records the actual callee mode. All 16 handoffs use mode 0, advancing both outgoing and incoming on the request tick. Roles change on ticks 30 and 250; visible bodies retain separate authored clocks.

The corrected fixture initializes the reserve with complete authored Offscreen_Idle. Starting directly in its Loop skipped A2 disable and cached support initialization. The scoped actor adapter passes actual A2 to the original floor function; the ordinary paired adapter always enables collision and incorrectly clips offscreen teleports.

Parasoul TagIn child 1 carries an attack and nonlocal owner writes. The fixture runs its initializer and clocks. Each tick uses original rectangle transform `0049E350` to check eligible point/child attacks and both push boxes. Any potential contact or body separation aborts generation. All eight final controls pass these checks through returning Stand and reserve idle. Point category/slot 22 remains independently initialized; this does not claim a complete six-actor stage.

Failed pilots remain intact. `native-full`, `native-a2` and `native-initialized` are clock diagnostics, not contact-free full-stage proof. Geometry checks later found an umbrella overlap against neutral or crouching Filia despite wider initial spacing, because camera clipping brings her back into range. `native-unopposed1600`, `native-geometry-diagnostic`, `native-crouch1600` and `native-jump1600` preserve rejected attempts. The accepted bank is separately named `native-jump-pulses1600-full`.

## Runtime proposal and strict verification

The proposed dispatcher changes role after both point updates and before effect-manager updates. It retains outgoing authored playback on a deep-copying `FoitPlaybackState` heap allocation, publishing its actual coordinates and state to the saved effect owner every tick. The incoming uses authored Offscreen exit, entry and recovery. Initial reserve setup runs Offscreen_Idle; a returning reserve retains its real hidden origin. No inline large fighter copy is added to a team or snapshot.

The tag-only playback flag preserves staged world-record writes, cached support through immediate records, A2 floor enable, and independent A3 wall clipping. Original TagIn_Normal remains in the camera despite A3 zero. Missing fields receive table initializer defaults, not blanket zero values. Child writes merge before the next owner tick, preserving Annie's manager. The normal playable adapter resumes at authored Stand with its measured pose phase. The renderer can draw the retained departure at its authored pose and position.

`candidate11-comparison.json` records a strict match:

- Eight cases, 3760 ticks from first request through tick 499, 7520 body observations, and 5280 authored record/timer observations. Both bodies match move, pose, role, meter, x, y, vx and vy exactly as binary32. Authored playback also matches record and remaining timer. Internal normal point idle record/timer, prepared hidden prefix 0 to 29, facing flags, rank and same-frame viewport output receive no comparison credit.
- Eight rollback runs save during departures and entrances, diverge for three predicted ticks, then restore. Heap addresses must differ. All 4000 trace rows and final shipping checksums reproduce byte-for-byte.
- All 4808 postactivation Annie native observations match role, gauge and manager count. Her eight independently restored continuations reproduce their traces and final shipping checksums. Her existing 908-key inputs and native bank are unchanged.

New state is included in the shipping checksum. Adding default fields also changes checksum numbers for states without tags, so integration needs a new common binary/source identity. This is not C61 or C62 certification. Guard counter, DHC, KO and snapback branches are not intentionally changed; mixed-path common-build regressions remain required.

## Reproduction

From repository root, use a fresh output directory for original generation:

```powershell
python -B scripts/parasoul_regular_tags.py --out build/agent-parasoul/regular61/native-FRESH
build/agent-parasoul/regular61/candidate11/regular-tag11.exe runtime/data02 > build/agent-parasoul/regular61/host-FRESH.tsv
build/agent-parasoul/regular61/candidate11/regular-tag11.exe runtime/data02 restored > build/agent-parasoul/regular61/restored-FRESH.tsv
build/agent-parasoul/regular61/candidate11/regular-tag11.exe runtime/data02 annie > build/agent-parasoul/regular61/annie-FRESH.tsv
python tests/parasoul_regular_tags_test.py --reference build/agent-parasoul/regular61/native-jump-pulses1600-full/report.json --host build/agent-parasoul/regular61/prototype11.tsv --restored build/agent-parasoul/regular61/prototype11-restored.tsv --annie build/agent-parasoul/regular61/annie11.tsv --annie-reference build/annie-acceptance/native-full/report.json --binary build/agent-parasoul/regular61/candidate11/regular-tag11.exe --manifest build/agent-parasoul/regular61/candidate11/manifest.json --out build/agent-parasoul/regular61/comparison-FRESH.json
```

The saved verifier exits 0 and prints `matched`. New `tests/parasoul_regular_tags_test.cpp` is the exact sealed observer source under its repository filename. Root owns target registration and common-build validation. Private compilation used `cl @regular11.rsp` after `vcvars64.bat` in the candidate tree.

## Remaining acceptance

This milestone establishes declared two-member unopposed clocks and Annie resource timing. The proposal currently retains only one departure; three-member concurrent reserve clocks need an explicit model and original controls. Contact, body separation, incoming attack-descriptor publication, interruption, competing requests and other fighter pairs need native-backed checks before broad acceptance. Outgoing visual/audio queues are not yet integrated, and final rendered presentation is unverified. The prototype leaves the old regular travel branch unreachable after its early continue; integration can remove it under a separately pinned build. Full Parasoul acceptance remains open.
