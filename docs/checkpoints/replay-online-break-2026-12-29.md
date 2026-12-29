# User-requested break — 29 December 2026

Paused at the user's request at approximately 11:55 UTC. No build/test/compiler
processes were found running when the break began. No further tests were started.

## Accepted checkpoint

Branch `codex/completion-quick-wins`, HEAD `d1d27bb`.
See `docs/replay-ui.md` and `docs/checkpoints/replay-ui-development.json`.
The accepted Windows checkpoint passed 178/178 CTests, 216 roster replay rounds
across both depots (1,513,964 recorded frames), and 11,717 native component cases.
These are replay rounds, not a new 216-match bot gameplay acceptance run.
Eighteen bounded milestones are accepted; all 26 broad gates remain open.
Preview 12 downloads are unchanged by this later development work.

## Uncommitted work to preserve

- New `ReplayTimeline` and unit test: rollback restores the recording cursor,
  replaces predicted inputs, and publishes completed rounds only after confirmation.
- Online recorder/session wiring in `main_menu.cpp`, `replay_recording.inc`, and
  `netplay_menu.inc`; effective voice choices are applied before intro recording.
- New online replay integration fixture and CMake targets.
- Replay player-name escaping (`#` to byte 7 on write, reversed on read), recovered
  from the original writer/chooser and `0057ACE0`; new native comparison script.

These additions are separate from existing offline replay code being reverified.
No additional move destinations or complete original function bodies are claimed.

## Development evidence only

- `build/remake-replay-online/timeline-unit-1.log`: timeline unit checks passed.
- `build/remake-replay-online/candidate1/data02-online.log`: two online rounds,
  573 transport frames, 368 recorded frames, peer rollbacks 29/33; both peers'
  confirmed files and offline playback match the baseline.
- `build/remake-replay-online/name-candidate1/native-names.log`: 604 native name
  comparisons, zero mismatches.
- `build/remake-replay-online/build-online-2.log` reaches the final `[7/7]` link
  step. The prior command session is already closed; its exit status was not
  recovered at the break. Expanded save-failure/retry, spectator and abandoned
  match checks have been compiled but have not yet been executed.

Do not treat candidate 1 results as acceptance for the subsequently expanded
fixture. Do not overwrite any previous candidate or frozen receipt.

## Resume

1. Verify the focused build result and copy binaries into a new candidate directory.
2. Run the expanded online fixture and offline replay regressions on both depots.
3. Expand online replay coverage across the roster and team sizes, grouping any
   shared failures and consulting original functions for blockers.
4. Finish replay build/data compatibility identification and chooser presentation.
   Those changes were planned but are not implemented yet.
5. Run the appropriate full build/tests, freeze a new receipt, update the ledger,
   and commit only with explicit separation of new work and existing verification.

The original executable remains the local reference. Linux asset-backed checks,
hardware and broader presentation/gameplay acceptance remain outstanding.
