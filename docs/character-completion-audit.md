# Character completion audit

The residual destination implementation queue is closed: **1,630 active destinations with qualifying evidence, 14 inactive in the supplied original, and zero unresolved destinations out of 1,644**. The fourteen are classified `inactive_original` in the generated ledger, separately from missing implementations. Their bodies match prepared original execution; their original entry prerequisites do not permit the audited gameplay routes. The original executable and move data were not changed.

Implementation accounting is unchanged: **290 historical + 106 newly implemented paths + 1,234 additional existing destinations verified**. This classification update adds **zero implementations and zero legal-entry proofs**. The fourteen prepared-body verifications remain a separate diagnostic count.

The larger installed input inventory covers 17 non-Filia fighters: **2,415 input destinations = 771 previously witnessed + 1,630 residual active verified + 14 original-inactive**. The joined inventory therefore accounts for 2,401 active destinations. This combines bounded evidence from different builds and contexts; it is not 2,401 newly implemented moves or a current-build proof of every incoming link. Filia's separate first-pass evidence is outside that 17-fighter denominator.

## Build and evidence status

The later [remake-completion pass](remake-completion.md) revalidated all 20,166
combat cases and 1,208 shared regressions on its corrected gameplay checkpoint,
with zero unexplained differences after explicit original-fixture reconciliation.
It also passed 164 CTests and 216 bot matches. The receipts below describe the
earlier audit checkpoint; their then-pending common-build replay is historical.
The current Controls integration has a separate validation receipt and does not
inherit those combat/bot results automatically.

- Latest AI/build acceptance: **164/164 CTests, 216/216 bot matches, 224 original API cases, and five original Story startup controls passed**. [Current AI receipt](ai-completion-handoff.md); trace SHA-256 `2f81523370e9ce85a07af3cb24939b78ae77d994f9fc2839651be5743f46ac6b`. This adds no destination implementation credit and does not re-attest the historical wider combat banks.

- Previous combat acceptance pin: **163/163 CTests passed, zero known test failures**, trace SHA-256 `dfeaa9418900c577c7e8249300042f6defb1b5af618dde95623a846a024ef833`.
- That pin also has **160/160 matching combat traces** and **8/8 matching regular-tag follow-ups**, including restored execution. The combat bank covers nine characters and 40 distinct requested destinations; 89 equal original misses retain their grades.
- The complete **20,166-case combat survey**, **1,208 shared regressions**, and complete 17-character default-suite milestone passed on **C64**, trace `2f17c3b1ac4181cc8fd34f89ada0e2f30c7bcd653dde972e4f8c74782db83faf`. Those wider banks have not been established on the latest pin by the acceptance receipts reviewed here.
- CTest's `roster-comparison` and `roster-report-validation` test the comparison/report machinery; they do not replay the full frozen roster bank. Their passing status must not substitute for that replay.
- The destination/accounting guard suite passes **7/7** after this classification change. The classification-only update did not change runtime source; the later AI acceptance above includes a fresh full build.

Evidence: [latest build and integration](linked-test-failures.md), [C64 milestone](roster-first-pass64.md), [original inactive-entry audit](original-inactive-destinations.md), [machine audit](checkpoints/character-completion-audit.json), and [per-destination ledger](../build/destination-completion/progress-ledger.json).

## What remains to fully accept the characters

The remaining work groups into **six shared acceptance workstreams**, rather than another queue of missing move bodies. These are acceptance scopes, not six proven bugs or six fixed-size implementation tasks. Findings from these checks may still require runtime corrections.

| Workstream | Concrete remaining check | Completion evidence |
| --- | --- | --- |
| 1. Common-build revalidation | Replay the 20,166 frozen combat cases and 1,208 shared regressions on the accepted current runtime; bind the added destination evidence to the same runtime. Preserve original miss/control grades. | Current executable/source pins, zero unexplained differences, full original timelines and restored execution. |
| 2. Ordered input routes | Close source-state, link-priority, early/late cancel and resource-boundary coverage. The installed 17-fighter inventory has 204,592 ordered input links and 16,951 distinct serialized conditions; a destination witness does not prove all its incoming links. Group shared predicates and dispatchers, then retain source/ordinal witnesses. | A joined route ledger distinguishing proved, original-inactive and still-unmeasured links. There is no current reconciled count of unproved links; 204,592 is the inventory size, not a missing-code count. |
| 3. Live defense and recovery | Extend legally earned knockdown/OTG, burst, IPS/undizzy, armor, wall/corner recovery and simultaneous-contact sequences through recovery. Keep directly prepared reaction tests separate. | Original full timelines in both facings, positive/negative boundary controls, and rollback across the reaction. Existing movement/parry/recovery passes are retained. |
| 4. Complete teams and retained state | Extend assist entry through contact/whiff, interruption and departure; repeated tags, guard switches, DHCs and KO handoffs across team sizes, retaining objects/resources/health/meter. | Full-stage original comparisons through playable recovery and repeated handoffs. Current resource tests and eight tag follow-ups establish bounded subsets. Marie's standalone Bunny observer is `EXCLUDE_FROM_ALL` and is not a CTest; its wider panel needs an explicit current-build run. |
| 5. Mixed-character interactions | Complete the supported opponent matrix for reflections, asymmetric projectile trades, captures and living helpers across handoffs. Use shared ownership/contact implementations to cover families together. | Original-backed mixed-character timelines and explicit scope for each interaction. The three incidents in the old deferred-matchup list are historical, not three current failing tests. |
| 6. Character presentation | Compare body/attachments, palettes, automatic/held entrances, resource HUD, effects/camera/hitstop and audio timing against the locally supplied original. Include Hype, Star Power, Hunger and ammunition displays. | Matched original captures/timelines and declared device/platform scope. Gameplay traces and synthetic HUD fixtures do not establish complete rendered/audio parity. |

The existing wider acceptance checklist still has **18/18 fighters awaiting full retail-equivalence sign-off**; all 18 have passed the bounded first-pass milestone. This is a verification status, not a count of unimplemented characters. A finite count of additional missing runtime functions is **not established** by the current evidence. It would be inaccurate to label every historical TODO or every unmeasured interaction a missing implementation.

## Stale entries reconciled

- The old front-page **290 verified / 1,354 remaining** has been replaced by the generated current ledger.
- The **19 failing tests** in the previous checkpoint are resolved in the accepted 163-test run, including Hype/head roundtrips, interception counts, team projectiles, charge/landing behavior and ammunition.
- C64's deferred regular-tag integration statement is historical. The current runtime includes the original-backed regular-tag implementation and passing follow-ups; complete team acceptance remains workstream 4.
- Old character notes describing unresolved Blood/Vampire, resource persistence, capture chains or default-suite failures are not carried forward as fresh missing-destination counts. The later ledger and integration reports supersede those bounded claims.
- Five adapter TODO markers remain (Beowulf, Annie, Marie, Black Dahlia and Umbrella). They mix implementation questions with presentation/team verification. They are audit leads, not five confirmed missing functions. For example, the old wall-bounce note describes a missing third-record adjustment that is now present in `main_menu.cpp`; the historical wording cannot be used as a current defect count.

Recommended next shared step: workstream 1, then join its failures and uncovered cases by the shared input, contact and team controllers in workstreams 2–5. Presentation acceptance remains separately measurable. Broader game modes, menus, networking and release packaging are outside this character count.
