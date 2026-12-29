# Non-gameplay completion work

The task is to finish every non-gameplay requirement in
[the completion checklist](../COMPLETION_CHECKLIST.md) and the README checklist.
Always copy the original functors, preserve their behavior, and record their
reference provenance. An unrecovered functor is an explicit open requirement,
not permission to substitute guessed behavior.

The [remake-completion task](remake-completion.md) supersedes the historical
pause and gameplay-deferral notes below. Preview 12 includes live Help Controls;
the [current quick-win queue](completion-quick-wins.md) separates accepted
subsets from the remaining work. Historical function receipts retain their
original dates and scopes. Full non-gameplay/platform acceptance remains open.

## Acceptance queue

- [ ] E01: both supported asset layouts and corrupt-data handling.
- [ ] M01–M06: navigation, presentation, resets, results, records and progression.
  Keep combat, AI, encounter rules and objective evaluation deferred separately.
- [ ] M07: inventory every configured menu action; finish help, extras, gallery
  and replay navigation. `activate_menu_option` still has an unavailable fallback.
- [ ] M08: progression, unlocks, records, migration and save failure handling.
  Existing progress changes need original-reference verification.
- [ ] M09: settings consumers, platform mode switches and translated layouts.
- [ ] M10: camera/effect/UI timing, specialized HUDs, audio, text/fonts and
  Boardwalk skeletal scenery, without modifying gameplay resource mechanics.
- [ ] N01–N04: protocol, lobbies, spectators, transport faults, rejoining,
  real-network soak and host deployment/load acceptance. Full simulation and
  character/team determinism remain explicit gameplay dependencies.
- [ ] P01: asset-backed controller, graphics, audio and performance checks on
  representative Windows and Linux hardware.
- [ ] P02: fresh builds, runtimes/notices, install, launch, upgrade and uninstall.
- [ ] P03–P04: current-revision evidence for each non-gameplay gate; independent
  asset-backed and platform checks. Mixed gameplay gates stay unchecked.

Steam service exclusions remain those in the main checklist. Original assets
must not be redistributed. No full subsystem is complete based on one fixture.

## Controls reference trace

This is an investigation milestone, not an implemented or accepted menu action.
The installed `ui/config/Options/helpSTEAM.ini` maps Controls to
`ACT_BUTTONCONFIG`; Controller Remap has the distinct `ACT_CONTROLLERREMAP`
action. The original dispatcher `FUN_00654550` selects `ButtonConfig`, and
factory `FUN_005d5440` constructs the options handler through `FUN_0066cc40`
with kind 15. Do not substitute the separate HowToPlay screen.

`FUN_006832a0` selects `buttonconfigCOMP_Desktop.ini` and, for the main-menu
path, `Options.gbs` / `MediumOptions2P` with two configuration panes. The
installed configuration includes Config All, glyph selection, two shortcuts,
right-stick assist, direction and attack bindings, Start/Select, macros,
right-analog bindings, Accept and Restore Defaults. The configuration's
placeholder choices do not establish the dynamic binding values.

In `FUN_0066fbb0`, Config All sets the selected side's capture flag at
handler offset `0x112 + side` and pane flag at `0x47` (pane stride `0x6c`).
Accept calls `FUN_0045ddb0` and `FUN_0067d380`; Restore Defaults dispatches
`FUN_006865a0`, which calls `FUN_0052d480`, `FUN_00526220`,
`FUN_006874e0`, `FUN_006740e0` and `FUN_0068c060` in that order.
The complete screen capture/update path, input application, persistence and
authored presentation remain open. Bounded capture, assignment and reset ports
are documented below; they do not complete the screen.
Controls remains unavailable; no checklist gate is closed by this trace.

Reference: base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` with existing
working-tree changes; original executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompiled-source identity is recorded below. Local excerpts and extracted
configuration files are in ignored `output/controls-audit/`. Original assets
are not included in this documentation or distributed with the implementation.
Evidence is static source/configuration inspection, not a runtime comparison.

### Controls capture functors

`src/original_controls.hpp` now copies the keyboard/gamepad eligibility and
code-selection helpers: `FUN_00454e70`, `FUN_00458150` (including
`FUN_0051e8e0`), `FUN_00458620`, and `FUN_00686ba0` from `00686d58`
through duplicate rejection or the assignment handoffs. These consume original input snapshots, not SDL
button numbers; the platform adapter and menu integration are still open.

The original eligibility scan is intentionally separate from selection.
Gamepad slots 6/7 pass the eligibility check but are not selected by
`FUN_00454e70`. Buttons precede directions, trigger 29 precedes trigger 28,
and a press crosses from strictly below 0.5 to at least 0.5. For keyboard
capture, an allowed key enables a full ascending scan of native virtual-key
slots; a simultaneously pressed, lower-numbered key can be selected even
when it would not enable capture alone. These behaviors are preserved.

The capture dispatcher also preserves gamepad priority over simultaneous
keyboard input. Config All compares numeric codes in its used-input list
regardless of each record's device flag: keyboard code 8 and pad code 8
collide. A rejected input leaves the list unchanged. An accepted input is
appended before invoking the assignment functor, while single-binding edits
neither reject duplicates nor extend the Config All list. These details were
checked against native instructions, including the separate device-flag branches
which ultimately compare the same numeric candidate. Swap behavior after the
handoff is covered separately below for `FUN_00687a90` (keyboard) and
`FUN_00689c20` (pad).

Commands (same base/source/executable identities as the trace above; Windows
x64, MSVC 19.40, Release):

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-capture.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-capture.json
```

Expected: exact agreement on eligibility and selected code. Actual: CTest
1/1 passed; 36,597 original-code comparisons, zero mismatches (25,032 pad
snapshots, 3,825 keyboard snapshots and 7,740 capture-flow cases). The comparison executes the original
functions/blocks with no stubbed input services and checks both exits or return
completion. It covers all 42 pad slots, assignment/connection flags, direction
filtering, values below/at/above the threshold, infinities/NaN, every pair of
simultaneous pad slots, and all 225 keyboard slots with native state values
-1/0/1/2 and simultaneous-key selection. Capture-flow cases compare the
rejection/assignment handoff, selected code and complete used-input list after
native appends; they cover empty/mixed/populated histories, numeric collisions
across device kinds, and simultaneous keyboard/gamepad input. Feedback rendering
and assignment are stopped at their entry boundaries, not replaced with guessed
behavior. It does not exercise real hardware,
native-slot conversion, assignment, saves, presentation or Linux acceptance.
No complete M07/P01 gate is closed and the Help action remains unavailable.

SHA-256 identities:

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls.hpp` | `f097958a7d0a860b3b268b0c7dafd8fb33c1f45a039a4e5da60d0e8f07a6ff88` |
| `tests/original_controls_test.cpp` | `131e06b504369b28c5e9a6fdc3c665aa1ba76a35fdc37adf50c049394f63ace7` |
| `scripts/compare-controls-capture.py` | `9897a6144ddf742619b921afb4910536b36304eb1fc331c0015e84b129f44a65` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `01d05c3c58b8c1b51302e5aceabbd0db5cf28d7ff10e647526173a9796d7902d` |

### Controls assignment and keyboard defaults

`src/original_controls_bindings.hpp` copies `FUN_00687a90`'s keyboard
assignment/swap behavior, `FUN_00680260`'s action keywords, the direction-key
conversions in `FUN_006843f0` / `FUN_006845e0` / `FUN_006847e0`, and the
long-label branch of `FUN_00523560`. It retains the first matching collision
in the original 20-action traversal and the ordered option writes. Unknown
key codes yield the original empty label; code zero returns without accessing
settings. Right Analog actions retain the original empty-keyword fallback.

The original distinguishes player and mapped-keyboard suffixes. Collision
reads use the mapped keyboard, and collision writes use player display keys
plus mapped keyboard keys. A new vertical-direction target writes to the mapped
keyboard, but horizontal directions and non-direction targets write their
final keyboard keys with the player suffix. Direction-to-direction swaps update
both D-pad/analog aliases; assigning a direction's input to an attack only
updates the first matching alias. These observed behaviors are preserved rather
than normalized. The initial comparison exposed 116 horizontal-suffix
mismatches; those were corrected and the complete comparison rerun.

The pad assignment functor `FUN_00689c20` is also copied, with slot names from
`FUN_00523180` and exact value conversions from `FUN_006840d0` /
`FUN_00684260`. It uses the player suffix throughout. Direction-to-direction
swaps convert the displaced value into its D-pad and analog aliases, and final
direction writes do the same for the newly assigned value. Only the four exact
D-pad/left-stick direction names are converted; right-stick/button names and
unknown strings pass through. Slot 40 returns without accessing settings, while
slot 41 retains the original empty-label behavior.

The keyboard reset `FUN_0052d480` is copied with its original 20 writes in
order. Player zero has arrow directions, A/S/D and Z/X/C attacks, H/B right-stick
actions, Return/F Start/Select and V/G macros. The nonzero-player branch leaves
all of these unmapped except Light Kick (`Back Slash Key`) and Select
(`Right Brace Key`). This is only one part of Restore Defaults: the separate
pad reset is covered in the next section, while input application, refresh and
saving remain open.

The comparison executes the entire original assignment/reset functions and native
string/label/keyword/direction helpers. The harness supplies allocation/free,
the settings storage boundary, logging and the stack-cookie check. The original
`FUN_0055f430` option-type filter runs natively; it is not bypassed by the
settings-write hook. Expected and actual evidence covers the return value and
every ordered settings read/write, not just the final value of the edited row.
The keyboard reset is void, so its comparison checks completion and storage
effects without interpreting its leftover return register. Its keyboard suffix
is initialized by executing the original `00421700..0042171b` static-initializer
instructions, stopping before process-lifetime destructor registration.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-bindings.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-bindings.json
```

