# C64 character first pass

The user-agreed bounded first pass is complete for all 17 remaining fighters.
This closes the complete default-suite and frozen-replay milestone; wider
original-game acceptance remains separate.

## Verified shared build

- All 17 complete character default suites pass: zero failures or skips.
- All 20,166 combat replays match across 3,174,528 original frames, including
  Filia's 622 cases. Restored execution and reversed Filia order agree.
- All 1,208 shared regressions pass across 147,464 ticks.
- Painwheel's 156 Flight controls match across 66,160 ticks, including
  restored and reversed execution; all 20 legal Scythe controls also match.

The original non-Filia action grades remain 18,283 confirmed matches,
1,225 equal original misses and 36 unsupported positive-control annotations.
Those annotations receive no additional successful-action credit.

The playable application is `runtime/skullgirls-main-menu.exe`, SHA256
`3839b11b5b4ab2328d6cc16e082b37cff8149ed54d89fc94e92047e67c73f81d`.
The immutable application, trace, exporter and 17 default-test executables
are pinned in `build/roster-c64-firstpass/pins.json`. The normalized runtime
source aggregate is
`cd77226fab4eb8cbc22a519ef97529c4d82f64dcff1d6d29ce988abba9ec65a1`.
The bound result is `build/roster-c64-firstpass-validation.json`; copied
runtime and test/configuration inputs are in `build/roster-c64-source`.
A [published checkpoint summary](checkpoints/c64-first-pass.json) retains
the executable identities, results and local evidence hashes with the source.

## Corrections and original evidence

The runtime includes original-backed Scythe response/capture, active hurt
reaction contact writes, and Flight scan, world-coordinate, landing and
category corrections. Existing resource, anchor and RNG fixes remain included.

Most default failures came from moving fighters after reset, leaving the
camera, facing and opponent context initialized for different positions.
The corrected fixtures declare their intended positions before reset and
retain their damage, capture, meter, recovery, rollback and presentation checks.
Beowulf's prepared Hype is assigned to its authoritative authored grab bank.

Two final expectations were checked directly against the original:
Sekhmet 208 needs a native-positive low-air seed against the grounded target;
Umbrella's grab counts two contacts but only one 1,200-damage landing event.
The latter now explicitly checks that there is exactly one damage event.
Each character's linked evidence document records its controls and limits.

## Next pass

Full ordered move-route coverage, live mixed team interactions and complete
rendered/audio presentation remain open in
[the wider acceptance queue](roster-full-acceptance.md).
The separately sealed candidate24 regular-tag port passes its declared
actor/contact/event/bike/Annie panels. Its integration and remaining IPS and
captured-tail dependencies are deferred; it is not part of C64.
