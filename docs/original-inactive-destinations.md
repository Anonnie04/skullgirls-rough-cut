# Inactive destinations in the supplied original

The remaining **14 bodies are already implemented and match the supplied original in prepared tests**. This audit found no legal positive entry route for them in the shipped tables and reviewed engine entry paths. Their blockers are in the original prerequisites; no missing host implementation was identified.

**Entry-audit resumption: 0 new implementations, 14 existing bodies reverified, 0 additional legal-entry proofs.** At the user's request, the fourteen are now classified **`inactive_original`**, separately from missing implementations. The residual inventory is **1,630 active verified + 14 original-inactive + 0 unresolved = 1,644 accounted for**. Qualifying gameplay accounting remains **290 historical + 106 new paths + 1,234 existing verified**; this classification adds no implementation or legal-entry credit. See the [current character completion audit](character-completion-audit.md) for wider acceptance work.

## Six shared blockers

| Group | Destinations | Original entry result |
| --- | --- | --- |
| Double-jump allowance | Parasoul66, Painwheel68, Eliza69, Beowulf69, Annie68 | Every incoming link requires `7C > 0`. The default is zero; all root writers restore zero or subtract one. No asynchronous owner writer supplies an allowance. |
| Parasoul rapid-fire chain | Parasoul206–208 | The 202–208 component has no incoming link or successor from outside itself. |
| Marie turnaround taunt | Marie218 | The 216–218 component has no incoming link or successor from outside itself. |
| Painwheel enable flag | Painwheel233,535 | Direct entries require bit17, whose only root writers clear it. The indirect route is `535 → 538…542 → 537 → 536 → 233`. DHC4 alone supplies selector `A9=4`; Alpha Counter and DHC1–3 overwrite A9 with −1/1/2/3 before entering the shared controller. |
| Eliza chained lunge flag | Eliza241,242 | Entries require bit29. Move212 copies bit28 into29 and clears28; no producer sets28. Move242 also clears29. |
| Annie forced new chain | Annie130 | Both incoming links come from128 and require `AC=1`. Record zero of128 clears AC before the next follow-up scan; no later writer in128 or asynchronous owner writer restores it. |

## What was checked

[The reproducible entry audit](../scripts/roster_destination_entry_proof.py) freshly exports all eighteen fighter tables and runs original `0048C260` assignments and `0048CE00` comparisons. Its [report](../build/destination-completion/final-entry-proof/report.json) contains 77 native probe records, five additional DHC dispatcher controls, exact source paths, table hashes, and complete excerpts of the reviewed engine functions. Injected positive controls prove gate behavior only; they are not legal gameplay routes.

The audit covers whole-word flag writes, numeric aliases of the first flag word, child/owner/spawner relations, and cross-character hit-recipient scripts. Peacock item hit scripts set flag29 on the attacking item through `last_contact`, not on Eliza; original execution confirms this. The numeric last-contact writes likewise belong to the attacking Dahlia/Umbrella entities. These are not prerequisite producers on the target fighter.

Original `00491BC0` restores definition defaults; `00491C30` and `00496C30` clear flags. The direct callers of `004919F0` set bits31 and25, while `00499050` sets training bits20/21 or preserves an existing bank. The direct move-entry callers are `004977B0` (fixed Throw_Stun) and `00499980` (selected links and authored successors). The executable contains no absolute pointers to `0049CDF0` or `004919F0`. This is a source- and data-bounded audit, not a claim about modified data, arbitrary memory editing, or injected save states.

An earlier audit incorrectly treated slot50 hash writes as named-move requests. Slot50 is a rendering texture override (`004A1CF0`). That claim has been removed; entry analysis uses the native move-entry functions and actual transition graph.

## Current-body verification

Final accepted trace executable: `linked-final-build/filia-trace.exe`, SHA-256 `dfeaa9418900c577c7e8249300042f6defb1b5af618dde95623a846a024ef833`. Supplied original executable SHA-256: `c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

- [Point-body comparisons](../build/destination-completion/final-inactive-bodies/report.json): all 13 bodies match for 180 frames in both facings, **26/26 cases**, including restored replay. Entry is explicitly prepared before record zero.
- [Painwheel DHC4 comparisons](../build/destination-completion/final-inactive-dhc/report.json): **4/4 cases match**, both sides and facings, with original command selection, declared-viewport leap, super startup, meter debit, and rollback. Bit17 is explicitly injected.
- [Gameplay ledger](../build/destination-completion/progress-ledger.json) classifies the fourteen as `inactive_original`, retaining their absence of qualifying legal-entry evidence and attaching the blocker and body reports. They no longer appear in the unresolved/missing queue.

No runtime or authored move data changed in this resumption. The prior full build remains accepted at **163/163 tests**, with 160 matching combat traces and eight matching tag/rollback cases; see the [integration report](linked-test-failures.md). Making these fourteen branches normally playable would require a deliberate behavior change to the supplied original.