Result: CTest 1/1 passed; 10,205 cases, zero mismatches: 5,929 keyboard
assignments, 4,268 pad assignments and 8 keyboard resets. Keyboard coverage:
all 20 actions × 225 keyboard codes; every target/collision pairing with
player/keyboard mappings 0→0, 1→1 and 1→3; missing settings, unknown actions,
multiple collisions and heap-backed prior values. Pad coverage includes both
players, all 20 actions × 42 slots, all target/collision pairings with D-pad,
analog and button inputs, displaced analog/D-pad values, missing settings,
unknown actions and multiple collisions. Resets cover slots -1, 0, 1 and 3
with empty and populated fixtures; runtime regression checks also preserve
unrelated/pad settings. The 36,597 capture cases
above were rerun against this same test executable with zero mismatches.
The standalone test target now explicitly requires C++17; its initial build
failed when string-view support was unavailable under the default language mode.
The final build log is `build/non-gameplay-audit/controls-bindings-build.log`;
the initial mismatch report remains `controls-bindings-initial.json` alongside
the final report. Base and original executable/source identities remain those
recorded in the Controls reference trace.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_bindings.hpp` | `ad55d3a8aac14f908ea5e7c1d2201acd314bf8ebbc29227d0e6c5bd251468ace` |
| `scripts/compare-controls-bindings.py` | `dfd534c06853b5a863fd25d12fc881ca844816c333f7ffe4e689be329aed1e67` |

This is an option-state port, not a completed Controls screen or save path.
Short glyph labels, applying bindings to devices,
save/reload/failure behavior and authored presentation remain open. No M07/P01
acceptance gate is closed by this result.

### Controls default tables and orchestration

`src/original_controls_defaults.hpp` copies `FUN_00526220`'s 24 ordered option
writes and reset/apply dispatch, plus the native table-reset functors
`FUN_0052ffe0` and `FUN_0052f8b0`. Its state tables use the documented action
order; the native comparison translates that order through `FUN_00453b60`'s
actual offsets (punch/kick entries are interleaved in native memory).

The reset restores the selected player's pad settings, including macros
`{lk}{mp}` / `{mp}{hk}`, right-stick assist `On`, and glyph selection
`AutoDetect`. It resets the mapped keyboard table and selected pad table, then
calls `FUN_0052a520` for players 0 and 1 followed by `FUN_00527d50` for players
0 and 1. Resetting keyboard slot zero removes conflicting numeric codes from
the second keyboard table, regardless of device flags. Resetting slot one
does not perform that cross-player cleanup. No inferred alias repair or
one-player-only apply shortcut replaces these branches.

The comparison executes the original reset functions, `FUN_00453b60`, and the
original string-setting writer. Only settings-record lookup, allocation/free,
logging and stack-cookie checks are supplied. The original writes the record
type (0), save flag (1) and null-terminated value; these are all checked, as
are all 80 native binding records and the four apply calls in order. The PAD
suffix is initialized by the original `004216d0..004216eb` instructions.
In this initial boundary comparison, the two synchronization functions are
intercepted at entry and their calls recorded. The later full-chain comparison
below executes them. The reset port requires callbacks rather than silently
omitting these calls; they publish/reload option state, not OS device input.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-defaults.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-defaults.json
```

Expected: identical option writes, metadata, binding tables and call sequence.
Actual: 3,280 cases, zero mismatches; CTest 1/1 passed. Cases cover each player
and mapped keyboard slot (0/1), every second-player action, each distinct
first-player default key plus noncolliding/unmapped values, both device flags,
and entire tables filled with the same key. Runtime regression also checks
unrelated option preservation. The build log is
`build/non-gameplay-audit/controls-defaults-build.log`. Base and original source/
executable identities remain those in the reference trace. This build adds the
reset checks; the earlier capture/assignment report identities above are their
previous verified snapshots, not additional reruns in this step.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_defaults.hpp` | `5187d3f7288373af928ab916deed612cd883e9bff9dedb25357e98317c5e1acf` |
| `tests/original_controls_test.cpp` | `c92cbfcda559f2ef2a7feae7af3b60041db03aac3d99987adee733936c7ff252` |
| `scripts/compare-controls-defaults.py` | `8daf5da817f7ee7efc06a79699c0b536bbbb982811ebb2b8de7ca19cf89ba6ac` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `00b073d6c8c05cf889d789df649ab1d983f5b376233fa17cc68fc3315b38e60f` |

The synchronization functions are covered below. Native-slot adapters,
complete capture/skip/macro behavior, disk save/reload/failure handling and the
authored Controls screen remain open. This is not an end-to-end UI acceptance result.
M07/P01 and independent Windows/Linux acceptance remain open.

### Controls table/settings synchronization

`src/original_controls_sync.hpp` copies both formerly intercepted calls:
`FUN_0052a520` publishes both native tables to PAD/KEY option strings, while
`FUN_00527d50` reloads both tables from those strings. Earlier references to
these as generic “apply” calls did not establish their direction or device
effects. The port now names them publication and reload; they do not write
save files or call OS input devices.

Publication preserves the original 40-write order, raw native slot names and
unknown-code empty labels. Reload preserves its distinct 40-read order and
parsers `FUN_005222b0` / `FUN_00521a10`, including exact glyph-token aliases.
The reload function shares one string across all reads. If a key is absent,
`FUN_0055f850` leaves that string unchanged, so the next row uses the preceding
value, even across the keyboard/pad boundary. Unknown keyboard text becomes
code 0; unknown pad text becomes code 40. Whitespace/case normalization and
independent missing-row defaults are not introduced.

`original_controls_restore_and_sync` connects the reset orchestration to these
copied functions. Its full call chain performs 104 ordered settings writes
(24 reset writes plus 40 per player) and 80 reads, then leaves the tables in
the original state. The comparison now executes all synchronization bodies,
native label parsers and table lookups; none of those calls is stubbed. The
same limited allocation/storage/logging/stack-cookie services remain supplied.
All setting metadata, ordered reads/writes, 80 final table records and observed
call order are compared.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-sync.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-sync.json
```

Expected/actual: 1,514 cases, zero mismatches; CTest 1/1 passed. Coverage includes
450 publication cases spanning every native keyboard/pad code at each action,
844 reload cases with complete, absent, sparse, malformed, long and glyph-token
settings, and 220 complete reset cases with both player/keyboard mappings and
varied initial tables. Other-player table and unrelated-setting preservation
are checked. This executes the reset/table/option call chain, not physical
controller capture, the Controls screen, or disk persistence. The build log is
`build/non-gameplay-audit/controls-sync-build.log`. Earlier comparison snapshots
above retain their original artifact identities; they were not rerun solely
for this added synchronization layer.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_sync.hpp` | `105e9881f7c0012905650bb8ed5b3a437f17a15f70b4c0dc0f901ec0ed443134` |
| `src/original_controls_defaults.hpp` | `7777a762d94822844387cd6e933e4f2528834aa79c126888d3cc8806e11108ed` |
| `tests/original_controls_test.cpp` | `87b3948ce44d39a3946b049cbd4ae1a2814f1ae010b57232cf3e6b42156c8ac1` |
| `scripts/compare-controls-sync.py` | `226ec36fd5d40bd9378afd49f8a95740a45d3cc34703523389f88c497d00efbe` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `883329b34ffc756de02b64a9a78593e9263c54ec228391457da5f7a02b614ab3` |

The full non-gameplay scope remains active. No M07/P01 gate is closed by these
component comparisons; device adapters, complete capture/skip/macro behavior,
persistence and authored Controls presentation still need implementation and
original-reference verification.

### Controls optional-binding skip

`src/original_controls_skip.hpp` copies `FUN_006865f0` and its direction-alias
helper `FUN_005ea0d0` from the pinned original executable. The native calling
convention is ECX=player, EDX=pad candidate, stack arguments=keyboard candidate
and action string. Native table lookup `FUN_00453b60` remains executed in the
comparison, including the keyboard slot selected by `DAT_00842628[player]`.

Only `Macro 1`, `Macro 2`, `Right Analog Up` and `Right Analog Down` can be
skipped. A matching pad Start code, or its paired D-pad/analog direction, sets
the target pad code to 10. Otherwise a matching keyboard Start sets the target
code in the mapped keyboard table to 223. Both paths preserve the device flag.
Pad matching takes priority when both inputs match. Non-direction codes pass
through the alias helper unchanged; this function adds no sentinel filtering.
It does not publish settings, save to disk or advance the capture sequence.

The standalone regression checks alias priority, mapped keyboard writes,
device-flag preservation and rejection for required bindings/unmatched input.
`scripts/compare-controls-skip.py` additionally executes the original function
and compares its Boolean return plus all 80 binding records. Only native
allocation/free and stack-cookie services are supplied; table lookups, string
comparisons, alias conversion and mutation execute unchanged.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-skip.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-skip.json
```

Expected/actual: 117,216 original-execution cases, zero mismatches; CTest 1/1
passed. This comprises 77,616 pad-code-pair cases (all codes 0–41 as both
incoming and configured Start) and 39,600 keyboard cases (all codes 0–224,
match/miss and simultaneous pad-match priority). Both players, both keyboard
slot mappings, all four optional actions and seven required/unknown/near-match
action strings are covered, with alternating initial device flags. The report
is `build/non-gameplay-audit/controls-skip.json`; build log is
`controls-skip-build.log` in the same directory. Python syntax validation and
`git diff --check` also passed. Base revision remains
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` plus the recorded working-tree changes.
Original executable SHA-256 is
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Earlier component reports retain their historical test-binary identities.
No full menu, hardware, save or platform gate is closed.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_skip.hpp` | `5b68135bc0ed9248d766f2915749e50a1914b9d436cd209de5ea0191d269a89c` |
| `tests/original_controls_test.cpp` | `22859b8761a240f2a19bfafe2a86679871498500bd3ac9ab3ebafd02601f7bd4` |
| `scripts/compare-controls-skip.py` | `5992daf6c47296a4f824f0684e776ecd64181c8524a7390e7fcfbb2ee429d1bd` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `19285631f81ecaec141dde90f81a11e25a3898aa9b9b444a90c5a34285063bdc` |

Next Controls work remains the surrounding `FUN_00684a50` capture sequence,
macro/glyph options, native-slot adapters, authored screen and persistence.
The caller has distinct single-bind and Config All branches: skip success
ends single binding, while Config All advances the action and publishes after
the sixteenth binding. Those caller transitions are not certified here.

### Controls native binding mutation

`src/original_controls_mapping.hpp` copies the table-mutation helpers
`FUN_00457420` (keyboard) and `FUN_00454fb0` (pad), plus the native lookup and
direction-partner semantics of `FUN_00453b60` / `FUN_00454050`. These are distinct
from the already copied settings-string assignment functions. Capture invokes
native mutation first, then assigns option strings using the mapper's return
code. Treating the earlier capture candidate as the final mapped code would
produce different behavior.

Keyboard mapping scans native keys 1–224, unlike capture's 0–224 scan. Its
keyboard mapping entry is an availability check; the supplied index selects
the table. It checks the other player's same-index binding while traversing
the selected table, but stops at the first selected-table collision. Thus an
earlier ownership conflict can coexist with a completed swap, and later
other-player conflicts are not examined after that swap. The output ownership
flag is not reset. Existing binding flags survive swaps; successful final
assignment writes a keyboard flag. Direction pairing depends on the old code
matching either player's D-pad rows, rather than only on the action's name.
Unknown table names retain the original Light Punch fallback.

Pad mapping scans buttons 8–17, then 0–5, analog directions 22–25, right-stick
29/28, then 30–39. This differs from capture selection, which prioritizes the
right stick before analog directions. Unavailable/no eligible pad input returns
40, not capture's 41. Collision traversal recognizes both a candidate and its
direction alias, preserves the original paired swaps and device flags, and
normalizes analog direction codes when assigning non-direction bindings.

