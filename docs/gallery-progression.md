# Completion records and the Gallery foundation

Status: accepted bounded Windows checkpoint (Q15). Gallery's screen remains unavailable.
This checkpoint does not close the Gallery flow, Replay Theater or a broad gate.

Story, Arcade and Survival now share a completion writer and a host-owned
`rough-cut-progress.ini` beside the settings file. A marked victory persists
before the ending or credits. Failed writes retain pending progress in memory,
report the failure on returning to the main menu and retry on subsequent mode
transitions. The original game's saves are not read or modified.

## Original reachability

The route parser reads the installed spelling `ProgessionUnlock`. The original
`005980B0` reads the current node through `004B19E0`, checks result 1 or 4,
then writes records through `0045DA50`. Submodes 1 and 8 also have a conditional
session-inhibition query (`0053ABC0` with `DAT_00C5EA56`); that gate is preserved
in the recovered component. Its exact external-session meaning is not claimed.

The record branches are ordered:

1. A marker equal to `Story` plus the route's `CharName` writes that key as `C`.
2. `StoryTroll` writes `StoryTroll = C`.
3. A marker equal to `CharName` writes `Arcade` plus every non-null player-team
   member's original identifier, for up to three members.

Unmarked fights, losses and draws do not award completion. Arcade's
`Default.stm` and Survival's `SurvivalMain.stm` both mark their boss encounter
with `Default`, matching their `CharName`; both award Arcade records. A Story
route credits its protagonist, including routes that temporarily use another
playable actor. Merely launching credits or skipping narrative cannot award it.

The host calls the writer after a final round settles, with an idempotent retry
before advancing a winning encounter. The rollback replay path is excluded
from persistence. No existing move implementation is replaced by this writer.

## Gallery parsing and unlocks

`00622440` reads `tags.ini`; main categories finalize on `SubTags`, auxiliary
tags on `Tag`. `006230C0` reads the catalog and finalizes an entry on a nonempty
`Type`, rather than on `Name`. Native `0051E0E0` and `00469BB0` handle comments,
whitespace and signed-negative bytes. Unknown metadata stays ignored, as in
the original. `00625540` admits only registered tags.

The installed catalog has **1,111 items: 930 textures and 181 cutscenes**, with
**36 categories and 45 registered tags**. Image and thumbnail `Path` values
receive `ui_artgallery/Assets/`; `RawPath` is already qualified. `CSPath`
receives `arcade/story/`; the future archive adapter must add `core/` when
reading that entry. It must not pass a cutscene to the texture loader.

`006230C0` reads `GalleryTroll = C` to bypass criteria. Otherwise it counts
`Story` and `Arcade` completions for the first fourteen character definitions.
`0044EBF0` builds that vector from `characters/_char_foits.txt`, filtering the
FOIT playable bit. The installed first fourteen end with Robo-Fortune; Annie,
Umbrella, Black Dahlia and Marie follow them. The original `AllStory` and
`AllArcade` thresholds stay fourteen. Individual newer-character criteria still
read their own records. An unsatisfied aggregate also retains the original
literal-record fallback. Only the exact value `C` counts.

With no records, **64 items are unlocked**. All eighteen Story and Arcade
records leave four Troll-gated items locked. This is an original catalog result,
not evidence that the Gallery screen is implemented.

The original viewed-state reader accepts eight 128-character pages, covering
only 1,024 catalog items. The last 87 therefore remain new in the native reader.
This behavior is retained in the comparison. A local extension for all installed
entries, its writer and its UI consumers remain pending and must be recorded
separately from original parity.

## Implementation accounting

New work is **three recovered components**: completion-record decisions,
Gallery tag parsing and Gallery catalog/unlock/viewed-state reading. Counts and
criteria are parts of the catalog component. Host-owned transactional storage
and its Story/Arcade/Survival adapters are new infrastructure. There are **zero
new complete native function bodies, zero new move destinations and zero newly
reachable menu flows** in this checkpoint.

Existing Story traversal, encounter setup, round settlement, Arcade/Survival
advancement and credits are verified separately. The all-roster completion
check supplies settled wins to the real consumer; it is not eighteen new full
boss fights. The live Filia boss KO and the prior 216-bot matrix remain distinct
evidence. The missing-runtime-function total remains unknown.

## Validation and remaining work

The final Release build passes **172/172 CTests in 629.99 seconds**, with zero
failures, skipped or disabled tests. All **six additional depot executions**
pass: `story-moves-test`, `story_roster-moves-test` and `arcade-moves-test` on
both `data01` and `data02`. All **17,920 native comparisons match**: 7,480
completion/unlock decisions and 10,440 catalog/tag/count comparisons.

The [machine receipt](checkpoints/gallery-progression.json) pins **376 source
files and 100 binaries**, all unchanged through validation, and 230 evidence
files. The frozen manifest is `build/remake-gallery/verified-build-1/manifest.json`,
SHA-256 `937b9297a014c313e7d7925609edc2b20016e2355ac474a6ffaade2c677cf108`.
Q15 brings the bounded milestone total to **fifteen**. All 26 broad gates remain
open; the earlier 216-bot matrix and published Preview 12 are separate evidence.

Reproduce the build with `cmd /c build\remake-gallery\build-all-1.cmd` and
the full suite with `ctest --test-dir build/roster-current-release --output-on-failure`.
`scripts/compare-progress.py` and `scripts/compare-gallery.py` accept the
original `--exe`, frozen `--test`, dependency `--module-dir` and output
`--report`; the Gallery comparison also takes the installed `--data` directory
and frozen `--gfs` CLI. `build/remake-gallery/validate-foundation-1.py` records
the exact commands and requires a fresh candidate output directory when rerun.

The Gallery browser, image viewer, cutscene handoff, BGM selection, viewed-state
writer and full-unlock notification consumer are still required. The existing
Marie 300% menu enters a challenge directly; the original
`ACT_EXTRAS_SQUIGLY` branch (`0065636A`) selects the Extras route table through
`005C5300`, then Squigly with selector 1. Its intro/outro/credits and
`StoryTroll` progression need a shared route integration. Do not award Troll
completion for arbitrary challenge victories. The installed Extras route points
to `arcade/story/SquiglyvsTrollMarie.ini`, with `AIDifficulty 5`. The host instead
opens the similarly named `arcade/extras/` fight, which lacks that override and
adds an assist. Its selected-difficulty test currently verifies that older host
behavior; it must change when the original route is integrated. Current Linux, physical devices
and full original presentation remain outside this Windows acceptance.

Earlier failed/provisional catalog reports are retained. The first comparison
caught a wrong host `core/` prefix, empty-field finalization and multiword
criteria handling. The corrected parser matches the original rather than
changing the reference to fit the host.

Separate native-only investigation records 54 BGM callback traces and 48
Troll-unlock consumer traces. Those identify the next shared work; they are
excluded from host-comparison totals and implementation credit.
