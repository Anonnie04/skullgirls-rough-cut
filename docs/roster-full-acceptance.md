# Remaining character acceptance

**Current status:** the residual destination inventory is accounted for:
**1,630 active verified, 14 original-inactive, zero unresolved**. The current
build passed **164/164 tests** and [216/216 bot matches](ai-completion-handoff.md).
The [current completion audit](character-completion-audit.md)
groups the outstanding acceptance work into six shared workstreams and
supersedes the work assignments, pending integration and failure counts
below. Those sections record the historical C60–C64 work; they are not a
current instruction to launch agents or reimplement resolved paths.

The user-scoped [C64 first pass](roster-first-pass64.md) is complete: all 17
complete default suites, the frozen combat survey and shared regressions pass.
The user deferred the wider move/team/presentation requirements below to a
subsequent pass. Candidate24 tag integration remains deferred.

The continuing task covers the remaining 17 fighters' move coverage, live
teams and presentation. Each fighter retains its dedicated agent. Three
workers run concurrently; the shared runtime and integrated builds belong to
the coordinating agent. A completed milestone returns its worker slot to the
queue, while that fighter's unfinished requirements remain assigned.

W57 is the immutable comparison baseline. Its 20,166 equal combat replays
and independent panels remain recorded in the
[checkpoint](roster-w57-checkpoint.md). They do not close the requirements
below. Filia's earlier bounded first pass is not a substitute for this wider
acceptance request.

## Acceptance requirements

Each fighter needs original-backed evidence for these areas before its full
acceptance can be marked complete:

- Review every residual authored input destination and its ordered incoming
  links. Classify internal, disabled and context-dependent routes with native
  evidence. Require positive legal controls for playable commands, including
  resource and early/late cancel boundaries. An identical original miss
  supplies no successful-action coverage.
- Earn knockdown, OTG, recovery and burst opportunities through live inputs;
  compare the subsequent decisions and full recovery. Prepared-state controls
  remain separate.
- Follow assists through entry, actual contact or an intended whiff,
  interruption, recovery and departure. Follow tags, guard switches and DHCs
  through playable incoming states and repeated handoffs. Check retained
  character resources, living objects, health and shared meter across them.
- Exercise character-specific partners and opposing mechanics, including
  simultaneous and reflected objects where applicable. An unsupported
  original operation is a reference task, not an exemption.
- Compare automatic and held entrances, body and attachment presentation,
  resource HUD, effects, camera, hitstop and audio timing with the original.
  Asset loading and synthetic rendered examples alone do not establish full
  presentation parity. Keep actual original captures and device/platform
  limits explicit.
- Revalidate the common playable build, original inputs/references and
  restored execution after shared runtime changes. Keep different builds'
  evidence separate.

## Dedicated queue

| Fighter | Dedicated agent | Current milestone |
| --- | --- | --- |
| Parasoul | `/root/parasoul` | Private authored tag roles and Annie gauges agree; validating entry contacts and departure presentation |
| Peacock | `/root/peacock` | Live OTG milestone passed; continue assist travel, departure, interruption and presentation |
| Umbrella | `/root/umbrella` | Live guard-switch entry passed; continue through contact, interruption and recovery |
| Cerebella | `/root/cerebella` | Corrected complete default suite and Gorilla recovery pass C62; residual routes, teams and presentation remain |
| Ms. Fortune | `/root/msfortune` | Complete head cycles agree after birth; constructor phase, default recall fixture and team contacts remain |
| Painwheel | `/root/painwheel` | Armor/release panels pass C61; legal Scythe correction prepared for C63; Flight/Install coverage continuing |
| Valentine | `/root/valentine` | Vial roundtrips pass C62; private poison correction and complete default fixture validation continuing |
| Double | `/root/double` | Full Moai expiration/recovery passes C60; transformations, teams and presentation remain |
| Squigly | `/root/squigly` | Both charge counters and AI publication pass C61/C62; default stance fixture and live follow-ups remain |
| Big Band | `/root/bigband` | All 48 armor sequences pass C61; mirrored parry fixture and live teams remain |
| Fukua | `/root/fukua` | Continue shadow persistence, live teams and presentation |
| Eliza | `/root/eliza` | Sekhmet resource/anchor correction passes C62; blood, remaining teams and presentation remain |
| Beowulf | `/root/beowulf` | Hype point/resource continuity passes C62; chair/GrabMode and complete teams remain |
| Robo-Fortune | `/root/robofortune` | All 24 resource roundtrips pass C62; 16 strict post-Ram object differences remain |
| Annie | `/root/annie` | Resource continuity and reserve AI pass C62; exact tag clocks await shared dispatcher |
| Black Dahlia | `/root/blackdahlia` | Ammunition host roundtrips and reserve selector pass; full native team timelines and presentation remain |
| Marie | `/root/marie` | Shared Bunny RNG integrated C62; eight HP-tag stage-context comparisons remain open |

