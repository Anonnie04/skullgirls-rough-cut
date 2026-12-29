# CPU implementation acceptance

The resumed work is complete. The full rebuild succeeded, **216/216 bot matches**
and **164/164 CTests** passed, including online netplay. Original-executable checks
passed **224/224 API cases** and **5/5 Story startup fixtures across 14 fighter
slots**, with zero startup differences. No command sessions remain running.

The matrix covers all 18 fighters, six difficulties and both initial orientations:
108 solo fights and 108 three-member-team fights. It completed **1,643,077 gameplay
ticks**, with **19,440 checked rollback replay ticks**; 184 fights ended by knockout
and 32 by the original round timeout. Script diagnostics, runtime failures,
non-finite state, replay differences and missing match completion are test failures.

## Separate implementation accounting

| Scope | Count |
| --- | --- |
| New engine API entries in this resumption | **0** |
| New local script-patch families in this resumption | **5** |
| Existing test fixtures corrected in this resumption | **1**, Story startup assertion timing |
| Earlier API additions rebuilt and verified | **3**: `getNextInput`, queued-input `button`, queued-input `direction` |
| Existing API paths repaired or native-verified in the bot pass | **4**: hit descriptors, last contact, children, shared RNG |
| Original character decision modules reused and exercised | **18** |
| Total local script-patch families after this resumption | **30**: 25 earlier + 5 this resumption |
| New move-destination implementation credit | **0** |

The [repair report](ai-script-repairs.md) explains the four shared script faults
behind the six failures in the first resumed discovery run. The Story fixture
now checks starting resources before the same 60 live CPU ticks. Its original
startup-function comparison separately confirms the expected values.

Installed archives are unchanged. Peacock's earlier repairs for unwritten
follow-ups intentionally reuse its existing authored actions; these local policy
choices are not claimed as recovered retail combo logic. The destination ledger
remains 1,630 active verified + 14 original-inactive + 0 unresolved, with its prior
290 historical / 106 newly implemented / 1,234 existing verified accounting.

## Accepted receipts and pins

Machine receipt: [ai-completion.json](checkpoints/ai-completion.json). It contains
source, archive, binary and log hashes, all 216 unique result rows, and the exact
implementation/verification accounting. Binaries are copied into
`build/ai-completion/accepted-build`.

- CPU matrix executable: `8a91597f2e76c005299b1fac282c323052e15482546afbb3b7a897bca8fd0169`.
- Trace executable: `2f81523370e9ce85a07af3cb24939b78ae77d994f9fc2839651be5743f46ac6b`.
- Main application: `04a67b8dc193a98f75d0e4e570a023ad54b72756214bf5a39791c656044ff317`.
- Full rebuild: `build/ai-completion/build-all-resumed-2.log`.
- Full CTest: `build/ai-completion/full-ctest-resumed-2.log`.
- Complete matrix: `build/ai-completion/roster-full-resumed-2.log`, with hashed
  manifest and six raw shard logs. All 36 Sleepwalk rows matched the serial run.
- API/native proof: `build/ai-completion/original-api-contract.json`.
- Story native proof: `build/ai-completion/story-starts-native-resumed-2.json`.
- Original startup rows: `build/ai-completion/story-starts-selected.log`.

The first resumed discovery receipts remain diagnostic history: 216 cases with
six failures, and 163/164 CTests. The old pause checkpoint and pending instructions
are superseded by this acceptance and `build/ai-completion/current-checkpoint.json`.
The interrupted broad Story audit is not acceptance evidence; the completed
native comparison covers the five affected fixtures explicitly.

## Reproduction and limits

Build with `build/ai-completion/build-all.cmd` and `build.cmd`; these initialize
the VS2022 x64 toolchain and use `build/roster-current-release`. Run the full
CTest suite there. `scripts/run_cpu_roster.py --jobs 6 --log <new-log>` runs the
216 independent cases and records their binary/receipt manifest. The default
`cpu-roster` CTest still runs its separate 18-fight smoke check.

`scripts/ai_completion_report.py` requires a complete successful matrix log,
full CTest log and five-fixture native startup report before writing acceptance.
No broader frozen combat bank was rerun or re-credited during this AI pass.
Finite host fights do not establish exhaustive gameplay coverage, full-match
retail equivalence, BossMarie completion, or cross-platform release acceptance.
No commits or reverts were made.
