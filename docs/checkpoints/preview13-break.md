# Preview 13 publication and user-requested break

Status: paused after publication, at the user's request.
Release: https://github.com/Anonnie04/skullgirls-rough-cut/releases/tag/v0.1.0-preview.13
Tagged source: `0b149fa610965f6dce73779c460eb33deb1e0242`. The final publication receipt is `preview13.json`.

The Windows local full suite passes 181/181 CTests. Frozen sources, binaries and
logs are under `build/preview13/verified-local/`; earlier failed build and upgrade
attempts are retained. MSVC /bigobj fixes the shared standalone-team build limit.
The upgrade fixture permits only CRLF/LF text conversion and retains both hashes.
Neither is new gameplay implementation. Public Windows/Linux packages have
separate CI checks and identities; final Windows upgrade/data/uninstall checks pass.

The desktop shortcut and PLAY.cmd still use the verified local application in
runtime. It has Preview 13 runtime source, with its own recorded binary hash.

## Resume

1. Preserve this receipt and the separate Dahlia/Peacock and replay checkpoints.
2. Online recorder integration passes the two-round fixture on both depots,
   including rollback, retry, spectators and abandoned rounds. Expand roster/team
   coverage, then finish per-build/data identity and chooser presentation.
3. Resolve Peacock's four close-range barrage discrepancies as one shared
   within-tick contact/hurtbox-order investigation, using the original functions.
4. Implement the original Arcade continue/result handoff. Dahlia's native outro
   and local bomb cleanup are repaired; the original continue screen remains absent.
5. Continue all 26 broad engine/mode/network/platform gates. There are 18 accepted
   bounded milestones, not full remake acceptance.

Counts remain 1,630 active verified + 14 original-inactive + 0 unresolved out of
1,644 residual move destinations. Remaining function count is not established.
New recorder/name-escaping components, repaired host paths, and existing behavior
verified remain separate. No new move destinations are claimed for this pass.