Caller verification at `00687261` and `00687436` establishes another integration
requirement: pad mapping receives the player index, but keyboard mapping and
keyboard option assignment receive `DAT_00842628[player]`. Each helper can then
consult the mapping entry at that supplied index. Do not flatten that indirection
when connecting capture to these copied helpers.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-mapping.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-mapping.json
python -m py_compile scripts/compare-controls-mapping.py
git diff --check
```

Expected/actual: 17,096 cases, zero mismatches (4,380 keyboard and 12,716 pad);
CTest 1/1 passed. Both complete original functions execute, including native
input scans, string construction/comparison, lookup and table mutation. Only
allocation/free, logging and stack-cookie services are supplied. Comparisons
check return values, the keyboard ownership flag and all 80 binding records.
Cases include both players, missing/mapped keyboards, all key/slot values,
simultaneous pad inputs, absent/disconnected devices, collision ordering,
cross-player ownership, stale flags, direction aliases and unknown action names.
The report is `build/non-gameplay-audit/controls-mapping.json`; the build log is
`controls-mapping-build.log` in the same directory. The earlier keyboard-only
4,380-case run passed before adding pad coverage; the final report covers both.

Base remains `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` with the working-tree
changes. Original executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Earlier comparison snapshots retain their historical binary identities.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_mapping.hpp` | `b3c21ca65f9ab5ef9d88f3f5682ce83f1d2a7ef2c01402506d6e684992f159da` |
| `tests/original_controls_test.cpp` | `6f67c42b0a0ae45d2b570612d4595e01d9bee05f6e133e6894fc7e71278dc95f` |
| `scripts/compare-controls-mapping.py` | `c0d19c7b5f4cbbc182e1500d42125d0e2b395bc76b301174fc5dd429663103d2` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `d83c5e2307aab603055032d3c8605b3886b5e1216f776e5dab1b4d828eb7d0c8` |

These helpers are not yet connected to the runtime Controls screen. Complete
capture orchestration, feedback, macro/glyph configuration, native-slot adapters,
persistence and authored UI/platform acceptance remain open. No M07/P01 gate
is closed by these component comparisons.

### Controls capture-to-assignment integration

`src/original_controls_capture_update.hpp` connects the copied data path of
`FUN_00686ba0`: normalize the four short direction names, detect input, reject
duplicates/append Config All history, mutate native bindings, then assign
setting strings using the mapper's return code. The duplicate result is exposed
to the future scene/audio integration. This component neither runs the outer
`FUN_00684a50` screen state machine nor supplies rendered/audio feedback.

The wrapper preserves independently scanned candidate and mapped codes. For
example, simultaneous analog-left and right-stick-up records 29 in history,
maps code 22, and assigns the setting from 22. A pad input in slot 6 is eligible
for capture but yields candidate 41, then mapping failure 40: history still
contains 41 and no setting is written. Keyboard slot 0 combined with an allowed
letter similarly records candidate 0, while the mapper scans from 1 and can map
the letter. Ownership rejection also retains the recorded input and any native
swap already performed. Keyboard mapping and assignment follow the original
two-stage slot indirection rather than replacing it with the player index.

`scripts/compare-controls-update.py` executes the entire original
`FUN_00686ba0`, including its native capture-history append, mapping functions,
option assignments, string/type filtering and store metadata writes. Allocation,
storage, logging and scene lookup are supplied. Duplicate title-color changes
execute the original `FUN_006aa330` against a fixture widget and are compared
with the duplicate result. The game/audio service is absent, so this does not
certify sound feedback or rendered title presentation.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-update.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-update.json
python -m py_compile scripts/compare-controls-update.py
git diff --check
```

Expected/actual: 4,704 cases, zero mismatches. The comparison passed both before
and after adding three integration regressions; the report records the final
test binary, and CTest passed 1/1. Syntax and whitespace checks passed. Coverage includes both
players, all four valid keyboard-slot mappings, single-bind/Config All modes,
16 authored actions plus an unknown name, simultaneous/invalid input,
assigned/disconnected devices, cross-device duplicate histories, ownership
before/after collisions, sparse settings and settings collisions. It checks
acceptance, ownership, mapped code, duplicate feedback, ordered reads/writes,
setting metadata, all 80 table entries and final capture history. This is a
combined-path comparison, not an inference from the earlier isolated tests.

The first launch failed because it ran before the asynchronous build completed
and used the older test executable. After polling that same build to successful
completion, the comparison passed; no original-code mismatch was reported.
Build log: `build/non-gameplay-audit/controls-update-build.log`. Report:
`build/non-gameplay-audit/controls-update.json`. Base remains
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` plus working-tree changes. Original
executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_capture_update.hpp` | `673ddaca149acd3eca187c695167c3f2734b6861f6975e9bfbe8e6e563b849f0` |
| `tests/original_controls_test.cpp` | `f92c13d5059e1a529f7ad921bb0c3a632f880a59ff644609b76000245b1edc9a` |
| `scripts/compare-controls-update.py` | `4e68aabcce7ba6e82c39fd60f8a43d121409efe8d8c2bad4f56842d6ccd726aa` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `0f423c81988edb7324c2c8e53789597bfbb3f926ac3eef885ce0f46a168df512` |

Next Controls work is the outer capture sequence, which combines optional skip
with this update, single-bind completion versus Config All advancement,
release gating, title/subscene updates and publication. Macro/glyph options,
native-slot adapters, disk saves and full authored screen/platform verification
remain open. The Controls action is still unavailable; no broad gate is closed.

### Controls sequence input and release gate

`src/original_controls_sequence.hpp` copies `FUN_00458370`, the distinct key
selector used by the outer Controls handlers, and the release-latch predicate
at `006839cc..00683a35` in `FUN_006836d0`. The selector scans letters/digits,
numpad digits, arrows and then its authored list of individual keys. It is
neither an ascending scan nor the capture eligibility list: Return precedes
punctuation, right brace precedes backslash, and Page Down is absent. Escape,
F1 and F2 are also absent. Although `FUN_00684a50` contains backtracking branches
for those three codes, its call to this selector does not itself produce them.
Do not introduce working shortcuts merely from those branch names.

The release predicate reads four menu-input packet bytes at offsets 0x10,
0x11, 6 and 7, plus accumulated horizontal/vertical menu state. A latched frame
continues only when all four gates are true, both direction values are zero,
the pad selector returns 41 and the sequence key selector returns 224. Success
clears the latch; failure preserves it. An unlatched frame bypasses these
checks. The native pad selector call at `00683866` enables direction selection.
These are the actual packet/predicate inputs; they are not replaced by a
generic test that all raw device buttons are released.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-sequence.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-sequence.json
python -m py_compile scripts/compare-controls-sequence.py
git diff --check
```

Expected/actual: 64,594 cases, zero mismatches; CTest 1/1 passed. The 54,226
selector cases execute the full original function: all 225 native key slots,
all pairs, previous/current values -1/0/1/2 and no-input state. The 10,368 gate
cases execute the exact original branch to either continuation or blocked
exit, comparing both the exit and latch mutation. They cover all four-bit
gate combinations, both latch states, pad/key sentinels and non-sentinels,
negative/zero/positive direction state, and both pane/player indices. Gate
fixtures supply the already-computed packet/direction values; this does not
verify their construction or the rest of the menu handler. No services are
stubbed within either compared region. Syntax and whitespace checks passed.

Report: `build/non-gameplay-audit/controls-sequence.json`; build log:
`controls-sequence-build.log` in the same directory. Base remains
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` with working-tree changes. Original
executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Earlier component reports retain their historical test-binary identities.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_sequence.hpp` | `1197b69f915b06389b05f0b08c7006be54c52e0f6fc27c10eff139dbd616c2b7` |
| `tests/original_controls_test.cpp` | `29129c7148d967e896dcf8226476b212f3b9365cfec8e157141f6eaa1d7c4f11` |
| `scripts/compare-controls-sequence.py` | `f763d3a0ebf251ba9176a65a26c4df65107e64e61575dcfac441bd8dd6f6378f` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `31a86b6e4f9cf3b4c429b0c9671ae40195aa89cbe808b66298597b0761f91332` |

The outer single-bind/Config All transitions, packet construction, input repeat,
macro/glyph options and authored screen integration remain open. This component
does not enable Controls or close M07/P01. The next sequence comparison must
cover completion/publication, per-player action advancement, title/subscene
changes and the relationship between skip history and backtracking.

### Controls active capture transitions

`original_controls_active_capture` in `src/original_controls_sequence.hpp`
connects the original skip/update path to the active transitions in
`FUN_00684a50`. Its entry contract is an already initialized capture prompt and
selected action; prompt entry, menu packet construction and title setup remain
the caller's responsibility. A waiting frame bypasses capture. Config All
advances on successful assignment or skip, clears prompt initialization and
sets the release latch. Intermediate bindings do not publish the tables. On
the sixteenth binding it resets the action and Config All flag, publishes the
selected player's 40 PAD/KEY settings and requests MenuOutro plus label/pane
refresh. Single binding completes and publishes after one successful update
or optional skip. Skip does not append capture history.

The first comparison exposed 72 differences in simultaneous-key cases.
Single-binding mode calls `FUN_00458620` again at `00685a52`, replacing the
earlier sequence selector result before Start-to-skip. Config All retains
`FUN_00458370` priority. The copied transition now preserves that distinction:
Return plus A can skip an optional single binding, while Config All selects A
for the skip comparison. The initial failing report is retained as
`build/non-gameplay-audit/controls-transitions-initial.json`.

