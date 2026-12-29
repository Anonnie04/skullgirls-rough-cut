# Marie 300% and isolated Gallery movies

Status: accepted bounded Windows milestone Q16. Gallery's menu remains unavailable.
This pass repairs the existing Marie 300% entry and adds the shared movie loader;
it does not close a broad acceptance gate or publish a new preview.

## Original route and completion

`ACT_EXTRAS_SQUIGLY` at `0065636A` checks Squigly availability, loads the Extras
TOC through `005C5300` / `005C5420`, selects Squigly and passes timeline selector
1 to `0057B020`. The installed `arcade/extras/extrasTOC.ini` names
`Squigly_Troll.stm`: intro, marked boss fight, ending, credits, completion.

The host previously loaded `arcade/extras/SquiglyvsTrollMarie.ini` directly as a
rematchable challenge. The actual route uses the similarly named
`arcade/story/SquiglyvsTrollMarie.ini`, with Nightmare difficulty 5 and no explicit
Squigly assist. The corrected entry reads the TOC, preserves the intro/outro,
uses the original 75,000-health boss and 99-count clock, retries a loss and
advances a victory. Finishing credits returns to Extras.

The route's `ProgessionUnlock StoryTroll` reaches the Q15 completion writer.
The separate `005AFB60` component at `005B1D27..005B2443` requires the original
availability flag and exact `StoryTroll = C`. If `GalleryTroll` is not already
`C`, it writes that record and each installed character's `Gallery<id>_Arcade`
and `Gallery<id>_Story` records, preserving already-complete values. It queues
`GalleryFullUnlock` in the first empty notification slot or replaces the second
slot when the first is occupied. These are Gallery records; it does not invent
Story/Arcade victories. Host persistence merges the group transactionally.
The notification slots are retained, but their authored popup renderer remains
part of the pending Gallery presentation work.

## Shared movie entry and repairs

Gallery input (`0061F360`) selects an unlocked cutscene, records its viewed bit
and runs `Art_Gallery_Out`. `00627150` copies the catalog entry through
`00627300` and opens `CutsceneGeneral2013`; `0060F2F0` loads the same
`CutsceneCommon.gbs` used by Story. The new isolated source plays exactly the
selected scene. It cannot inherit a protagonist route, enter its fights or
award mode completion. The browser's eventual resume/cursor handoff is not yet
implemented or credited here.

The installed Gallery contains 181 movie entries. A complete playback sweep
found two shared blockers:

- `hatworks.ini` requests `Blumpkin02`, absent from both depots. Executing native
  `006B2450` against each actual `ShotHandling` view returns no animation.
  The script itself comments an alternative, `Parallax_00_01_02`; the same
  original lookup finds its 99-frame authored clip. A local patch substitutes
  that alternative only for this exact Gallery scene, when the requested clip
  is absent and the commented alternative is present. Original files stay
  unchanged. This is a local original-script repair, not original parity.
- The Story parser omitted form feed and vertical tab from its trim set.
  Native `00469BB0` accepts ASCII whitespace 9–13 and space. The shipped
  `SquiglyTrollOutro.ini` prefixes `Squigly Troll Ending 1500` with a form feed,
  so the host silently dropped Samson's line. The shared parser now retains it;
  the regression names that actual line independently of the parsed command list.

## Accounting and validation

New credit: **one recovered component**, the Troll Gallery-unlock writer and
notification-slot decisions. The Extras TOC and isolated movie sources are new
host route infrastructure. **Two existing host paths are repaired**: the wrong
Marie 300% route and ASCII control-whitespace handling. **One local original
script patch** repairs Hatworks. There are zero new complete native bodies,
move destinations or newly reachable menu flows. Existing cutscene playback,
boss AI, health/clock rules, loss retry, round settlement, saves and credits are
separate verification credit.

The final candidate-3 build passes **9/9 focused CTests in 79.11 seconds** and
**4/4 additional depot executions**. All **18,496 native comparisons match**:
7,480 completion, 10,440 Gallery parser and 576 full-unlock cases. The movie
sweep completes **181 scenes, 3,727 dialogue lines, 1,272 art references and
151,804 ticks**, with the one Hatworks patch counted separately. The Marie
fixture checks actual loss/retry and boss KO settlement, all 38 unlock records,
credits return, save reload and isolated Gallery playback without new awards.

The [machine receipt](checkpoints/gallery-routes.json) pins **378 source files
and 11 binaries**; all hashes remain unchanged through validation. Four render
fixtures were inspected and match byte-for-byte between both depots. The fight
capture contains both fighters, the stage, HUD and opening Showtime artwork;
the intro, second ending line and fallback clip display their expected assets.
This is fixture inspection, not retail screenshot/timing equivalence.
The earlier full 172-test checkpoint is retained separately; this pass targets
the consumers changed by route work and does not claim a new full-suite run.
The original-only animation lookup and tokenizer traces are not host-comparison
counts. Earlier failed candidates, the white opening-flash capture and the
original first ending line over black are retained.

Reproduce the native unlock comparison with `python -X utf8 -B
scripts/compare-gallery-routes.py --help`; its accepted invocation is retained
in `build/remake-gallery-routes/validate-3.py`. Run the focused suite with
`ctest --test-dir build/roster-current-release -R
"^(original-progress|original-gallery|gallery-routes|story|story-roster|lesson-moves|story-moves|story_roster-moves|arcade-moves)$"
--output-on-failure`. The two asset-backed test executables accept the original
data directory as their positional argument; use an isolated working directory
for each depot to preserve user saves.

Remaining: Gallery browser/viewer, viewed-state writer and extension beyond
1,024 entries, BGM UI, cutscene return to that browser, authored notification
presentation, current Linux and physical-device acceptance. Full original
cutscene presentation/timing is broader than this route traversal check.