Shared work starts with persistent reserve resources and the original HUD
controller's reserve-ammunition path. Runtime changes need measured original
behavior and an integrated replay before any acceptance status changes.

## New live milestones

Umbrella's `acceptance1/live-guard` bank passes 48 cases and 3,424 original
ticks on W57: 32 funded switches from actual jab blockstun and 16 low-meter
rejections. The independent validator repeats the complete measured host
timeline and restoration. It ends at the first incoming assist record;
subsequent contacts and departure remain queued. See
`build/umbrella-agent/acceptance1/live-guard/evidence.json` and the
[Umbrella audit](umbrella-transition-audit.md).

Peacock's `live-otg57` bank passes 40 complete 300-tick timelines, including
20 earned OTG contacts, eight after the victim is lying on the floor. Sixteen
separate controls also succeed. Four later Bang follow-ups against Filia miss
the low hurtbox and receive no OTG credit. Both fighters return to Stand in
every input; reversed order and restored playback agree. See
`build/agent-peacock/live-otg57/summary.json` and
[Peacock's live OTG evidence](peacock-live-otg.md).

The shared reserve-ammunition texture selector matches the original x86 block
`0063dc6d..0063dd66` in 784 states. C60 integrates member ammunition and vial
storage, reserve rendering, guard-switch origin and deadline corrections,
Valentine incoming recovery, Cerebella's authored Gorilla controller and
reaction pause, Fortune's immediate recall scan, and a guarded Painwheel
held-record scan. Its eight focused CTests pass. The final two changes still
have directed audit failures described below.

## Common candidate C60

The immutable candidate in `build/roster-c60` has playable SHA-256
`fba31ad2120205b039e8e0caef6f9b0b5a1c164b8999de3cb5c32bcbfdf61984`
and trace SHA-256
`a13a718b6dc9f3de14d178d245582290adc257013f4b8410e4fe84c38161c155`.
Its 118 normalized source hashes aggregate to
`1c4a44b3e22b0dff0f019a65da173dbe5c009808b08f50826521c9381ff81f66`.

All 19,544 frozen non-Filia replays agree across 3,074,736 frames, with no
restoration differences. Inputs, original dependencies, reference banks,
comparators and every result row are identical to W57. Their original action
grades remain 18,283 matched, 1,225 unreached and 36 unsupported controls;
equal misses do not acquire action credit. The strict aggregation is
`build/roster-full60/summary.json`. Filia's separate first-pass verifier also
passes all 622 combat cases and 176 additional team, assist, reserve-super
and intro cases. The shared regression panel passes all 1,208 cases over
147,464 ticks. The wider Windows and presentation requirements remain
separate from these completed replays.

Additional C60 checks now pass:

- Cerebella: 24 complete Gorilla Throw timelines, 9,600 ticks, eight legal
  midrange captures and 16 range controls, full victim release pause and both
  fighters' recovery. The validator also preserves 2,136 earlier miss-prefix
  ticks and their unreached grades. See [Gorilla evidence](cerebella-gorilla.md).
- Valentine: 36 legally loaded-vial host tag roundtrips and restoration match
  the original owner-resource milestones. This is not a full-stage collision
  comparison. See [vial evidence](valentine-team-vials.md).
- Double: 48 complete 900-tick Moai timelines match the original and restored
  playback, including 480-tick expiration, fresh jab and recovery, 16 funded
  rejection controls and 10,304 preserved earlier prefix ticks. See
  [Moai evidence](double-moai-recovery.md).

Two integrated proposals remain unsuccessful under their stricter panels.
Painwheel still has 20 mirror armor-release timing differences out of 56
positive original timelines; 36 match. Fortune's complete head audit retains
32 initial hidden-state differences and finds 3,200 later mismatch ticks in
the 16 short-recall controls, chiefly head position. All 32 owner outcome
controls succeed and restoration agrees, but these are not raw trace passes.
Their reports are retained in `build/agent-painwheel/armor-c60` and
`build/agent-msfortune/head-cycle-c60`; the dedicated agents must correct and
revalidate them. No fighter's wider acceptance is closed by these milestones.

## Prepared next integration

The next shared build includes three independently checked corrections:
Big Band's sliding-loop clipping order, Squigly's two stored stance counters,
and Painwheel's original tick override between immediate s.HP records.
Big Band's private candidate passes all 48 armor sequences over 14,400 ticks;
Squigly's passes 16 legal tag roundtrips against 13,488 native owner ticks and
32 handoffs; Painwheel's passes all 56 armor and 16 release/block controls,
preserving all 1,080 earlier gameplay replays. Source integration also adds
Squigly reserve counter/flag publication to the original AI frame and direct
shipping-checksum assertions. These additions still need the common build.

Fortune's private follow-up restores the outgoing recall script and enables
the existing immediate-link rescan for her persistent head. All 32 cases now
agree in every measured field after tick zero, with no restored differences.
The 32 initial hidden-state differences remain explicit while the original
creation phase is investigated. The common Fortune correction is pending.

## Sealed C61 and continuing work

C61 is sealed in `build/roster-c61`. Its trace SHA-256 is
`2187c3714e060bcafa69624a72d08db6efdbeec07591018160634d5dc3ddce05`
and playable SHA-256 is
`35a6014d0f6b29577086883491544a6658fb7c7ec1103ed2516241df3d407cee`.
All 118 normalized source files and 88 compiled test/configuration inputs
were checked before sealing 36 executable identities. The source aggregate
is `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`.

All 20,166 frozen combat replays agree over 3,174,528 ticks, including
Filia's 622 cases. Filia's 176 additional checks and all 1,208 shared
regressions over 147,464 ticks also pass. Every non-Filia input, original
dependency, bank, comparator, grade and result row is unchanged from C60
and W57. Equal action misses retain their original grades.

The expanded 74-check run has **58 passes, 16 failures, zero skips**. All 16
failures are in default character suites: every remaining fighter except
Peacock. Their complete output is retained in
`build/roster-c61-tests.json`; none was removed or relabelled. The earlier
focused and selected Windows scopes still pass. Dedicated workers are
checking each default failure against actual original inputs and setup.
Cerebella's first failure has a proven fixture cause: post-reset teleporting
leaves initial facing/camera context inconsistent. Its corrected private
lunge setup passes all 24 legal original controls. Later deflector assertions
remain under review. Painwheel's eight native jab controls establish that
the default fixture's 118-unit contact is a real hit.

C61 additionally passes the new 56-case Painwheel armor panel, 48 Big Band
armor sequences, 24 Gorilla timelines, 36 vial-resource round trips, 16
Squigly charge-resource round trips and 48 full Moai timelines. Fortune's
32 complete head cycles agree in every field after the initial birth row;
all 32 initial rows remain strict reference-phase differences. The native
constructor probe demonstrates an omitted constructor clock in that
fixture, so no speculative birth patch was made. These panels overlap
other coverage and are not added to the frozen combat total. The bound
receipt is `build/roster-c61-validation.json`.

The sealed C62 source contains independently validated fixes for
Eliza's anchor-return phase, Beowulf's retained Hype, Annie's live Star Power
owner fields, Robo's free-head counter/rotation flag and authoritative saved
owner coordinates, and Marie Dust Bunny's shared RNG stream. It also exposes
living reserve children and retained resources to the original AI predicates.
The combined build and its verification are recorded below.

Full regular-tag timing is a separate shared correction. Annie's identical
908-key controls show original handoffs at 307/557 versus C61's 346/591.
The 39 extra outgoing point ticks and 34 fewer returning ticks explain five
extra Star Power drains. Parasoul's dedicated worker is validating an
authored departure/incoming prototype; its private role timings and Annie
gauges now agree, while stricter body/setup comparisons remain open.

Robo's resource-only candidate matches all 24 resource round trips but retains
16 strict post-Ram object-timing differences. Marie's narrow RNG candidate
matches 32 of 40 strict controls; eight HP-tag comparisons retain a stage
context limit. The native resource fixture omitted body separation, leaving
its target 20 pixels from the host position; boxes and attachment phase
otherwise agree. No callback-delay or physics workaround was introduced.
See [Annie](annie-star-team.md), [Robo](robofortune-team-heads.md),
[Marie](marie-bunny-team.md), [Beowulf](beowulf-hype.md) and
[Eliza](eliza-sekhmet-team.md) for the exact scopes and finite remaining
queues. Full acceptance remains open for all 17 fighters.

## Sealed C62 and next corrections

C62 is immutable in `build/roster-c62`: playable SHA-256
`8e69407a9b64ec7064994bafd9e4b002aee155c5053380035f8840df113d1805`,
trace SHA-256
`8bde29dc368e771815293002ba4ad3016a8f2e50ff6be25644c62f8675a88c44`,
and normalized source aggregate
`69d12ce89ec26f895c742621bfef32ff26cffe82a0e8a82b0a365c058559b5c7`.
The archive retains 212 raw source/test/configuration inputs, the relevant
linked project libraries and observer objects, and separate executable pins.

All 19,544 non-Filia combat replays agree over 3,074,736 ticks with no
restoration differences. Every input, original dependency, bank, comparator,
grade and result row is identical to C61. Filia's 622 combat cases and 176
additional checks pass, as do the 1,208 shared regressions. The original
miss and unsupported-action annotations remain unchanged.
The bound receipt is `build/roster-c62-validation.json`.

The 17 focused checks produced 16 passes and one failed new Robo AI
assertion. That assertion compared child names even though the original
Headrone and other object tables have empty names. The separately pinned
follow-up identifies the unique authored head table using its initial 7C
value and requires the exact earned head ordinals. All eight roundtrips
pass with unchanged runtime sources. The failed C62 binary and test output
are retained; the corrected observer is in `build/roster-c62-checks`.
Cerebella's full default suite now passes after declaring starts before
reset and correcting original deflection windows and authored item seeds.
The HUD check also passes; its reserve-ammunition previews use synthetic
textures and do not establish original rendered-pixel parity.

On this common runtime, Beowulf matches all 64 original point Hype controls
and 24 owner-resource roundtrips. Eliza matches all 24 Sekhmet owner/anchor
roundtrips. Robo matches all 24 head-resource roundtrips while retaining
16 strict object-clock differences. Marie's tag panel retains 16 strict
matches and eight stage-context differences; its eight light no-tag controls
match. Eight additional no-tag heavy Bunny contact controls also match,
making 32 strict matches and eight stage-context differences across the
40-case Marie panel. These remain bounded checks, separate from full team
acceptance.

New legal Painwheel controls expose a real gap beyond the frozen survey:
grounded targets must reject the zero-response high Scythe descriptor, while
rising and falling targets can enter the authored capture on the contact
tick. The private correction reuses the existing authored grab controller
and passes all 20 controls, 56 armor sequences, 16 release/block controls
and 1,080 frozen replays. It is prepared for C63. The corrected default test
retains airborne positive captures and explicit grounded negatives. See
[Scythe evidence](painwheel-scythe.md).

Valentine's poison investigation finds native contact writes going
to the inactive actor bank while hurt reactions read a different live bank.
Its private complete default suite and 12 original contact-assignment-bank
controls pass. That correction is integrated in working C63 source and
awaits common replay. Parasoul's authored regular-tag dispatcher remains
private until contact, departure-presentation and three-member safety
checks pass. Neither proposal is part of sealed C62.

## Common finite move inventory

`scripts/roster_move_coverage.py` reuses the detailed Eliza audit for every
remaining fighter. `build/roster-move-coverage62` binds each installed table,
ordered input link, condition, current replay row and earlier residual review
to the sealed C62 binary. The 17 tables contain 2,415 input destinations and
204,592 ordered input links. Identical conditions share 16,951 serialized
predicates within the separate tables; that reuse does not establish source
state, ordinal priority or cancel-window behavior.

The supplied frozen point panel displays 771 destinations on positive trials.
The other 1,644 need evidence joined from additional panels or new controls;
this count does not mean they lack all existing team, intro or recovery
coverage. No destination is marked disabled from its name or its absence in
this point survey, and immediate dispatchers retain an explicit selection
proof requirement. This common inventory is a work queue, not additional
successful-action credit or full character acceptance.

```powershell
python -B scripts/roster_move_coverage.py --build build/roster-c62 --reports build/roster-full62 --out build/roster-move-coverage62-replay
```