`scripts/compare-controls-transitions.py` enters the complete original outer
handler for each prepared active state. Original skip, capture, mapping,
assignment, history and table publication execute unchanged. The 16 action
names are read after executing original initializer `FUN_00442f10`, rather
than taking the port's list as native evidence. Storage/allocation/logging,
scene animation and refresh services are supplied; glyph selection is held
stable. The comparison observes MenuOutro names and label/pane refresh order,
but does not certify the supplied rendering/animation bodies.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-transitions.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-transitions.json
python -m py_compile scripts/compare-controls-transitions.py
git diff --check
```

Expected/actual after correction: 10,336 cases, zero mismatches; CTest 1/1 and
syntax/whitespace checks passed. The final comparison covers both players, all four
keyboard-slot mappings, both capture modes, all 16 action indices, waiting
and ready states, Start skips, successful/failed mapping, duplicates, ownership
conflicts and device availability. It compares final action/mode/prompt/wait
state, skip/completion, ordered settings reads/writes and metadata, all 80
binding records, history, MenuOutro selection and refresh calls. Only one pane
actively captures in each fixture; simultaneous active panes and full entry/
release/presentation sequencing remain unverified.

Build log: `build/non-gameplay-audit/controls-transitions-build.log`. Final
report: `build/non-gameplay-audit/controls-transitions.json`. Base remains
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` plus working-tree changes. Original
executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Earlier selector/gate and component reports retain their historical identities.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_sequence.hpp` | `7628c1f297f1722f9d34815cf1a50e47af9f1f40c1bbe832450f0b67899a9d96` |
| `tests/original_controls_test.cpp` | `9ccb1877a31ff0862aa5e7a416f946f62464b3abbe71139adcc18a8c05aa0bad` |
| `scripts/compare-controls-transitions.py` | `892dc8a27c12ecdf4898b958252e30bb3c490a2beb1797aa502390ca9b1fc445` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `a3226d079ea3748020da634668f2e016a52c071e7c60e5b7541a1202f102ce7d` |

Controls remains unavailable pending prompt/menu entry, title and scene refresh
implementation, macro/glyph options, native-device adapters, persistence and
asset/hardware/platform acceptance. This progress does not close M07/P01 or
reduce the overall non-gameplay task.

### Controls capture prompt entry

The active sequence helper now also copies prompt initialization from
`FUN_00684a50`. With action index zero and an uninitialized prompt, it requests
`P1MenuIntro`/`P2MenuIntro`. Config All clears the player's capture history;
single binding preserves history and selects the action using the highlighted
row's original keyword. Unknown keywords leave the action at zero. Subsequent
prompts initialize the title without replaying MenuIntro. The exact title is
`Press the key or button to use for ` followed by the original action name,
with a white title-color request. A release-latched frame does neither prompt
initialization nor capture.

The `MediumOptions` layout additionally moves `P1_Menu` to (426, 229) and hides
`P1_BGFade` after the intro request. `MediumOptions2P` does not perform those
changes. Entry then continues through skip/capture in the same frame; it does
not insert a guessed extra delay. This means Config All's history clearing
can make a formerly duplicate input eligible immediately. These effects are
returned as data for the future scene integration; this helper does not render
the title or execute the requested timelines itself.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-entry.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-entry.json
python -m py_compile scripts/compare-controls-entry.py
git diff --check
```

Expected/actual: 2,432 original-handler cases, zero mismatches; CTest 1/1
passed. The comparison was repeated after adding three entry regressions,
and the final report identifies that final binary. It covers both players,
normal/swapped keyboard mappings, both capture modes and layouts, every
single-binding row keyword plus an unknown keyword, initial/subsequent/already
initialized prompts, waiting frames, history clearing, duplicates, Start skips
and same-frame input. It compares title strings, color requests, menu-position
arguments and background visibility as well as all previously observed
transitions, settings effects, table entries, history and animation/refresh
requests. Native `FUN_00684a50` runs in full; title application, scene animation,
stable glyph selection and refresh remain supplied services. The native title
color setter and background visibility write execute against fixture widgets.
This proves requested scene effects, not actual rendered frames or timing.

Build log: `build/non-gameplay-audit/controls-entry-build.log`; report:
`build/non-gameplay-audit/controls-entry.json`. Syntax and whitespace checks
passed. Base remains `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` with working-tree
changes. Original executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
Earlier component identities remain historical snapshots.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_sequence.hpp` | `115851dde4be56320b415174f842a9520cf1ac9cfa6be6736dd0614ffd967c7b` |
| `tests/original_controls_test.cpp` | `e0317f94838d4348b5f6fc36cd182b2bd6ed7c4b15f256c78544d943a3809b64` |
| `scripts/compare-controls-entry.py` | `6d1f485d142971adecf12c87fd0b0c994a34a594a0c84b77fd2ff65b73ec7344` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `d369982cf2bcee18b6f32392b86ab4039f2dc15a25ee3dc3925d20fedb969e9d` |

Remaining Controls work includes menu action/row activation, input packet and
repeat construction, macro/glyph editing, label refresh, actual scene/timeline
integration, native-device adapters, persistence and simultaneous-pane/platform
acceptance. The runtime action remains unavailable; M07/P01 stay open.

### Controls binding-label refresh

`src/original_controls_labels.hpp` copies the short keyboard captions from
`FUN_00523560`, controller glyph conversion from `FUN_005df1f0` on native pad
names generated by `FUN_00523180`, and the 16 binding-row strings produced by
`FUN_006874e0`. The typed glyph interface accepts native pad codes; it does not
claim parity for arbitrary malformed strings passed directly to the original
converter. Glyph detection and the localized word “Button” remain inputs from
their service callers.

Keyboard captions use the original brace tokens, with unbraced `INVALID` and
`UNMAPPED` and `{}` for unknown codes. The original button-number mapping and
XB/PS suffixes are retained, including the 9/10 `st`/`bk` mapping. Styles 6/7
prepend the localized Button word to the generic glyph token. Refresh then
removes a leading A or D from the formatted pad text—even if that character
came from localization—and joins it with the keyboard caption using ` / `.
Both native tables are indexed by player, not the keyboard-slot mapping.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-labels.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-labels.json
python -m py_compile scripts/compare-controls-labels.py
git diff --check
```

Expected/actual: 6,159 cases, zero mismatches; CTest 1/1 passed. The 2,475 scalar
cases cover all key codes 0–224 across styles -1 through 9, comparing short
captions and pad glyph conversion. The 3,684 row-refresh cases execute the
complete original `FUN_006874e0` against the authored single-choice binding-row
shape, checking all 16 output strings, untouched non-binding rows, unchanged
native tables and the original style-cache update. These include both players,
styles 0–7, every key/pad code in rotated table snapshots, empty/long/A-or-D
prefixed localization and Japanese/Cyrillic text. Native string conversion and
numeric parsing execute unchanged; only allocation/free, stack-cookie/logging,
glyph-style detection and localization services are supplied. The initial
6,135-case run also passed before adding the Unicode cases and final regressions.
Syntax and whitespace checks passed.

Report: `build/non-gameplay-audit/controls-labels.json`; build log:
`controls-labels-build.log` in the same directory. Base remains
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` plus working-tree changes. Original
executable SHA-256:
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_labels.hpp` | `1554c2bb1868006365d201356ce75af072548a34c727baba931176da7da3d497` |
| `tests/original_controls_test.cpp` | `3b7ff03cef3bebaa1b016dba4574a975f92cd124f0d56f2e67d3be638080c04c` |
| `scripts/compare-controls-labels.py` | `9ecf8f7b7d5a13f5bc5ee103dd9bfdf5410ec9ed824f14c11acaa3f10a4cbe10` |
| `build/non-gameplay-audit/Release/original-controls-test.exe` | `eab810f7021fffd672457bb4f8afd3a7137014126689432827939680307efcc2` |

Earlier comparison binaries remain historical snapshots. This verifies label
contents and original refresh effects, not controller-type detection, font
artwork/rendering or localization catalog coverage. The runtime Controls action
remains unavailable pending activation/input adapters, macro/glyph editing,
scene integration, persistence and platform acceptance; M07/P01 remain open.

## Screen scaling follow-up

