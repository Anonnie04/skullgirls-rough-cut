# Gallery browser, viewer and shared controls

Status: **Q17 is accepted as the seventeenth bounded milestone**. The full
Windows Release build, 175/175 CTests and both depot checks pass. All 26 broad
gates remain open. Published Preview 12 is unchanged.

## Reachability and implementation

Extras' installed `Official Art Gallery` action now opens the original
`ArtGallery.gbs` views: `Posterpile_BG`, `ArtGallery` and `ArtGallery_Viewer`.
The accepted Q15 catalog, categories and unlock predicates supply 1,111 entries
in 36 categories. The new browser loads fifteen thumbnails at a time, uses
the supplied frames, selector clips and labels, refuses locked entries and
opens full-size images or the Q16 isolated movie adapter.

New credit is **one reachable menu flow and four recovered components**:

- Selection arithmetic from `00625EF0..00625F73` and the caller's row/scroll
  guards in `0061F360`. The separate texture search follows `00627D70` and
  `00627BF0`: skip locked/non-texture entries, stop at either end without
  wrapping, and retain a visible cursor when returning to the browser.
- Viewer fit from `006276BC..006277ED`, and pan/zoom arithmetic from
  `006200A1..0062034E`: fit within 1128.9 by 635, preserve small images,
  use the original pivot/centering, pan 5.5 per frame, and retain strict
  0.8 / 3-or-4 zoom limits. Zoom-in takes priority even when at its limit.
- `00622060`'s eight-page viewed writer, including unchanged-record suppression
  and preservation of cells past the current catalog. Original achievements
  and platform-save services remain outside the component.
- `006203E0`'s BGM message decisions and all 49 case-sensitive intro/loop
  mappings. Message 8 restarts even an unknown key's previous pair; message 5
  closes only for exact `exit`. `005D67E0` selects `bgmselect.ini` and
  `0067B6D0` kind 0 uses `Options.gbs` / `MediumOptions`.

The new host adapters connect configured input from both players, the authored
Options rows, existing local audio, transactional progress storage and movie
return. `00627150` hands a single catalog scene to `CutsceneGeneral2013`;
`0061F080` / `00621150` establish preserving the Gallery category and cursor.
The host restores the chosen Gallery music after a movie and awards no Story
completion. Browser entry/exit, category fade and movie handoff use their
authored clips. This does not claim complete original presentation timing.

There are **zero new complete native bodies or gameplay destinations**.
Existing catalog/unlock parsing, configured Controls, texture decoding, audio
wave reading, save transactions, Story playback and credits are verification
credit and are not recounted as implementations.

## Separate local corrections

Original navigation can leave `cursor = 5, row = 3` after pressing Down in a
six-entry category whose cursor was on row 2. It also permits `-1` for an empty
category. Native-only investigation found 13 inconsistent cases among 418
immediate-caller fixtures. The original component remains unchanged for
comparison. A host correction guards empty categories and recomputes the row
after clamping, including partial final scroll pages.

The original viewed writer and reader stop at eight 128-entry pages, despite
the installed catalog having 1,111 entries. A separate extension persists and
reloads the final 87 entries on page 9. Native pages remain independently
comparable. Save failures retain pending changes; retry merges them with the
prior file and preserves unknown records.

These are two intentional corrections/extensions to original behavior, not
parity claims or newly discovered missing move implementations.

## Checks and retained candidates

The frozen component comparison passes **4,042 cases with zero mismatches**:
757 selection cases, 130 fits, 2,880 pan/zoom cases, 165 viewed-writer cases
and 110 BGM messages. Floating-point results compare as exact float32 values.
The viewed writer executes entry-to-return with record storage, save and
achievement services supplied; other entry/stop boundaries are explicit in
[the comparison runner](../scripts/compare-gallery-controls.py).

The live Gallery fixture has passed all 36 categories and their 1,111 canonical
entries, 147 thumbnail pages, all 930 full-size images and 88 original audio
assets used by the 49 BGM choices. It checks locked rejection, both-player
input, rebinding, native repeat delay, focus recovery, zoom/pan, save failure
and retry, extended viewed reload, BGM return and movie completion with cursor
and music restoration. The all-image sweep keeps one full-size image resident.
Two installed Gallery images exceed 4,096 pixels; the viewer accepts their
original dimensions within an 8,192-pixel source bound and retains the native
four-times zoom limit. The earlier global Story loader already uses that bound.

Earlier candidates remain under `build/remake-gallery-ui/`: the first menu
lookup used the wrong keyword; the next render review found an overbroad
thumbnail-cache range, a wrong Options title label and missing Gallery solid
resource handling. A subsequent all-image sweep exposed the old 4,096 limit.
These are fixes within this new integration, not extra existing-feature credit.

The final full Windows Release build passes **175/175 CTests in 658.28
seconds**, plus six Gallery, Gallery-route and lesson executions across both
depots. The combined progression/Gallery comparisons pass **22,538 cases with
zero mismatches**: 4,042 compare the new components and 18,496 reverify the
accepted foundation. The [machine receipt](checkpoints/gallery-ui.json) pins
384 source files, 103 binaries and retained evidence. Their hashes remain
unchanged through validation. All seven inspected fixture images match across
both depots. This is render inspection, not a retail screenshot comparison.

The first full build hit MSVC C1128 in the large movement test. Adding `/bigobj`
to that target fixed the section-count limit; the resumed full build passes.
This build-configuration repair is separate from recovered behavior. The earlier
172-test checkpoint, Q16's nine-test run and 216-bot matrix remain separate.

## Still open

Original scrolling/selection transition timing, animated title/artist rotation,
information-bar transitions, localized/device-specific help labels and the
queued full-unlock notification artwork remain presentation work. Hardware,
current asset-backed Linux and broad acceptance remain open. No original save
format or Steam achievement compatibility is claimed. Replay Theater is the
remaining initially unavailable menu flow.
