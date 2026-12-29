# CPU resumption: shared repairs and accounting

The first complete resumed discovery run reached all 216 cases and found six
failing cases. They reduce to four script faults. The full CTest run separately
passed 163/164 tests; its failure was a Story fixture checking initial resources
after live combat. Logs are retained under `build/ai-completion` as
`roster-full-resumed-1.log` and `full-ctest-resumed-1.log`.

This resumption adds **five local script-patch families** and corrects **one
existing test fixture**. It adds **zero engine API implementations and zero
move-destination implementations**. The earlier bot pass added three API entries
and 25 script-patch families; the current source therefore has 30 patch families.
All 18 character decision modules remain reused original code.

| Shared fault | Original source and correction |
| --- | --- |
| Projectile search | Original `LuaLib.getClosestProjectile` starts with a 4,000-unit cutoff but computes velocity even when no child has qualified. The repair preserves that cutoff and returns nil when nothing qualifies. The same routine declares an enemy loop variable but repeatedly scans the point; the second repair uses each actual enemy's children. The underlying native root-owner filtering is separately checked against `00536140`. |
| Dahlia debug label | Original `NextBullet` can produce a code absent from `magazineShotTypeToString`. The nil table element disappears from the formatting arguments and aborts the coroutine. Converting the lookup with `tostring` makes the label safe without altering attack choices or ammunition. |
| Fortune air-throw follow-up | `airthrowfollowup` is defined before the local `groundchainfollowups` declaration, so its call resolves to a missing global. A forward declaration binds it to the already authored local routine. |
| Valentine Nightmare enders | Both `JHP_AirDash` and `JHK_AirDash` append to an undeclared pool and never run it. A local pool now selects the existing Alpha Blade/Flatline choices using their original weights and meter condition. |
| Story startup fixture | Original `0058A190` initializes current/recoverable life, meter and increased maximum life before combat. The test's startup log already had the expected values; a later assertion incorrectly required unchanged health after 60 CPU ticks. Setup assertions now run at startup, followed by the same 60 live ticks. No runtime health logic was changed for this failure. |

Original Lua references are the locally extracted `output/ai-audit/AI/LuaLib.lua`
and `ArcadeMode/{BlackDahlia,MsFortune,Valentine}.lua`. The native startup excerpt
is retained at `build/ai-completion/0058a190.cpp`. The installed archives are
unchanged; exact source replacements live in `src/original_ai_patches.hpp`.

The added regressions exercise empty and out-of-range projectile searches,
nearest children belonging to a reserve, both facing/velocity conventions, and
Dahlia decisions with an unmapped debug label. Asset-backed guards require all
30 patch families to match the installed scripts.

The final matrix uses six independent processes with the same 216 case keys,
per-case seeds, round completion requirements and rollback checks. All 36
Sleepwalk result rows matched the preceding serial run exactly. The runner
checks each shard's exit status, complete summary, unique case keys and unchanged
executable hash; the acceptance report additionally requires the complete
18-character × six-difficulty × two-orientation set. Raw shard receipts are
retained and hashed. The default 18-fight CTest remains unchanged.

See the [current acceptance handoff](ai-completion-handoff.md) for completed
validation and exact binary pins. Finite host fights do not establish exhaustive
gameplay coverage or full-match retail equivalence.