On base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` with existing working-tree
changes, copied the aspect branches and arithmetic order of `FUN_005b4c70`
from `output/SkullGirls.cpp` into `settings_viewport`. The previous formula
reconstructed height from width and changed rounding. For 3441×720 at 83%,
the original arithmetic yields height `597.5999755859375`; the previous formula
yields `597.60003662109375`. The regression checks all four viewport values,
alongside the existing square/exact-aspect and clamp checks.

Commands (Windows x64, MSVC 19.40, Release):

```powershell
cmake -S . -B build/non-gameplay-audit -A x64
cmake --build build/non-gameplay-audit --config Release --target settings-data-test --parallel 4
ctest --test-dir build/non-gameplay-audit -C Release -R '^settings-data$' --output-on-failure
```

Result: 1/1 passed. This also exercises installed localization and tournament
assets through the existing test. It is a source-backed arithmetic regression,
not execution of the original binary or a hardware rendering comparison.
Linux, physical display switching and complete settings acceptance remain open.
The old build cache referred to `D:`; this fresh build uses the current `F:` tree.

SHA-256 identities:

| Artifact | SHA-256 |
| --- | --- |
| `output/SkullGirls.cpp` | `e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa` |
| `build/non-gameplay-audit/Release/settings-data-test.exe` | `463302603ac7464fc4e04b62624a458258b318cad34b171b44bb9d51858a09f2` |
| `runtime/data02/ui-win.gfs` | `c501ad56898139e4fe4cd057c72ef44be2c3e5b49725ef13ebc9cc6619c9a92e` |
| `runtime/data02/core.gfs` | `f147e670d6de460ea4b7ddf4753eb55dce1001e28493a2fd12ffa20df8a4206f` |

The original executable identity associated with the recovered source is
documented in [the original settings audit](original-settings.md).

## Main-menu action inventory

Read from installed `ui.gfs`, `ui/config/MainMenu/{extras,singlePlayer,
versusSTEAM,training,helpSTEAM}.ini`, and compared with `activate_menu_option`.
These are reachability observations, not complete parity claims. The original
menu handler factory `FUN_005d5440` loads `movelists.ini`; `FUN_0066fbb0`
opens `MovelistAll` for the selected character. `FUN_00664ad0` reads the same
authored character index for move-list handling.

| Menu | Authored action | Current route / remaining requirement |
| --- | --- | --- |
| Extras | Official Art Gallery | Unavailable; recover gallery browsing, viewing and unlock functors. |
| Extras | Replay Theater | Unavailable; recover replay listing/loading and playback presentation. Gameplay replay equivalence is deferred. |
| Extras | Credits | Recovered CreditsNormal handler, scrolling layouts and font atlases connected; full timing/platform comparison remains open. |
| Extras | Contributors | Same original handler with credits_contrib_2013.ini; 358 parsed pages, with bulk-name separators. Full timing/platform comparison remains open. |
| Extras | Marie300% | Existing challenge route; presentation/progression remain in scope, fight behavior deferred. |
| Single Player | Story Mode | Existing story selector. |
| Single Player | Arcade Mode | Existing Arcade route. |
| Single Player | CPUQuickMatch | Existing CPU match setup. |
| Single Player | Difficulty | Existing setting; AI behavior deferred. |
| Single Player | Survival | Existing Endless route. |
| Versus | TournamentMode | Unavailable; separate original setup/presentation from deferred match-rule behavior. |
| Versus | Local_Versus | Existing local setup. |
| Versus | QuickMatch_STEAM | Existing Steam-free quick-match adapter; original Steam service excluded. |
| Versus | LobbyPlay | Existing Steam-free lobby adapter. |
| Training | Training Room | Existing practice settings route. |
| Training | Tutorials | Existing lesson selector. |
| Training | Challenges | Existing challenge selector. |
| Training | Trials | Existing trial selector. |
| Help | Controls | Live authored editor, input and persistence in Preview 12; development also has [offline pause entry and native context checks](controls-contexts.md). Other contexts and broad acceptance remain open. |
| Help | ControllerRemap | Live in post-Preview-12 development; [native assignment, authored screen and bounded Windows checks](controller-remap.md). Other contexts/hardware/Linux remain open. |
| Help | Settings | Existing original settings pages. |
| Help | VideoSettings | Existing staged video settings. |
| Help | Movelist | Connected to the authored character index and existing command pages; Windows x64 navigation checks passed for all 19 lists. |

Back is appended by the reconstruction and is not an authored action in these
files. Steam invites are absent from the installed `versusSTEAM.ini` and excluded
from the task. The configured menus above contain 23 authored rows.

### Movelist validation

On the same base revision with working-tree changes, built the application and
`settings-moves-test` in `build/non-gameplay-audit`. The original factory's direct
character-list route is retained; no current-fighter page or combat load is
introduced in the main-menu flow. Existing pause-menu command navigation is
unchanged. Keyboard checks visit all 19 installed lists (Universal Commands and
18 fighters), wrap the character selection, retain the selected character when
returning, reject repeated Back presses and return to the same Help selection.
Synthetic controller samples verify open and both Back steps through the shared
controller mapper. No physical-controller claim is made.

```powershell
cmake --build build/non-gameplay-audit --config Release --target settings-moves-test skullgirls-main-menu --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^settings-(data|moves)$' --output-on-failure
```

Result: 2/2 passed. The generated `help-movelist-characters.png` and
`help-movelist-moves.png` under
`build/non-gameplay-audit/build/settings-check` were visually inspected: titles,
selection outlines, rows and navigation hints fit the frame and are readable.
This uses the existing renderer; original animation/font/layout parity and Linux
verification remain open. The application target's existing post-build step
also refreshed the portable runtime preview. The build included the pre-existing
working-tree changes and emitted conversion warnings; it was not a clean release
audit.

| Artifact | SHA-256 |
| --- | --- |
| `build/non-gameplay-audit/Release/settings-moves-test.exe` | `dc1ee0603f7223a89d34dc1bfe91e0cb6c9733f19aed850ae7e60848280a358b` |
| `build/non-gameplay-audit/Release/skullgirls-main-menu.exe` | `566788402dad22c367c89fc3f2a7620e22620f695fefc9c2948dea6122e1adb8` |
| `runtime/data02/ui.gfs` | `b2f8e5c4fe9be8f0b2b60c7cb495a92992d0989d48e209687a9b4a32a30929e3` |

### Next original-reference recovery

The installed `ui-artgallery.gfs` has 1,677 entries, including
`ui_artgallery/gallery.ini` and `ui_artgallery/tags.ini`. Original gallery code is
present in `FUN_0061e7b0` through `FUN_006283d0`. Candidate functions for the next
audit are `FUN_00622440` (gallery asset path), `FUN_006230c0` (catalog/asset and
unlock handling), and `FUN_00622060` (viewed-record handling). These are locations
to recover and compare, not completed implementations. Contributors has a separate
installed `ui/config/Credits/credits_contrib_2013.ini`; the current story credits
reader always chooses `credits_2021.ini`, matching the ordinary credits constructor
`FUN_0060a6e0`. Recover the contributor selection and presentation functors before
adding its route.

## Original credits reader recovery

`src/original_credits.hpp` now ports the catalog and pagination logic. It is
tested independently and is **not yet connected to `StoryPlayback` or the
Contributors menu**. The current runtime still uses its previous credits reader.
Connecting that action requires the original playback and renderer, not just a
different filename.

| Original function | Recovered behavior |
| --- | --- |
| `FUN_00654550`, native instructions `0065627a`–`006562fa` | `ACT_CREDITSCONT` passes `credits_contrib_2013.ini` to the `CreditsNormal` handler factory. |
| `FUN_005d5120` | Uses the ordinary credits handler and overrides its catalog filename. |
| `FUN_0060a6e0` | Ordinary default is `credits_2021.ini`. |
| `FUN_0060c590` | Page/image/header/credit directives, spaced-comma role/name pairs, bulk groups separated by ` {star} ` and followed by blank slots. |
| `FUN_0060d660` | Intro has 7 slots; TopImage/BottomImage have 12; AllText/LeftImage/RightImage have 18. |
| `FUN_0060d8a0` | A full page opens an AllText page before appending the next row; headers and blanks consume slots. |

Raw copies of these six functions are retained in `output/credits-audit`.
Reference executable SHA-256 is
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
The source-backed bulk port preserves the original's counter across BULK_OFF/ON
and the absence of a partial-group flush. BULK_ON clears accumulated text but
does not reset the count. Some installed blocks end with incomplete groups;
do not silently replace this with a different grouping algorithm. Full native
catalog comparison remains required beyond the boundary comparison below.

Validation on the existing base revision and Windows x64 working tree:

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-credits-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-credits' --output-on-failure
python scripts/compare-credits-pagination.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-credits-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/credits-pagination.json
```

Both CTest cases passed. Synthetic fixtures check all six page limits, header
and blank slots, image reset on overflow, bulk boundaries/counter carry,
role/name splitting, duplicate names and malformed catalogs. Installed data
produces 64 ordinary pages (1,059 slots) and 358 contributor pages (6,420 slots,
3,084 rows containing bulk separators). These counts describe the port's output;
they are not a claim of full original-renderer equivalence.

The native comparison executes the original `FUN_0060d8a0` instruction prefix
and observes its `FUN_0060d660` call. **97 boundary decisions matched, with zero
mismatches**, including AllText selection on overflow. It does not execute the
full parser, allocate native strings, render credits or verify playback timing.
Test executable SHA-256:
`2b51cbc72f08a7637a682e66535616e401dbba72c8a52083652c1be647a23aab`.
Installed `ui.gfs` identity is the same as the Movelist validation above.

Next: connect the typed pages to original `ui/Win/Credits.gbs` and
`ui/Win/FrontCredits.gbs`, with `Fonts/Credits Names_0.dds` and `_1.dds`.
Recover page rotation in `FUN_0060c3b0`, page setup in `FUN_0060b8a0`,
animation/input handling in `FUN_0060ae10`, transform propagation in
`FUN_0060be10`, and the animation-completion functor `FUN_0060da60`.
Preserve the existing ordinary and story credits routes when integrating.

## Original credits scene and callback recovery

`original_credits_scene.hpp` now assembles pages from the installed `Credits.gbs`
templates. This remains a tested component pending live renderer/input integration;
Contributors is still unavailable in the application. `FrontCredits.gbs` was
inspected and contains startup logos, ratings and warnings, so it must not be
used as the contributor-credits presentation.

- `FUN_0060b8a0`: select the original layout/setup timeline, bind header,
  centered and paired labels, preserve blank slots and the header's additional
  display slot. Every page in both catalogs assembled successfully.
- `FUN_0060be10` / `FUN_006ae310`: place prepared pages and rows at the original
  slot positions by summing parent translations. The authored 594-frame scroll
  keeps current and upcoming pages at their native coordinates.
- `FUN_0060b3d0`: preserve initial loading, page rotation, accelerated restarts
  and pause-resume behavior. Resume must clear pause without consuming a page.
- `FUN_0060da60`: clear only the completed fade handle, retaining unrelated ones.

Raw function copies are in `output/credits-audit`. Named glyphs, including the
original `{star}` atlas entry, are now retained by the shared GBS font reader.
The shared view-table lookup was corrected from header offset 44 (sounds) to
48 (views); `FrontCredits.gbs`, which has a sound record, exercises that fix.

