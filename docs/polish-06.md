# Arcade credits and text visibility

## Ending audio

The Arcade victory flow called the Story loader with a credits-only flag.
The loader still entered the selected character's first scene and requested
their character confirmation, then replaced the route with credits. That
left both pieces of music in the same queue. On both data layouts, each of
the 18 protagonists produced a confirmation and opening music before the
credits request.

Arcade now constructs a single credits node, bypassing the opening scene.
The regression in [Story](../tests/story_moves_test.cpp) checks the UI,
music, effect and voice queues, then closes credits and checks that Arcade
does not enter a Story epilogue. The [Arcade scenario](../tests/arcade_moves_test.cpp)
uses the actual victory handoff and returns to the original menu row.

An isolated audio probe built from the same pinned sources tested 72
Arcade endings. It used all 18 characters on both layouts, once with a full
64-page scroll and once with a pause, resume and cancel. Each full scroll
lasted 38,016 ticks. All exits requested one menu track and stayed quiet
for 90 further ticks. The probe entered the ending directly. Its separate
Story run advanced fights and credits synthetically. The 3,707 dialogue
requests, 388 music cues and 367 effects per layout kept their prior order.

## Legibility

The lesson panel hid the lower portion of the combo count, including the
number during some hits. The counter now fits between the bottom of the
instructions and the input history. P2 shifts toward the center only when
the right column contains eight or more visible rows. The shift leaves the
objective list stationary. The same transform applies to the frame, digits
and caption during the exit animation.

The supplied layouts use the same counter anchors in both data sets. No
lesson-specific placement was identified. The smaller counter and the dark
backing behind the Controls and Replay Theater hints are local readability
choices. The latter keeps the profile warning visible over the menu spotlight.

In the isolated renderer checks, 80 tests for overlaps passed, and 64
non-lesson samples kept their previous pixel hashes. The ten-row fixture
uses synthetic hit counts. The gameplay examples came from a keyboard run.
In the combined build, 19 screenshots were paired with check 05. The four
Controls and Replay Theater screens changed only inside their footer bands.
All 20 scripted keyboard routes produced the same completion and timing
logs as check 05 on both layouts.

## Repeating these checks

The local review is at `build/polish-06/review/index.html`. Use the arrows
to compare the previous and current captures. The release test configuration
needs the installed assets. The targeted commands run from the project root.

```powershell
$build = 'build/roster-current-release'
ctest --test-dir $build --output-on-failure -R '^(story|arcade|replay_ui|lesson|controller|gallery)-moves$'
foreach ($layout in 'data01','data02') {
    & "$build/lesson-moves-test.exe" "runtime/$layout" --objectives
}
```

The window check used a private copy of the executable, separate preferences
and `--no-audio`. It opened a 1280×720 window on each data layout, answered
three synchronous messages, then exited cleanly. Windows launched these test windows hidden.
The [check 05 report](polish-05.md) covers the wider route comparisons.
Native Linux, live display comparisons, connected controllers, speaker output
and public network sessions remain open.
