# Robo-Fortune Headrone team round trip

This milestone earns one or three Headrone children with real crouching HK inputs, tags to Filia, tags back to Robo-Fortune, then requests Headrone Ram with down, down-back, back plus LK. It covers both player slots, both physical facings, mirrors and Filia. Eight zero-head controls use the same team and Ram requests. No head count, ordinal, successful command or target reaction is assigned by the fixture.

The original actors stay alive across the two calls to the existing `team_native_handoff.regular_tag` helper. Installed child records and the existing original child collision path run throughout. Native witnesses retain each head's actual owner pointer, the free-head counter, child move and contact. All 24 settled inputs finish their input windows and recover to Stand: **16 confirmed spending paths and eight zero-head controls over 48,592 ticks**. The successful inputs each land the original 850-damage Ram. Zero-head controls create no head or contact.

The zero-head inputs settle for 100 idle ticks before their first tag, as in the established neutral resource/team fixture. The earlier four-idle controls stop in the original stage prefix and remain raw reference stops in `build/agent-robo-team/original61` and `original61-isolated`. They are not relabelled as successful tag controls. A long-lived fast Unicorn instance also failed after 14 complete funded inputs; that partial report is preserved. The final bank starts a fresh x86 process per input and remeasures all 24 inputs, including the funded ones.

## Persistence difference

C61 loses the free-head counter when it recreates the returning fighter. In the one-head path, tick 678 changes hosted slot `0x6A` from three to four even though child 2 remains live. The original retains three. The old saved offscreen owner had the correct value immediately before return.

Restoring that counter alone is insufficient. The returning playback also clears owner flag 23. The head's authored move script compares that flag with its local mirror, subtracts one from ordinal `0x7C` on a change, and copies the new flag. That rotation is correct for a later summon; a tag must not introduce a false summon. In the counter-only candidate, the retained head changes ordinal three to two and rejects the requested Ram despite owner command `0x68 = 2`.

The native ordinal controls record `[3]`, `[2, 3]` and `[1, 2, 3]` after one, two and three legal summons. Both original handoffs retain those ordinals. A hosted no-tag control keeps ordinal three and accepts Ram. The isolated spawn initializer followed by its move script also retains three. These observations distinguish the return-tag reset from birth ordering.

The first patch hunk restores **only saved `0x6A` and flag 23 while a live Robo-Fortune child 2 exists**. It reuses the current saved-owner mechanism and all authored command, selection and spending records. The patch does not assign a head ordinal or reconstruct an object.

The three-head comparison then exposed a separate context error. After selecting a real saved reserve owner, `advance_practice_effects` overwrote that parent's A0/A1 with the child's own position minus its spawn offset. The hovering script chased that self-relative target with constant velocity. On tick 860 one head reached Y −1,498.63 and ordinary cleanup removed it on 861 after it crossed −1,500. The second hunk limits this fallback to `!on_screen && !reserve`, retaining a real owner context when one exists. The authored scripts and cleanup remain active. Both hunks are supplied separately in `build/agent-robo-team/head-owner-c62.patch`; shared C61 runtime source remains unchanged by this work.

## Evidence and remaining timing difference

The private builds copy and verify all 118 normalized C61 source hashes from `build/roster-source61.json`, aggregate `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`. Their manifests separately pin raw copied source bytes, observer and fixture bytes, every copied support object and library, and the resulting executable. No shared build is invoked. The original exporter remains `f56f9c76`.

The unchanged baseline observer is `38cd64ba`; the final resource candidate and regression observer is `e18e801bd9263ce916030abb5df137d8ff2332c44ce2041eeff88fb973e5699f`. Complete source/input hashes and commands are in the respective `build/agent-robo-team/private61/manifest.json` and `private61g/manifest.json`. The final original bank is `build/agent-robo-team/original61-settled/report.json`.

The counter-and-flag candidate reproduces the native one-head command phases: Ram activation 14 on tick 1051, preparation 15 on 1070 and loop 16 on 1082. Free-slot spending also occurs on the original tick 1051. The strict live-object comparison still exposes a later contact/lifetime difference. In the first left-facing mirror case, the original hits on 1136, enters destruction branch 3 on 1137 and removes the head on 1140. The host reaches destruction on 1135 and removes the head on 1138. That difference remains a difference in the comparator; resource agreement does not convert it into a full object-timing pass.