Validation on Windows x64, base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`
plus the current working tree:

```powershell
cmake --build build/non-gameplay-audit --config Release --target settings-data-test stage-scene-test settings-moves-test --parallel 2
cmake --build build/non-gameplay-audit --config Release --target original-credits-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^(settings-data|settings-moves|stage-scene|innsmouth-night)$' --output-on-failure
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-credits' --output-on-failure
build/non-gameplay-audit/Release/original-credits-test.exe runtime/data01
python scripts/compare-credits-pagination.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-credits-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/credits-pagination.json
```

All six CTest cases passed. The additional `data01` run also passed. Each depot
produced the same 64 ordinary and 358 contributor pages. The scene checks cover
all 422 page assemblies, six template families, the header's two-slot placement,
star-glyph metrics, live page positions, scroll endpoint and the sound-before-view
case. These are structural/data checks, not inspected credits screenshots.

The expanded comparison executes the original start and fade-completion
functors as well as the pagination prefix: **97 boundaries, 96 start callbacks
and 96 fade callbacks: 289 cases, zero mismatches**. This does not establish
full catalog, event scheduler, controls, rendering or audio parity. The portable
application was not rebuilt in this follow-up; only the named test targets were.

| Artifact | SHA-256 |
| --- | --- |
| `original-credits-test.exe` | `cd23a8ce4cf3e73a6ec92e6dd1a140fc40238dcaa4f3d634753ecee4cf697527` |
| `settings-moves-test.exe` | `71f9787aeae9d4804dfa10455937945829627b9203cb11622db03ced36ced120` |
| `runtime/data01/ui-win.gfs` | `7b96719c880bf8cdf4dc3f98f15adaf26a63aacf8ced48ca7f61229951d64a6c` |
| `runtime/data01/ui.gfs` | `f54d72748be1cd2dc9a208031d00b546e33ef0e2bd46c298933d683f55dd4cda` |

The `data02` archive identities and pinned original executable are recorded above.
Next integrate the prepared nodes, original font atlases and callbacks with the
live credits renderer, then recover and validate the remaining scroll completion,
pause/acceleration, exit, audio and return-to-menu behavior before enabling the
Contributors action. Keep ordinary/story credits regressions in that validation.

## Credits runtime integration

This follow-up supersedes the earlier disconnected-helper status above. Both
Extras actions now open the recovered CreditsNormal path in `credits_menu.inc`;
they no longer enter Filia's story or play a character-confirm voice. Story
credits use the same display and return to the enclosing route. The route-only
story reader now projects the recovered 64-page catalog, replacing its former
45-explicit-page interpretation.

Source/reference provenance remains the pinned executable and decompilation
identified above. Additional recovered behavior:

| Original routine | Connected behavior |
| --- | --- |
| `FUN_0060b410` | Initial activation starts fade/scroll; matching scroll completion restarts or exits; unrelated completion is ignored. |
| `FUN_0060c3b0` | Current/upcoming page rotation; retire the old current page and clear upcoming at the end. |
| `FUN_0060bfc0` | Pause saves the integer frame; resume restarts without consuming a page. |
| `FUN_0060ae10` | Pause/cancel priority, cancel while paused resumes, held action adds ten frames, strict duration comparison and final-page bound. |
| `FUN_0060b670` | Return to enclosing route when present, otherwise the menu handler. |
| `FUN_0060a860` | Credits intro `skull_end_InJustAMomentsTime`, continuation `sg_s3_extracredit`. |
| `FUN_006b5d60` | Single-line glyph bounds, one-third-height spaces, tracking, named glyph placement. |
| `FUN_006b6ae0` | Horizontal fit uses truncated integer glyph edges; vertical scale is retained. |
| `FUN_006b6a30`, `FUN_006b51a0` | Text block height and horizontal/vertical alignment. |

The first inspected render exposed overlapping heading wings. Recovering the
label's fit, tracking and vertical alignment fields corrected that failure.
Original fonts and the `{star}` glyph are read from the installed archives;
no original assets are added to the repository. Only current/upcoming page
nodes and page images remain live as the catalog advances.

The runtime adapter uses the application's existing keyboard/controller bindings.
The original configurable device mapping, complete Otter event scheduling,
complete glyph layout, pause-notification presentation, observed audio output
and independent Windows/Linux visual/timing comparison remain unverified.
The new single-line font path is the path used by these credits templates;
it does not claim general Otter text wrapping/ellipsis parity. M07/M10 and
platform/release acceptance remain open.

GitHub scope rechecked during this follow-up: `COMPLETION_CHECKLIST.md` blob
`454cb13159ce12fe6894cebe998dd151c3773347`, README blob
`3cbb241dd09ac3858964e5b31e52fd57021b0d80`. The non-gameplay scope is unchanged.

### Runtime verification

Windows x64, MSVC 19.40 Release, base
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8` plus this working tree:

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-credits-test settings-moves-test story-test story-roster-test stage-scene-test skullgirls-main-menu --parallel 2
# Rebuild after the simultaneous-controller priority correction:
cmake --build build/non-gameplay-audit --config Release --target settings-moves-test skullgirls-main-menu --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^(original-credits|original-credits-data|story|story-roster|stage-scene|innsmouth-night)$' --output-on-failure
ctest --test-dir build/non-gameplay-audit -C Release -R '^settings-moves$' --output-on-failure
build/non-gameplay-audit/Release/settings-moves-test.exe runtime/data01
python scripts/compare-credits-pagination.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-credits-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/credits-pagination.json
```

All seven named CTest checks passed. The separate `data01` runtime test passed
as well. Runtime assertions cover both menu actions, all 422 page preparations
and image loads, a two-page live-node bound, native music route arguments,
keyboard pause/resume/release, second-controller acceleration, simultaneous
controller pause/cancel priority, focus loss, natural exit to the selected
Extras action, and credits-to-next-route handoff. Catalog traversal forces
timeline boundaries; it is not a real-time 422-page soak. The story route tests
cover installed scripts/data, not gameplay.

The original-code report contains **97 pagination boundaries, 96 start,
96 fade and 96 completion decisions: 385 cases, zero mismatches**.
Completion cases intercept the scheduler/exit calls; they do not execute those
external systems or certify their timing.

Inspected GDI renders in
`build/non-gameplay-audit/build/settings-check/`: `credits-intro.png`,
`contributors-intro.png`, `contributors-bulk.png` (the first named-star page).
The headings now fit between the authored wings and the original star atlas
entry is visible. These are reconstruction screenshots, not side-by-side
original-game captures. Final build logs are `credits-runtime-final-build.log`
and `credits-input-build.log` under `build/non-gameplay-audit`.

| Artifact | SHA-256 |
| --- | --- |
| Built and portable `skullgirls-main-menu.exe` | `0738ea92272ce0caaae7fbce922c69f156a6f61bc5afd55a6e391940c2dcf06f` |
| `settings-moves-test.exe` | `1ec452b4c9ad2d78be13a906951806670150d8caa0f5a8dd3aff7cc9ba71ed9b` |
| `original-credits-test.exe` | `ac88c59c5446f8301f9cd4745c5c8140d48e321870fd9a890d729bf60a4a8541` |

The archive identities are recorded above. The portable preview was refreshed
by the normal build step; no package or release was published.

### Controls glyph-style selection and refresh chain

Copied `FUN_0051e9f0` into `src/original_controls_glyph.hpp` and connected it
to the copied `FUN_006874e0` label calculation. The selector uses its argument
directly for both `OPT_STR_GLYPH_SET<n>` and the backend style array. IDs above
4 return 7 without querying settings. Exact-length, case-insensitive Xbox,
PlayStation and Generic overrides return 0, 1 and 6; every other value falls
back to the backend integer without trimming or clamping. The label refresher
passes the assigned device ID and repeats selection for each of its 16 rows.
The outer handler's separate player-index call must retain that distinction.

Reference: pinned executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Local excerpt: `output/controls-audit/FUN_0051e9f0.cpp`. Working-tree base
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows x64/MSVC 19.40 Release.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-glyph.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-glyph.json
python -m py_compile scripts/compare-controls-glyph.py
git diff --check
```

Expected/actual: **11,905 cases, zero mismatches**, CTest 1/1 passed. The
11,435 direct-selector cases cover every ASCII casing variant of the three
recognized overrides, missing/empty/unknown/whitespace values, IDs 0–6 and
unsigned -1, and backend styles -1–9. The 470 full refresh cases execute
the original selector inside the original label function, comparing labels,
ordered settings reads and final cache value while checking untouched rows,
the other player's cache and all binding tables. They also exercise Unicode
localization and differing player/device IDs. No native comparison mismatches
occurred. Syntax validation and diff whitespace checks passed.

The harness supplies the `FUN_0055f940` returned-string/missing-setting contract,
localization, allocation and backend detected-style array. The native selector,
case comparison, caption conversion and row-refresh bodies execute unchanged.
This verifies default-C-locale ASCII option tokens, not non-ASCII locale folding,
typed settings conversion, OS device discovery, glyph artwork or physical
controller behavior. The helper remains test-integrated; M07/P01 remain open.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_glyph.hpp` | `fb8abb2423cbe9cd8f7d349d304171846eeed23cd7e7c82b9645affd614340ad` |
| `src/original_controls_labels.hpp` | `811234a759c64d8bab26ee78f94b4724dc4b695e3bf7725cb20ec8864fc5cfbf` |
| `tests/original_controls_test.cpp` | `e4d6731d856da2fb167a2768f4762fb76d6281692c7324f8e80cd7ad3ae61bed` |
| `scripts/compare-controls-glyph.py` | `802476ce859d74049b8c9bae2c38604a49fbe1603966d7384d79568d79b4194c` |
| `original-controls-test.exe` | `27f829e7339d032b4650dbcd6ee5f2092a88075104136b75b5b44cf5686f0c67` |

### Controls choice lookup and selection refresh

Copied `FUN_0066bfe0`, `FUN_0066c350`, and the selection pass of
`FUN_006740e0` (`00674144..006741af`) into
`src/original_controls_choices.hpp`. The row keyword is copied, row byte +e7
optionally appends `PAD`, and the signed player suffix is appended only for
the original 17-keyword membership list. Membership tests the original keyword,
not the suffixed result. In particular, shortcut keywords are members while
macro/right-analog binding keywords are not. Byte +e6 selects game+2afc rather
than game+2aec as the settings store. Matching is case-sensitive and exact;
the first duplicate choice wins. Missing/unmatched values return -1.

The caller skips the entire selection pass when pane byte +45 is nonzero.
Otherwise it queries row types 1 and 5 in order, assigning only successful
results and retaining previous indices (even out-of-range ones) on failure.
The port exposes reads and selected indices for the future screen adapter.

Reference: original EXE SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`,
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Source excerpts are local in `output/controls-audit/FUN_0066bfe0.cpp`,
`FUN_0066c350.cpp` and `FUN_006740e0.cpp`. Disassembly confirms store selection,
suffix order, row offsets and caller return handling. Same working-tree base
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows x64/MSVC 19.40 Release.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-choices.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-choices.json
python -m py_compile scripts/compare-controls-choices.py
git diff --check
```

Expected/actual: **6,984 original executions, zero mismatches**, CTest 1/1
passed. Direct lookup: 6,912 cases across 32 keywords, both flags, six signed
player values (including INT_MIN/INT_MAX), empty/missing/duplicate/nonmatching
choices, long strings and UTF-8. Caller pass: 72 cases across both panes,
suppressed/active state, empty/populated row vectors and mixed row types 0–6.
Compared store/key read order and all selected indices; checked that other row
fields, choice values, pane storage and handler fields remain unchanged.
No comparison failures occurred; syntax and whitespace validation passed.

The harness runs the original membership, lookup, comparisons and caller
selection pass. It supplies only allocation/free/security-cookie services and
the `FUN_0055f940` string/missing retrieval boundary. Caller fixtures have zero
visible rows so the native presentation loop exits after selection; this does
not verify rendering, typed settings conversion or activation/persistence.
Controls remains unavailable pending the remaining original screen integration.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_choices.hpp` | `455701c9fc62fb4a79c72ae032ec2c6cfbe22a790760945c5368f5aeacc230d8` |
| `tests/original_controls_test.cpp` | `ab8f6562e516dcf0d52fc8e820b28e276769990fa9060a3ecdfbd3bcf574e870` |
| `scripts/compare-controls-choices.py` | `50b31c2f742dc1a8543e0d7003c98ac952a5a19698c92841bf6f5a5ca194648c` |
| `original-controls-test.exe` | `f658ffc4577ef2cfeb1fd90217e2222d03a3471f998ee2dbd70c3c30a9a6d53c` |

### Controls display-option changes

Copied the `FUN_00678090` path for Controls handler kind 15, Setting row type 1,
and keywords `OPT_STR_GLYPH_SET` / `OPT_STR_RIGHTSTICKASSIST` into
`src/original_controls_option_change.hpp`. This is a typed, bounded interface;
it does not substitute for the shortcut/binding remapping branches.

Invalid or unchanged selections leave state untouched and request `MenuSelectEnd`
from `MenuSFX`, except input kind 2 suppresses that request. Accepted changes set
restart-dirty only when requested by the row, preserve the original PAD/player
suffix order and settings-store flag, then update the selected index and dirty
flags. Visible rows request ChoiceLeft/ChoiceRight, localized choice text and
the original arrow animations in order. Last-choice testing precedes first-choice
testing, including a one-choice row. Successful changes request `MenuSelectH`.
Off-screen rows still write settings and request audio but omit scene requests.

Reference excerpt: local `output/controls-audit/FUN_00678090.cpp`; native
disassembly confirmed row/store offsets, write routing and audio names/flags.
Pinned EXE SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Working-tree base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows
x64/MSVC 19.40 Release. No application binary changed for this helper layer.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-option-change.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-option-change.json
python -m py_compile scripts/compare-controls-option-change.py
git diff --check
```

Expected/actual: **3,216 native executions, zero mismatches**; CTest 1/1 passed.
Fixtures cover both settings and players, input kinds 0/2, visible/off-screen
rows, all combinations of PAD/store/restart/initial-dirty flags, valid/unchanged/
invalid requests, negative previous indices, empty/single/multiple choices and
long/Unicode strings. Compared ordered requests, settings stores/values,
selected index and dirty flags. Checked all remaining row/handler/pane bytes
and choice contents for unexpected mutations. Native `FUN_0055f770` and
`FUN_0055f680` execute and their output records retain string type 0/save flag 1.
Syntax validation and diff whitespace checks passed.

The first harness attempt stopped in the original integer-to-string runtime
path (`FUN_005bae70`, later call return `0043fcbf`), before the write. The final
harness supplies that helper's decimal-string contract for player 0/1, plus
allocation, settings-node storage, scene lookup/text/animation and audio services.
The callback, membership tests, key concatenation, settings conversion/write and
state changes execute natively. The scene and audio requests are compared, not
their rendered/playback effects. Narration is disabled, handler kind 2 wrapping
is outside this Controls-specific interface, and shortcut/binding remap branches,
actual settings persistence and full-screen integration remain open. No complete
M07/P01 gate is closed.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_option_change.hpp` | `27bbdf052c3e12518a3147509cf627edd0baa132e7c1649b824a1b68579ecde1` |
| `tests/original_controls_test.cpp` | `d3d522c6efca4df9f545b5131045cca268304f077b913f97b50dbe0f91bfcd1d` |
| `scripts/compare-controls-option-change.py` | `5c59221505b3866917f574cfdc0363a4a66b2fc44eb28ea127a437f5b8851029` |
| `original-controls-test.exe` | `0e64f8ed1b738f8ba1e81ff10239199f0db86ec3803200019d9b98a517fbc58f` |

