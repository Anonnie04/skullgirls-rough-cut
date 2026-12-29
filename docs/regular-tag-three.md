# Three-member original handoff candidate

This candidate is now integrated into the shared runtime and has passed its
original panels on the combined build. See the
[implementation checkpoint](roster-destination-implementation.md). The
candidate history and remaining full-function dependencies below are retained.

Candidate24 passes every declared panel and has been handed to the parent for
the combined build and regressions. Older failed candidates21 and23 remain
sealed. This is a finite original-backed milestone, not full-function or full
character acceptance.

The sealed tree is `build/agent-parasoul/regular61/candidate24`. Its normalized
gameplay aggregate is
`83747fb9494d3680dca5143f369f926bf41673c4857d9cfcb3f51c85760abc63` and binary SHA256 is
`3a551b4543514610e245e5105800c31ccaa995db3b8301a3d393e79bab2b21f9`.
The apply-ready proposal against the staged Flight/C63 source is
`regular-tag-c63-review24.patch` in the evidence parent, SHA256
`0da79df22bcfce12b200b07de275b96baae460aa741dae3d681948c59d98b5f7`.
It passes `git apply --check`; no shared runtime file was edited by this agent.

The three-member comparison passes 34,560 actor observations, 28,020 supported
record/timer observations, 304 actor sound/spawn/effect events and 258 visible
bike observations. The 20 positive/whiff/return-contact cases also pass, as do
all old clock controls and 4,808 independent Annie observations. Every panel
reproduces its trace and shipping checksums after divergent prediction and
restoration. The reports are `three24-comparison.json`,
`contacts24-comparison.json` and `prototype24-comparison.json`.

## Original routine and dependency map

The implementation guide is `0058A190`'s request loop at `0058D4FB..0058D5A5`
and the complete recovered `005A6A90` in
`output/hud-audit/005a6a90.cpp`. Original actor clocks, command scans, scripts,
camera, floor and collision routines are executed in the native fixtures.

The regular positive-request path uses mode0. It checks the requested reserve,
falls back to the other living reserve, exchanges the point with the selected
order entry, publishes old/new role1B, copies outgoing2F to incoming31, moves
meter42 to the new point, clears the old42, and copies94. The order is not
sorted afterward: repeated handoffs can produce `[0,2,1]`. This is directly
ported into the private per-slot model, rather than deriving reserve rank or
selection from absolute slot number.

`0058CE82..0058D231` scans actual reserve health and96, publishes point/reserve
availability1C, and copies the point integer origin/facing. The next command
scan uses that publication. A living but still departing reserve can therefore
deny a rapid tag. There is no fixed wait in the candidate. It uses the actual
authored96 and publishes after both point updates. The native write to96 was
observed at `0048C22B`; it comes from Offscreen_Idle_Loop's enabled variant.
The existing input adapter samples every authored entry update, so old chord
edges cannot turn into a later normal attack.

Original mode0 advances the outgoing actor through `004985C0`, `00498AE0` and
`0049C7B0`, then advances the incoming actor, calls `0049C840`, and co-moves any
captured actor linked at338 before restoring pending displacement globals.
The candidate reuses existing authored record/physics and contact adapters;
those are entity integration glue, not a claim that every native call has
been copied verbatim.

The full routine's unresolved dependencies remain explicit:

- After the current native fixture prefix endpoint `005A6C9D`, the routine
  copies the per-actor red-black IPS map at35C when incoming slot47 is zero.
  It uses `_Find_lower_bound`, `operator_new(0x18)` and `00460570` insertion,
  preserving the move-key byte, then sets incoming combo stage354 to5.
- It copies slot26 when incoming defaults at2E8 have a positive undizzy
  limit. Existing damage/meter arithmetic handles that variable, but the
  complete handoff publication still needs a measured combo context.
- The captured338 tail, negative-request order rotation, and mixed
  guard/DHC/KO/snapback sequencing have not received new native controls.
- The separate stage category/slot22 publisher and SnapoutLockTimeOK timer81
  propagation are not replaced by an invented generic readiness rule.

