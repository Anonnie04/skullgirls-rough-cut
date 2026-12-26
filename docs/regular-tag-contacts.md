# Original regular-tag contact milestone

Private candidate16 extends the sealed candidate11 dispatcher. It passes the
declared two-member contact, whiff, return-contact and event panels. It remains
private while three-member ownership and presentation lifespan are completed.
The shared C63 runtime is unchanged by this work.

The source/binary manifest is
`build/agent-parasoul/regular61/candidate16/manifest.json`. Normalized gameplay
source aggregate is `8b6d3591ae2c7692430e0c86b5c44e690c2ad4358db592553aa7addb4643e71d`;
the diagnostic binary SHA256 is
`41ef5439e98096ac7a4fc3c68095a2385111981665c4d6f01cf97fd6b95887cc`.
The incremental candidate11-to16 proposal is `regular-tag-contact16.patch`
in the same evidence parent, SHA256
`65ac6b833ce6853b4660930f2ce17081726bfa8d2d2ec33f2bf9854ca8294142`.

## Original controls

`scripts/parasoul_tag_contacts.py` runs 20 declared 500-tick controls. Both
player assignments, facings, and Parasoul/Filia starting orders are included.
Close controls start 300 units apart. Whiff controls retain the 1600-unit
spacing and jump inputs from candidate11. Four return controls use declared
opponent movement from ticks 150 through 289, earning a real Filia tag strike
after she returns to the original team slot. Both team slots therefore have
positive Filia point-strike and Parasoul umbrella-child coverage.

The fixture runs the original active-pair body separation each tick, including
its subsequent camera clip. Native point and child contact functions determine
hit, damage, meter, hitstop and incoming scripts. The fixture never installs
a successful contact. The final native bank is
`build/agent-parasoul/regular61/contacts-events-native5/report.json`.
The exact scoped fixture/helper sources used by that bank are preserved in
`candidate16/original-fixture`.

The body observer records local-forward slot9E velocity for every actor. Its
legacy Filia enemy observer converts its existing world recoil to that same
coordinate system. Inclusive native 3A8 timers are represented consistently:
the existing displayed-cursor observer's remaining count is one less, as in
`_Trial.snapshot()['ticks_left']`. These are named representation conversions,
not timer or motion changes.

## Runtime changes

Incoming authored entry descriptors now participate in the existing point
contact resolver. They reuse `point_hit_reaction`, `enter_point_impact`, meter,
damage and hit-spawn handling. No separate damage constants or reaction path
were added. Entry clocks retain their authored pose/record through actual
hitstop, and normal contact counters clear on the authored return to Stand.

Incoming playback uses the actual loaded fighter asset table. The data-only
AI table has the same clocks, but bypasses existing asset-identity-based child,
sound and render dispatch. The staged spawn queue now carries the actual point
owner and translates its world-space A1 to the existing height convention.
The existing attached-child lifecycle also recognizes a live regular entry
as its active action; otherwise the umbrella's authored initial attachment
was removed before its first active record. General cleanup remains intact.

The outgoing playback's visual and sound queues now drain through the normal
`spawn_practice_visuals` and sound dispatch functions with its own slot and
attack instance. That instance is retained and hashed. A diagnostic-only
observer hook captures queues at this existing dispatch boundary.

## Verified results and retained failures

`candidate16-contact-comparison.json` passes all 20 cases, with 28,200 actor
observations for each of move, pose, role, meter, position, velocity, life,
stop, stun and contact counters. It also compares 22,672 supported record/timer
observations. No case accidentally enters a capture. These incoming descriptors
are ordinary strikes; the panel does not certify a new capture implementation.
All 10,000 rows and final shipping checksums reproduce after divergent
prediction and restoration.

All 240 authored emitter events match by actor, tick and within-actor event
order: 180 sounds, 40 child spawns and 20 shared effects. This proves delivery
through the existing dispatch boundary; audible mix and final pixels remain
separate presentation checks. In particular, actual outgoing bike-child
lifespan remains to be compared rather than inferred from its queued spawn.

The first combined event reference sampled shared effect6B after each base
frame before visiting a sound variant. That falsely reversed two same-tick
events. The original function loops through sounds at0049B283, then reads6B
at0049B650 after all frame/variant processing. The corrected fixture samples
thereafter. Its older bank and failed `contacts16-comparison.json` remain
preserved. The corrected successful result has a separate filename.

`candidate16-clocks-comparison.json` also retains every candidate11 body/clock
comparison and all 4808 independent Annie role/gauge/manager observations.
Guard counter, DHC, KO, snapback and the later C63 focused fixes have not been
edited. Full integration still requires those common-build regressions.

## Saved verification

```powershell
python tests/parasoul_tag_contacts_test.py --reference build/agent-parasoul/regular61/contacts-events-native5/report.json --host build/agent-parasoul/regular61/contacts16.tsv --restored build/agent-parasoul/regular61/contacts16-restored.tsv --binary build/agent-parasoul/regular61/candidate16/regular-tag-contact16.exe --manifest build/agent-parasoul/regular61/candidate16/manifest.json --out build/agent-parasoul/regular61/contact-FRESH.json
```

The verifier exits0 and prints `matched`. The binary takes `runtime/data02`,
optionally followed by `restored`, for the contact panel. Its `clocks`,
`clocks-restored` and `annie` modes retain the independent earlier controls.
Original generation uses a fresh output directory with
`python -B scripts/parasoul_tag_contacts.py --out PATH`.

## Open three-member invariant

Candidate16 retains one departure. A subsequent tag would replace that heap;
two-member timing success alone does not prove that a still-live departure
cannot be lost. The next private model retains one heap per absolute team
slot, and will remove only the selected incoming slot. Legal three-member
repeated requests must verify selection, all three actor clocks and rollback
before a default-dispatch proposal. No synthetic tag lock is substituted.