### Controls explicit-code remapping

Copied `FUN_00454830` and `FUN_00457bf0` into
`src/original_controls_direct_mapping.hpp`. These are the explicit-code helpers
called by `FUN_00678090` after a binding/shortcut choice change; they are distinct
from capture-input mappers `FUN_00454fb0` / `FUN_00457420`.

Both check `DAT_00842000[player] == -1`, including the keyboard helper. Failure
returns 40 for pad and 0 for keyboard, without mutation. Pad remapping swaps
every numeric collision among actions 8–19 with the previous binding, preserving
its device flag; it does not scan directional actions or normalize aliases.
It then assigns the requested target as a pad binding. Keyboard remapping stops
at the first same-player collision, pairing directional slots, and checks the
other player's ownership only at earlier traversal positions. An ownership
rejection returns the old target code while retaining any swap already made.
Successful assignment preserves the original numeric direction detection and
partner-action fallback. Neither helper filters requested codes like capture.

Reference excerpts are local in `output/controls-audit/FUN_00454830.cpp` and
`FUN_00457bf0.cpp`. Pinned original executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Working-tree base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows
x64/MSVC 19.40 Release. No runtime screen was enabled by this layer.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-direct-mapping.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-direct-mapping.json
python -m py_compile scripts/compare-controls-direct-mapping.py
git diff --check
```

Expected/actual: **18,104 original executions, zero mismatches**, CTest 1/1
passed (4,408 keyboard, 13,696 pad). Compared signed return codes and all 80
bindings' device flags/codes. Cases cover both players, assignment values
-2/-1/0/4, requested codes -1–225, all 20 actions plus direction aliases and
unknown names, same/other-player collision ordering, coincidental direction
codes across both players, and multiple pad collisions across the directional
and non-directional ranges. Normal assertions also cover retained swaps on
rejection and failure sentinels. No comparison failures occurred.

Both complete native helper bodies execute, including native action lookup,
partner lookup and string comparisons. Only allocator/free, logging and cookie
services are supplied. This proves bounded table mutation, not OS input,
settings publication/persistence, shortcut choice parsing, scene refresh or
platform parity. Next: connect the choice classification/action conversion and
the original publication/apply/refresh order in the callback. M07/P01 remain open.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_direct_mapping.hpp` | `a66f9368e610aaa8b5811649abf79f066129f510c13744aece3b0fe824d53290` |
| `tests/original_controls_test.cpp` | `6f7efe1a826de54d98f52a472de6e5aeaec7298049c8be0568b677e182927389` |
| `scripts/compare-controls-direct-mapping.py` | `4c17f04caa4f18da5719ca9530c26816f216a19e414fcb6ff675459e7e85b59f` |
| `original-controls-test.exe` | `a4a4659b51387769affe07589d29144f083ff48c2db7c36845665b8d597990b0` |

### Controls binding-choice callback chain

`src/original_controls_binding_choice.hpp` copies the binding/shortcut branch
of `FUN_00678090`, using the verified explicit-code mappers and table publisher.
It also copies `FUN_00521350` choice classification, `FUN_0067fd00` action
conversion and `FUN_00682fe0` remappable-keyword membership. The supported
callback domain is Controls handler kind 15, Setting rows with ordinary text,
players 0/1 and mapped keyboard slots 0/1, without narration. Non-remappable
keywords are rejected by this typed interface rather than silently guessed.

The classifier treats only the original exact pad names/tokens as pad choices.
Unknown strings, `INVALID Button` and `UNMAPPED Button` take the keyboard path,
whose parser can return zero. Keyboard remapping uses the mapped keyboard slot
and that slot's pad-assignment availability; publication still uses the original
player's tables. The initial choice write follows row+e6's settings-store flag,
but all 40 table publications use game+2afc. Publication occurs even after a
mapping failure or ownership rejection.

Pane+67 suppresses recursive remapping/publication when already set, while
allowing the initial option write and selected-index change. Otherwise the
callback sets the guard, maps, publishes, calls `FUN_005b9800`, then calls
`FUN_006740e0(player)`, clears the guard and assigns the requested index.
Both calls see the old selected index and the active guard. A selected-index
change performed by refresh is overwritten afterward. `FUN_005b9800` is a
general settings-application service (audio/display/etc.), not merely input
application; the port exposes it as `apply_settings`.

Reference: local excerpts in `output/controls-audit/`, including
`FUN_00678090.cpp`, `FUN_00521350.cpp`, `FUN_0067fd00.cpp`, `FUN_00682fe0.cpp`
and `FUN_005b9800.cpp`. Instruction `0052a56f` confirms the publisher's +2afc
store selection. Pinned original EXE SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Working-tree base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows
x64/MSVC 19.40 Release. GitHub scope was refreshed during this work: checklist
blob `454cb13159ce12fe6894cebe998dd151c3773347` and README blob
`3cbb241dd09ac3858964e5b31e52fd57021b0d80` remain unchanged.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-binding-choice.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-binding-choice.json
python -m py_compile scripts/compare-controls-binding-choice.py
git diff --check
```

Expected/actual: **5,704 original callback executions, zero mismatches**, CTest
1/1 passed. Cases cover all 14 remappable keywords, both players and keyboard
slot permutations, connected/unassigned pad IDs, every pad button/token family,
keyboard and unknown/Unicode values, collision patterns, both stores, restart/
dirty/recursion flags, visible/off-screen rows and invalid/unchanged selections.
Compared ordered scene/audio/service requests, every write's key/value and
native string type/save flag, both final settings stores, all 80 bindings,
selected index/dirty/guard states, and snapshots at both service boundaries.
The refresh fixture deliberately changes the selected index to 99 to verify
the callback's later overwrite. Normal tests exercise guard suppression and
mapped-slot/publication-player divergence.

The initial comparison recorded **3,644 mismatches**, all confined to which
settings store received table publication. Bindings, ordered requests/writes
and intermediate snapshots already matched. The routing was corrected and
the complete comparison rerun; the initial report is retained as
`build/non-gameplay-audit/controls-binding-choice-initial.json`. Final syntax
validation and whitespace checks passed.

The native callback, classifiers, parsers, direct mappers and table publisher
execute together unchanged. The harness supplies allocation/free/logging/cookie,
the decimal player-string helper, settings-node storage and scene/audio services.
`FUN_005b9800` and the full `FUN_006740e0` are observed call boundaries, not
certified implementations here. Rendering, actual settings application, macro
combination editing, persistence, invalid keyboard-slot handling and physical
platform input remain open. This helper is test-integrated only; the Controls
screen and M07/P01 are not complete.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_binding_choice.hpp` | `9f0de21b794af74cc7e2ebcf13fa18a1e3c529f29d274a8851002e736df1feaf` |
| `tests/original_controls_test.cpp` | `3318d5114ea5b27c3eeb074ae5c1172f43a3c1c83ed5b8aa7213dfd34dd75d95` |
| `scripts/compare-controls-binding-choice.py` | `939f88334bf8d82e3b7dcdf7ae624b2ed80bd842a94a06f06dfb4256e8798a91` |
| `original-controls-test.exe` | `95fc8160ceeed0b0c676e1ed990fe0fe684c610c3055c1ae0f1cec4af637d0a5` |

### Controls shortcut combination strings

Copied `FUN_00523ba0` and `FUN_00523e50` into
`src/original_controls_macros.hpp`. The parser copies the input, stops at its
first NUL, splits on `}` using the original `strtok` behavior, discards each
nonempty token's first byte without checking for `{`, and accepts only exact
lowercase `lp/mp/hp/lk/mk/hk`. A set removes duplicates. Serialization visits
button IDs in ascending order and omits values outside 0–5. This intentionally
preserves acceptance of inputs such as `alp}` and `{lp` rather than introducing
a stricter brace parser. No gameplay macro execution was changed.

Reference excerpts: local `output/controls-audit/FUN_00523ba0.cpp` and
`FUN_00523e50.cpp`. Native data confirms delimiter `}` at `007f4640`, and the
six serialized tokens. Pinned executable SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`;
decompilation SHA-256
`e1b6bb74dfc6ef129c8e8e4f24741b1233de185a93c9b44cd9ea21c1c84ee2aa`.
Same working-tree base `c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`, Windows
x64/MSVC 19.40 Release.

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^original-controls$' --output-on-failure
python scripts/compare-controls-macros.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-macros.json
python -m py_compile scripts/compare-controls-macros.py
git diff --check
```

Expected/actual: **4,144 cases, zero mismatches**; CTest 1/1 passed. Covered
every ordered subset of the six buttons, duplicate/empty/long combinations,
all 256 possible first-token bytes, malformed/missing delimiters, whitespace,
case differences, embedded NUL and UTF-8. Each case compares the parsed set,
its native round-trip string and a separately constructed set's serialization
(including ignored unknown IDs). The source string and both sets are checked
for unintended mutation. No native comparison failures occurred; syntax and
whitespace checks passed.

The native parser, CRT tokenizer, set insertion/iteration and serializer execute
unchanged. The harness supplies allocators/free, cookie checks and CRT thread
storage for the tokenizer's continuation pointer; it does not replace tokenization
with a fixture parser. Explicit serializer fixtures need only valid ordered-tree
links because that path performs no insertion or balancing.

Static follow-up in `FUN_00684a50` identifies further work: first-input versus
continued combination accumulation, shortcut-button clearing, the `-999`
default sentinel, highlight timing, dirty flags and release latching. Those
editing/commit behaviors are not certified by these string checks. The Controls
screen remains unavailable and M07/P01 remain open.

| Artifact | SHA-256 |
| --- | --- |
| `src/original_controls_macros.hpp` | `b050c54c7597e924a211a031e60bc630d622d18622d660fbb9c80253af08a644` |
| `tests/original_controls_test.cpp` | `cd0130bf8d7291a989b001d05f66344adb6415e0c2a46b6f49b9ed9afcec600a` |
| `scripts/compare-controls-macros.py` | `97bb74a008e2091bb94a7a87da072e86dd64fe2da8bb2d22b3e9ea36f47b6e03` |
| `original-controls-test.exe` | `28e3b59e24f6553ef4e6cc86f769a46dbbad6ca9d1b858c1929efee0578c9107` |