The combined candidate matches **all 24 resource round trips**, including the exact free-counter timeline, all retained heads before spending, loaded/returned/final head counts, actual Ram entry and complete recovery. The report covers 48,592 ordinary ticks and 43,248 restored ticks with zero checksum differences. The unchanged baseline has 16 differing resource paths and eight agreeing controls. The counter-and-flag-only candidate retains the earlier three-head drift failure; its separate report remains intact.

The strict combined summary still retains **16 object-timing differences and eight matches**, because the live-object removal after Ram contact can occur earlier than the original. This is not a complete object trajectory or full-stage sign-off. Generic regular-tag role and position publication is being audited separately; no object cleanup is bypassed to make this resource panel pass.

The standalone C++ `--roundtrip` mode passes eight paths across both slots and facings, including the earned counter and rotation flag before and after complete tags, one-head spending, final recovery and checksum equality after restoring before tag-out. These are 16,688 ordinary and 14,416 restored ticks and overlap the independent panel. Its three-head assertion fails on the counter-and-flag-only candidate and passes with the owner-context correction. The Python comparator reports the resource round trip separately while preserving every stricter live-object difference and a nonzero exit for those differences. Seven offline regressions pass; they check complete assignments, recovery, preserved bench resources, original owner pointers, actual Ram command/contact evidence, complete host output, and preservation of the strict object-clock grade when resource milestones agree.

## Finite destination audit

`scripts/robofortune_acceptance_audit.py` lists all **142 installed input destinations and 9,315 incoming input links**, retaining each source name and input ordinal. In the evidence supplied to this audit, seven destinations have actual native selections from the team panel, six have selections from the pinned Circuit Breaker panel, 41 are displayed in agreeing historical W53 combat traces, and 88 lack a selection or display witness in those supplied panels. A historical displayed move does not prove an incoming link or attest a current host binary.

The 88 include internal movement and kara dispatchers as well as legal conditional work: Headrone Airstrike/Salvo and assist variants 170–174, recharge routes 203–208, the second tag, assist selectors, Alpha Counter, DHC entries and entrance choices. Missing observations do not prove these routes disabled or illegal; no destination is discarded on that assumption. Other existing roster panels may cover some of them and must be joined with their actual provenance. The complete names, sources and current grades are in `build/agent-robo-team/destination-audit61.json`.

Full acceptance remains open. This resource round trip does not establish every head command, head contact trajectory, Circuit Breaker interruption or explosion during team transitions, all assist loadouts, DHC/Alpha Counter/KO handoffs, original CPU bench predicates, rendered child equality or complete presentation. The existing Circuit Breaker 128-input panel and historical 1,096-input combat survey retain their separate scope.

```powershell
python -B scripts/robofortune_team_heads_bank.py --out build/agent-robo-team/original-replay --jobs 2
python -B scripts/robofortune_team_heads_compare.py --reference build/agent-robo-team/original61-settled/report.json --host build/agent-robo-team/private61g/observer.exe --host-manifest build/agent-robo-team/private61g/manifest.json --out build/agent-robo-team/candidate-replay
python -B scripts/robofortune_team_heads_compare.py --reference build/agent-robo-team/original61-settled/report.json --host build/agent-robo-team/private61g/observer.exe --host-manifest build/agent-robo-team/private61g/manifest.json --out build/agent-robo-team/candidate-replay --verify-only
build/agent-robo-team/private61g/observer.exe runtime/data02 --roundtrip
python -B tests/robofortune_team_heads_test.py
python -B scripts/robofortune_acceptance_audit.py --team build/agent-robo-team/original61-settled/report.json --out build/agent-robo-team/destination-replay.json
```

The separate fresh-input beam control in `build/agent-robo-team/beam162-original.json` and `beam162-host61b.log` confirms the original and hosted QCF+LP result at positions 700/1000, floor 64 and arena width 1700: one 650-damage hit on tick 24 in either facing, ending at 14,850 victim life. It supports retaining the default combat test's damage assertion while its broader fixture setup is investigated.
