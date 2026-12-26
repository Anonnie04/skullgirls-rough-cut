# Valentine default-suite acceptance

The complete default suite passes in the private optimized candidate at `build/agent-valentine/default61/valentine-final.exe`. This candidate uses the exact C61 runtime and linked libraries copied from `build/annie-acceptance/source61`, with the fixture correction and active-reaction assignment patch described below. It is a C61-based candidate, not the unchanged C61 binary. The sealed C61 binary's initial failure, `Combat damages Parasoul: 119`, remains in `build/agent-valentine/default-c61.log`.

All 118 normalized runtime source hashes matched `build/roster-source61.json` before modification; its aggregate is `4b4240ed2355eb5654e7e457e4747e23c9cc0516b2c01b7988bc9b881840816c`. `pins-original.json` preserves the original raw source, test and library hashes. `pins-final.json` and `handoff.json` pin the candidate, reports, scripts and executable. The `/O2 /Ob2` compiler response and logs are `final.rsp`, `final-build.log` and `final-suite.log`; the complete default exited zero. The two exact patches were reviewed and added to the working source for C63. The common rebuild and frozen replay are separate integration checks.

The fixture had reset fighters at the default positions and then teleported their current positions, leaving the initial camera, facing and body context at the old positions. The correction declares `practice_starts` before reset and restores that configuration afterward. It retains the existing 120-unit combat, 100-unit surgical/counter, 150-unit poison and 180-unit chain gaps. Poison tests also explicitly choose Normal life, because the empty training configuration refills health and hides sustained poison damage. Every damage, capture, release, recovery, rollback and presentation assertion remains present.

The poison checks then exposed a runtime error. The original has one live actor variable bank. During a host hit reaction, `effect_parent_state` correctly reads `reaction_playback->state`, but the last-contact callback wrote the dormant ordinary character adapter. The next reaction update copied its stale state over those writes, causing the status controller to expire. `contact-active-bank.patch` makes `commit_native_contact_writes` select the active reaction bank before the existing blockbuster and ordinary banks. It reuses the original evaluator assignments and the existing state-transfer path.

The AED boundary assertion also needed correction. A vial command immediately grants 2.5 meter and rescans the command. Original legal controls select AED 250 at initial meter 497.5, 499.75 and 500; initial 497 selects vial 184 or 185. The old 499.75 assertion expected a vial. The suite now expects AED at that boundary and adds the 497 negative control, including the exact 499.5 resulting meter. The existing offensive damage, revival health and recovery assertions are unchanged.

| Evidence | Result and scope |
| --- | --- |
| Complete private default | All checks pass, including 52 combat move/facing cases, four prepared surgical captures, six poison statuses, eight prepared counters, both nine-hit chains, revival, teams, rollback and takeoff. Surgical damage remains exactly 1,200/5,000; revived life remains 4,766; offensive AED damage remains 4,500. |
| Legal jab controls | Eight original/host controls match over 1,040 ticks across both slots and facings. At the unchanged 120 gap the original jab hits for 200 at tick 10 and recovers to Stand. Four 1,300-gap controls miss and recover. These compare against the sealed C61 trace, independently of the private default fixture. |
| Original contact assignment | Twelve prepared original evaluator controls, 60 observations: last-contact writes to marker `0x4f`, Type B undizzy `0x26` and Type C delay `0x8d` persist through active hurt updates. The original evaluator also clears marker and delay on the same actor. These establish variable-bank semantics and earn no legal-hit credit. |
| Original AED prefix | 32 legal controls, 352 original ticks, covering both chords, slots, facings and four meter boundaries. This is original prefix-selection evidence, without a host recovery comparison. |
| New legal IzunaDrop controls | Four remain unsupported at tick 31, capture in `IzunaDrop_GrabAttempt`. The prepared C++ capture assertions pass but do not close these original controls. |
| New legal Operation controls | Four remain different: the first victim-height difference is tick 147 (`1028.9998779296875` versus `1029`), followed by the original runner's unsupported child 53 boundary at tick 324 in move 245. The last partial original damage is 1,000; it is not final damage evidence. |

The scoped scripts hash their own dependencies. No global `original_*.py` helper or frozen vial reference was changed. Native controls and host traces are preserved under `build/agent-valentine/default61/{controls-final,contact-bank-native,aed-boundary-original}`; compressed originals are in `build/agent-valentine/default-original`. The mixed medical report intentionally exits nonzero and retains all eight open results. Its zero restored-replay differences do not convert them into passes.

```powershell
build/agent-valentine/default61/valentine-final.exe runtime/data02
python -B scripts/valentine_default_controls.py --build build/roster-c61 --out build/agent-valentine/default61/controls-final --cache build/agent-valentine/default-original --verify-only
python -B scripts/valentine_contact_bank_controls.py --build build/roster-c61 --out build/agent-valentine/default61/contact-bank-repeat
python -B scripts/valentine_aed_boundary.py --build build/roster-c61 --out build/agent-valentine/default61/aed-boundary-original --cache build/agent-valentine/default-original --verify-only
```

The default-suite pass is one milestone. The remaining finite queue is:

| Work item | Completion evidence still required |
| --- | --- |
| Mixed surgical controls | Complete the four native IzunaDrop capture callbacks and four Operation continuations, resolve the measured height difference, and compare full damage, release and recovery. Keep each original stop visible until implemented. |
| Live poison | Legal loaded syringe and counter contacts for each type/level, including guard, armor, assist and DHC interruption; independently compare application, duration, expiration, consumption and recovery. The prepared default and actor-bank controls do not satisfy this item. |
| Revival | Full legal KO to AED to revived fighter to recovered tag scenes in both player slots and reserve orderings, including failure and interruption cases. Preserve exact 4,766 health, meter and target ordering assertions. |
| Countervenom | Independently compare live point, assist, projectile and whiff cases through full dummy visibility, status, release and recovery timelines; extend to legal team interruptions. Existing prepared checks retain 43 visible/20 hidden dummy frames. |
| Team resources and stage | The previous 36 native regular-tag vial round trips remain frozen and pass C61. Still compare assist/DHC resource boundaries and the complete six-actor stage timeline, collision, ownership and presentation. See [loaded-vial tag controls](valentine-team-vials.md). |
| Residual move inventory | Classify the existing 77 `inspect` destinations and nine evidence gaps in `build/roster-first53/review/valentine/queue.jsonl` by actual source, ordinal, entry window and final recovery. The 77 comprise team 19, movement 18, command 13, knockdown recovery 12, defense 10, intro three and infinite protection two; they are unclassified destinations, not 77 demonstrated bugs. |
| Presentation | Synchronized original stage, HUD, sprite attachment and audio evidence, with actual asset/rendered output. The default suite and optional preview alone do not establish full presentation parity. |

The 1,168 frozen Valentine cases are queued for the common C63 replay after integration. No post-patch frozen-panel result is claimed by this private default-suite report.