## Credits text and frame conventions

Further inspection found two mismatches in the initial runtime integration:

- Text previously skipped unavailable glyphs, recognized only short named
  tokens, and converted UTF-8 through Windows UTF-16. This could lose the
  original fallback or split one non-BMP character into two glyph attempts.
- The playback adapter treated the scheduler's start argument as zero-based
  and its duration query as a frame count. The original scheduler accepts a
  one-based start argument and returns the last frame index.

Copied `FUN_006b5bd0` tokenization: one-codepoint backslash escapes, CR removal,
newline markers, first-four-byte/right-padded named keys, and `?` fallback
when a normal or named glyph is missing. Copied `FUN_006b7150` and lead-length
table `DAT_00759138`, including rejection of overlong encodings, surrogates,
out-of-range codepoints and the original noncharacter exclusions. The
`FUN_006ab250` conversion stops at NUL or the first invalid sequence.
The renderer now keeps UTF-32 codepoints on both platforms.

Copied the forward/default-end range prefix of `FUN_006b1d30` and applied
the query convention of `FUN_006b16f0`: the 594-frame CreditsScroll has end
frame 593. A saved frame 87.5 is truncated to 87 by `FUN_0060bfc0`, then
restarts at frame 86 through the scheduler. An acceleration request for 593
does not rotate; 594 exceeds the end, rotates and reduces modulo 593 before
the one-based start conversion. `FUN_006b2c00` completes strictly after the
end frame and clamps the sampled pose before the callback. These details
supersede the earlier frame-count interpretation in the first integration.

Original function excerpts are retained locally in `output/credits-audit`;
executable/decompilation identities remain the pinned ones above. The expanded
comparison covers 104 tokenizer cases with sparse font lookups, 615 bounded
UTF-8 cases and 44 start/end ranges in addition to the previous 385 cases:
**1,148 cases, zero mismatches**. Tokenizer conversion/font-lookup/free services
are supplied by the harness. The UTF-8 decoder executes directly. Range
construction stops before scheduler allocation. These checks do not establish
full callback delivery order, audio synchronization or platform parity.

Validation on the same Windows x64/MSVC 19.40 working-tree base:

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-credits-test settings-moves-test skullgirls-main-menu --parallel 2
cmake --build build/non-gameplay-audit --config Release --target original-credits-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^(original-credits|original-credits-data|settings-moves)$' --output-on-failure
build/non-gameplay-audit/Release/settings-moves-test.exe runtime/data01
build/non-gameplay-audit/Release/original-credits-test.exe runtime/data01
python scripts/compare-credits-pagination.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-credits-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/credits-pagination.json
```

All three CTest cases and both `data01` runs passed. The boundary assertions
check exact end versus end-plus-one accelerated requests, the resumed frame,
and the clamped final frame. Existing runtime checks still traverse both
catalogs and exercise menu/story return, controller priority and focus loss.
The repeated original-credits build includes the final boundary assertions;
the comparison report records that final test binary. `git diff --check` and
Python syntax validation also passed. Build logs are `credits-timing-build.log`
and `credits-boundary-build.log` under `build/non-gameplay-audit`.

| Final artifact | SHA-256 |
| --- | --- |
| Built and portable `skullgirls-main-menu.exe` | `8269af84d8dde047c2151490f5514f98f8c7b8e2cb06622e81215760fca60636` |
| `settings-moves-test.exe` | `456a8f30c9b5de39cbada3a882025f915750ad5399de434fe50dc5a2d36ac4db` |
| `original-credits-test.exe` | `3729bbff2f13769b9f483170367bb379e65e08d4ff4a9352b6e6f0d606d09337` |
| `src/original_credits_scene.hpp` | `3af7317cfb58193a3fbd10613acb09577fbfe0e53da1e2086f40087a01ef6a6a` |
| `src/credits_menu.inc` | `58006cfff59d22622f67ff0cb2a7357078106d8b4826758da401fabe148bf38e` |
| `scripts/compare-credits-pagination.py` | `bb4d9562e77ed034edb22b2cb79d06e8fc94e577078ac5dc36435c4db0c964b8` |

Next credits acceptance work: original start-callback delivery order and
activation/fade scheduling, native Notice1 pause presentation, device remapping,
full glyph layout and physical audio/platform comparison. The rest of the
non-gameplay acceptance queue remains open, including unavailable menu actions.

### Controls shortcut combination editing

`src/original_controls_macros.hpp` copies the selected-shortcut branch of
`FUN_00684a50` (`00684ce5..00685368`) and the publication functor
`FUN_004560c0`. The first accepted attack replaces the old combination;
subsequent attacks accumulate without toggling duplicates. A shortcut-button
press clears the combination unless a valid attack takes priority. Exact
`-999` values select the original defaults. The comparison uses the effective
previous string before canonicalization, preserving normalization-only writes.

Every accepted edit requests `ChoiceHighlightOn` frames 10..39. Only a changed
string publishes the combination, writes settings, updates `ChoiceTxt`, and
sets dirty/wait flags. Publication replaces the selected pad vector but appends
to the selected keyboard vector, including leaving keyboard entries intact on
clear. This asymmetry is copied from the original instructions.

The harness `scripts/compare-controls-macro-edit.py` executes the full original
handler with one active pane after the outer capture gates. Input selection,
settings access and scene services are fixture boundaries; the original parser,
set editing, serialization and combination publication execute directly.
Each snapshot resets the native global vectors: retaining pointers across arena
resets originally corrupted the fixture during a long-string case. This was a
harness initialization defect, not a change to original behavior.

The final comparison passes **6,912 cases with zero mismatches**, covering both
players/shortcuts, valid and invalid attacks, clear requests, session/dirty
flags, missing settings, exact defaults, malformed/duplicate/out-of-order
tokens and long strings. Nonempty seeded pad/keyboard vectors verify both
publication behaviors. The ordinary Controls regression also passes first-
press priority, accumulation, duplicate no-op and clear assertions. Python
syntax and staged whitespace checks pass.

Reproduce with the pinned executable and dependencies described above:

```powershell
cmake --build build/non-gameplay-audit --config Release --target original-controls-test --parallel 2
python scripts/compare-controls-macro-edit.py --exe F:/Steam/steamapps/common/Skullgirls/SkullGirls.exe --test build/non-gameplay-audit/Release/original-controls-test.exe --module-dir output/native-compare-deps --report build/non-gameplay-audit/controls-macro-edit.json
```

The scope is the selected-row edit branch. Native input selection for this
branch, edit-session resets on navigation, commit/persistence, simultaneous
panes and integration with the authored Controls screen remain open. The Help
Controls action remains unavailable and no completion gate is closed here.

| Shortcut-edit artifact | SHA-256 |
| --- | --- |
| `src/original_controls_macros.hpp` | `bcdae60c07b4327fbb9e3736324a9ff6bd24c6cb3c9d436b03ed50a76a3843b0` |
| `tests/original_controls_test.cpp` | `50b137352b42a5dcfa458a1e5baa886a78f8595627f27ff7e36a0c5ad3f36de1` |
| `scripts/compare-controls-macro-edit.py` | `5f668876a2ddc24e45c3362a910e121f719376d7c543d723733ebfc2070df1d3` |
| `original-controls-test.exe` | `2a1c058fa3727ee6d0cc5d54f08a1dac71bbeb6e76c0e6241235934572f47666` |

### GitHub checkpoint validation

The 22 December 2026 checkpoint preserves all pending repository changes,
including the existing progress-save and Win32 archive-slice work. Those
changes do not acquire original-reference parity merely by being committed.
Original assets, local reference dumps and generated binaries remain excluded.

The complete Windows x64 Release build passed on the working tree based on
`c4a6c8840cefd751b17fe4af3dd9e4edab5c54e8`. The resulting
`skullgirls-main-menu.exe` SHA-256 is
`6c11e0d15d1c4cf121ac173eb7445b10aa2caacddf805b1e9ea6a48cab363c44`.
The final Controls binary also passes all 4,144 parser/serializer comparisons
and the 6,912 edit/publication comparisons above. All 19 comparison scripts
parse successfully, and staged whitespace checks pass. Earlier artifact
hashes in this document identify their individual investigation builds.

The full test run exposed a stale `lesson-moves` assertion that expected Extras
Credits to create a story session. It now checks the recovered credits handler
without a story session; rebuilding and rerunning that test passed. This
matches the already-passing settings test's menu/story route checks.

The story-roster traversal also sampled its credits-seen flag before ticking
the scene. A tick can enter Credits, which the test then dismisses immediately;
the recovered handler advances directly to the next route node. Sampling after
the tick preserves that transition. The combined rendering assertion was split
into explicit Hungern, parallel-layer and post-credits checks. Rebuilding and
rerunning `story_roster-moves` passed all of them and the remaining route checks.

```powershell
cmake --build build/non-gameplay-audit --config Release --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release --output-on-failure
cmake --build build/non-gameplay-audit --config Release --target lesson-moves-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^lesson-moves$' --output-on-failure
cmake --build build/non-gameplay-audit --config Release --target story_roster-moves-test --parallel 2
ctest --test-dir build/non-gameplay-audit -C Release -R '^story_roster-moves$' --output-on-failure
```

The asset-backed configuration uses `runtime/data02`. Local logs are
`build/non-gameplay-audit/final-build.log`, `final-ctest.log`,
`final-lesson-build.log`, `final-lesson-ctest.log`,
`final-story-roster-build.log` and `final-story-roster-ctest.log`. These are Windows
development checks, not Linux/platform acceptance or a published preview.

The initial full run completed all **133 tests: 106 passed and 27 failed**
(878.49 seconds). The two credits-related test corrections above subsequently
passed, leaving **25 unresolved gameplay-related failures** from that run.
No clean-base comparison was performed, so these are not classified as
pre-existing failures or established regressions. This is a source checkpoint,
not a fully passing release. Gameplay implementation remains deferred.

The remaining failed test names are:

```text
cerebella-moves
parasoul-moves
msfortune-moves
painwheel-moves
robofortune-moves
valentine-moves
squigly-moves
fukua-moves
double-moves
bigband-moves
eliza-moves
beowulf-moves
beowulf-capture-gameplay
annie-moves
umbrella-moves
marie-moves
blackdahlia-moves
hud-moves
movement-moves
peacock-interceptions
movement-charges
movement-landings
movement-pushblock
movement-bubble-return
movement-beam-scaling
```

For example, `hud-moves` fails at its live-versus jab-connect prerequisite;
that failure does not establish a HUD rendering defect. Preserve the full log
and reproduce the exact failing cases before diagnosing their cause. The
Controls, credits, settings, progress, archive, menu rendering, online and data
checks passed in this Windows configuration; broader acceptance stays open.