HUD `combo_attacks` is a damage-scaling record, not the missing native IPS map.
It is not substituted for that dependency.

## Carrier invariant and finite controls

The private model stores a deep-copying heap per absolute team slot. It
initializes real bench actors through authored Offscreen_Idle, advances every
bench actor, and uses only the selected incoming actor's saved state/origin.
That incoming carrier is removed; the active slot must have no bench carrier
when it next departs. A later tag therefore cannot overwrite a different
still-live departure. Snapshots and the shipping checksum include all carriers
and the actual roster order. No additional inline large fighter is added to
the Windows stack.

The scoped three-member adapter is `scripts/team_native_three.py`. It supplies
the declared three actor pointers to the unchanged helper's stage array, then
reuses its actual original x86 call and post-prefix publications.
`scripts/team_native_handoff.py` is byte-stable. No host output contributes to
the original stage inputs.

`scripts/parasoul_three_tags.py` supplies16 cases, 750 ticks each: both player
assignments, facings, starting orders and settled/rapid inputs. Settled tags
occur at30,250,500. The rapid Para-first case earns30,145,250,500; the
Filia-first case earns30,145,500 and rejects250. These are native outcomes of
the supplied input history, not expected times installed into the fixture.
The bank is `build/agent-parasoul/regular61/three-native-full1/report.json`.

Candidate21 matches all34560 actor observations and304 actor emitter events,
including all rapid acceptance/rejection results, and restores identically.
Its strict failed report is `three21-comparison.json`. It differs on two
visible bike contexts at266 (native y=-89, host y=0). The visibility check is
limited to a bike center inside the native viewport while its real outgoing
owner is visible; later global child-removal behavior is not silently graded.

Publishing the true hidden owner x50000 also exposed the existing generic
offscreen cleanup's treatment of Annie's attached logical manager. Its native
authored39 attachment follows that hidden owner. Candidate21 removes the
manager at377 and fails all eight independent Annie controls; that failure is
preserved in `prototype21-comparison.json`.

The final private investigation checks the bike's original absolute world
records with A2 disabled, and the existing pending-owner-write lifecycle's
self-successor handling. These are being validated separately; neither a
position offset nor a blanket offscreen-culling exemption is proposed.

Candidate24 resolves those two dependencies. The existing pending-owner-write
predicate now considers its move script and the next iteration of a self
successor. Annie's attached logical manager therefore keeps its authored
lifecycle at the true hidden owner position; there is no name-based or broad
culling exemption. The bike uses the existing staged absolute world-record
path with its authored A2 disabled. Its previous-carrier position is sampled
every update, matching the original child update. A separate physical-origin
argument supplies committed carrier coordinates to that attachment step while
leaving the expression-bank A0/A1 unchanged. No position constant is added.

## Reproduction

```powershell
python tests/parasoul_three_tags_test.py --reference build/agent-parasoul/regular61/three-native-full1/report.json --host build/agent-parasoul/regular61/three21.tsv --restored build/agent-parasoul/regular61/three21-restored.tsv --binary build/agent-parasoul/regular61/candidate21/regular-tag-contact21.exe --manifest build/agent-parasoul/regular61/candidate21/manifest.json --out build/agent-parasoul/regular61/three-FRESH.json
```

This intentionally exits1 for the sealed failed candidate. The same test
binary supports `three`/`three-restored`, the default contact panel and
`restored`, plus `clocks`, `clocks-restored` and `annie`. Parent integration
owns the common build and the final enable/retain decision.

For the passing candidate, replace every `21` in that saved verification
command with `24`. It exits 0 and prints `matched`. The sole C++ translation
unit is `candidate24/tests/regular_tag_three.cpp`; it includes
`tag_contact_body.inc`, `regular_tag_test.cpp`, `tag_contact_observation.inc`
and the existing `combat_fixture.inc`. Those four new observer files must be
kept together when registering a common test target. They retain all earlier
CLI modes. The original script/helper snapshots are preserved under
`candidate24/original-fixture` and the complete raw source, test and library
pins are in `candidate24/manifest.json`.
