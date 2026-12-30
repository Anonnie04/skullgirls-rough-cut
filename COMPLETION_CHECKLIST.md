# Rough Cut completion checklist

The [work queue](RECOMP_TASKS.md) tracks the active investigation, next
tasks and verified results.

**Preview 14 · 30 December 2026**

## Current verification pass

Baseline `3768f61` matched the [GitHub checklist](https://github.com/Anonnie04/skullgirls-rough-cut/blob/3768f61/COMPLETION_CHECKLIST.md)
and the scope of [issue 1](https://github.com/Anonnie04/skullgirls-rough-cut/issues/1).
All 26 broad requirements remain open. Checkmarks here cover only the named checks.

### Whole-game work in progress

- [x] M03 / M08 — On check 19, the 18 Story routes matched candidate
  18's input traces on both layouts. The isolated Marie 300% run also
  reached the win after 14 losses, showed all 64 credits pages, saved 38
  awards and returned to Extras. It finished on update 122,476.

### Pending work outside Preview 14

The [work queue](RECOMP_TASKS.md#resume-from-the-check-20-desktop-build)
records the local patches and the remaining verification. Play Latest still
runs check 20. Each result below came from a separate test build.

- [ ] Keep the first guard voice during six blocked scalpels. Four complete
  fights matched the prior cue sequences and knockout timing in both
  player orders across both layouts. The mixer and 18-fighter checks passed.
- [ ] Combine the Training recording controls, natural IPS and Drama
  detection in offline play, and Umbrella's Tutorial 42 shield correction.
  Check compatibility with existing local replays and repeat the lesson run.
- [ ] Retest the lobby command list after a tag and while spectating.
  Check for input leaking into the fight while Help is held.
- [ ] Verify Gallery notices across Story, Arcade and the full roster.
  The isolated checks covered save failures, retries and profile switching.

### [Local check 20](docs/polish-20.md)

- [x] M02 — All seven previously filtered Training rows are connected.
  Focused tests cover Meter Setting, Drama, Ground Tech, Stagger Recovery,
  Skip Superflashes, Escape Infinite Combos and Escape Delay. The burst
  tests use seeded escape windows. Natural IPS detection remains open.
- [x] M06 / M09 — Integrated Beowulf, Robo-Fortune and Annie lesson paths,
  72 localized trial names, instruction fitting, catalog input guards and
  exit prompt translations. Keyboard tests saved 39 tutorials and
  18 trials across 814 steps, including the three new paths.
- [x] M01 / P01 — A pending Local Versus selection now releases the side
  after unplug or same-slot replacement. Focused checks use simulated pads.
- [x] M10 — Corrected the New Meridian street and loaded scenery rigs from
  the supplied stage archives. The [stage checks](tests/stage_scene_test.cpp)
  cover impact priority, idle recovery, replay seeking and Arena transitions.
- [x] N02 / N03 — Integrated the local lobby frame-report correction for
  a wait at frame 120. Internet and Windows–Linux sessions remain open.
- [x] P03 — [Play Latest](START%20HERE.md) now uses this build. All 185
  Windows tests and nine focused checks on data01 passed. The [receipt](docs/checkpoints/polish-20.json)
  lists the exact coverage. Check 19 remains available for rollback.

### [Local check 19](docs/polish-19.md)

- [x] P03 — All 185 Windows tests and 24 additional data01 checks passed.
  The verified executable was staged and retained for rollback. See the [receipt](docs/checkpoints/polish-19.json).
- [x] E06 / E08 — The Fukua difficulty-4 case that failed on candidate 18
  now passes as a permanent regression. Both layouts passed 216 full fights
  with matching telemetry.
- [x] M05 — The [keyboard runner](scripts/play-challenges.py) saved all 26
  clear markers in 54 attempts. See the [coverage table](docs/challenge-coverage.md).
- [x] M06 — All 54 previously saved paths retained their step and frame
  counts. This left 62 paths at the end of check 19. The current
  [lesson table](docs/lesson-coverage.md) lists 59 remaining.
- [x] M07 / M08 — A single Gallery command advances one image, including
  when both players press a key. The skipped image stays unseen on restart.
- [x] N01 / N02 — The old raw-frame client now exists only in the host
  fixture. Packet and lobby connections remain available in the game.

### [Candidate 18](docs/polish-18.md) held for a capture failure

- [x] M05 — All 26 Challenges cleared by keyboard on each layout. The
  [independent runs](docs/checkpoints/polish-18.json) include 35 wins in
  123 attempts. The new [repeatable runner](scripts/play-challenges.py)
  covered the same 26 clears in 66 attempts. Its private builds matched
  across all 356,029 updates and reloaded all saved badges.
- [x] P03 — 184 Windows tests and 24 additional checks passed. The
  expanded CPU run caught the failure below. Candidate 18 was skipped.
- [x] M06 — In isolated tests, Tutorial 37 finished all 47 steps and
  Tutorial 38 finished all 26 steps on each layout. Both saved and reloaded.
- [x] M09 — The settings review reproduced clipped translated labels and
  missing captions. The private Windows render tests covered seven languages
  and five window sizes. The Recording footer still uses English.
- [x] M10 — Reproduced a burst of 85 hunger cues over 84 updates during
  capture. Replaying from the same state after the fix produced one cue.
- [x] N02 — Two local clients verified one lobby action for simultaneous
  keyboard and pad input. Physical controllers and Internet play remain open.
- [x] E06 / E08 — The Fukua team match at difficulty 4, position 0
  failed at update 2,644. The old throw still controlled Umbrella after
  Bite Grab connected. Both layouts passed the corrected isolated case
  and mirrored regression. Check 19 verified the complete roster run.
- [x] M03 — All 18 Story playthroughs reached credits on each layout.
  Isolating the changes accounted for all five altered traces.
- [x] M10 — All 392 sampled Story images matched check 17. The two
  layouts still differ on seven Filia background images.

### Earlier checks

- [x] E01 / P03 — Compared all 34 GFS archives in the two local data directories
  with Steam build 26588330 by SHA-256. All matched.
- [x] M09 / M10 — Reproduced the pause latch reset on a volume change. The
  `audio-settings` test passes after three volume updates, retaining the cast
  and resuming a queued effect on the Windows audio device.
- [x] M07 — `replay_ui-moves` passes short takeover taps at quarter speed,
  loading input and recovery after selecting a damaged replay.
- [x] M10 — `hud-moves` and `arcade-moves` pass active and assist combo holds,
  KO decay and a 23,250 HP Survival opponent.
- [x] M10 — Fukua now exits in RunAway and advances through Drill. Both
  local depots passed 24 comparisons across 8,640 frames each. RunAway went
  from 64 extra footsteps on ticks 300–1,199 to zero.
- [x] M10 — Filia's victim voice and floor contacts use a single playback
  path on overlapping frames. Ten mirrored attack checks in `voice-moves`
  cover isolated hits and supers. These probe cues before speaker output.
- [x] M04 — Both data layouts passed Arcade loss, default No, actual retry,
  confirmed exit and progress retention checks. Reviewed the rendered panels.
- [x] E05 / E06 — All 52 Argus comparisons pass, including 20 distance
  cases. The reference harness dispatched an extra contact at tick 170.
  The runtime lost fractional horizontal travel at the tick 278 landing.
- [x] E05 / P03 — On the combat candidate, 622 Filia order checks and
  1,208 shared cases passed. Of 19,544 wider scenarios, 16 differed from
  stored expectations. All 16 matched corrected references. No new rollback
  or coverage changes were found. See [scope](docs/polish-01.md#combat-replay).
- [x] M07 — Replay sidecars identify the build and five gameplay archives.
  Offline, chooser and online recording tests pass on both data layouts.
- [x] M10 — Checked 37 Boardwalk idle rigs and four clock hands. Offscreen
  D3D11 renders show the wheel in place and the clock hands off the floor.
  Innsmouth Night retained all 345,050 sampled vertex records per data layout.
- [x] M10 — Checked all 38 roster-dependent scenery rules on seven stages,
  including the eight Boardwalk rules and reserve-only appearances.
- [x] M10 — Data01 passed the integrated stage archive checks. The isolated
  data01 and data02 renderers exercised Rooftops, Medici and Training.
- [x] M10 — The integrated data02 archive passed the stage, character
  visibility and train cue tests. Moving lights and camera motion remain open.
- [x] E07 — Both sides passed the third-member tag, reserve KO, health row
  cache and Black Dahlia ammunition tests in `hud-moves`.
- [x] E07 / N01 — On the combat candidate both data layouts passed 1,152
  selections with and without state restoration. These exercise tags,
  assists and Stunt Doubles up to the first accepted command.
- [x] E07 / N01 — Compared 16 rapid and settled three-member tag sequences
  of 750 ticks each per data layout. All four normal and restored logs
  matched byte for byte, including all 16 final checksums in each run.
- [x] M07 / M08 / M09 — `settings-moves` and `gallery-moves` passed root
  menu wrap, remapped key hints, the quit prompt during save failure, and
  bindings after a settings-only save and restart.
- [x] E08 — 216/216 seeded CPU matches ended in KO or timeout on Windows.
- [x] E08 — Reset the test harness stage clock between matches. The corrected
  four-worker fixture passed 216/216 and 20 reordered full telemetry checks.
- [x] E08 — The integrated three-worker data01 run matched every case and
  all 216 frame logs of the corrected four-worker data02 run.
- [x] M05 — Both data layouts matched all 26 Challenge starts and 83 slots
  against the supplied executable. Full playthroughs remain separate.
- [x] M06 — All 44 tutorials and 72 trials on each data layout ran for 120
  ticks each. The checks include list wrapping, restarts and 82 explanations.
- [x] M06 / M09 — Checked 542 explanation keys across seven languages and
  both layouts. Removed overlapping Training stats and resolved live counters.
- [x] M07 / M10 — Simultaneous Gallery music confirmations issue one restart.
  Releasing and confirming again replays the selection.
- [x] M06 — The [keyboard test](tests/lesson_objectives.inc) reached a saved
  result for all eight opening tutorials and four first trials on both
  layouts. The [notes](docs/polish-04.md) list all 53 credited steps.
- [x] M06 — Traced the intermittent 770 vs 775 tick Blocking result to
  callback order. See [check 05](docs/polish-05.md).
- [x] M06 / M07 / M10 / N02 — Reproduced the duplicate online announcer and
  late stage music after cancellation. The focused Windows tests verify the
  host dispatch, a failed lesson save retry, and a replay reload.
- [ ] M06 — Complete the open [tutorials and trials](docs/lesson-coverage.md)
  and verify actor restrictions across the remaining scripts.
- [ ] N02 / P01 — Exercise cancellation arriving just as loading completes,
  including the Linux event loop and spectator transitions.
- [x] M03 — All 129 Story starts matched all 283 character slots on both
  data layouts. Each fight also advanced for 60 ticks.
- [x] M03 / M07 — Verified all 18 Story routes return without the extra
  confirmation, preserving the eight routes with post-credits scenes.
- [x] P01 / P03 — Local check 01 passed 181/181 Windows tests. Reviewed
  78 captures. Verified the staged application hash, data and desktop link.
  See the [receipt](docs/checkpoints/polish-01.json).
- [x] M07 — Pausing on the opening flash freezes it. Pausing again after
  Showtime retains the scene, frame number and checksum for 60 updates.
- [x] M07 / M09 — Verified remapped Settings hints, Spanish menu actions
  and the language restart message in the second development pass.
- [x] M09 / M10 — Reproduced duplicate playback requests on Gallery movie
  return and Story exit during credits. Both now request one track.
- [x] M07 — Gallery checks opened 930 full-size images and 147 thumbnail
  pages, including the two large images with four-times zoom.
- [x] N01 / N02 — 18 Windows loopback runs passed. Separate simulations
  exercised 18 reconnects, delayed and duplicated messages, loss and rollback.
  [Second-pass evidence](docs/polish-02.md) distinguishes the peer models.
- [x] M01 / M10 — Tested all six color shortcuts on both sides, Back within
  the palette selector, stage confirmation and bank loading. Both layouts
  passed 252 character and 77 match / pause audio checks apiece.
- [x] M07 / M09 — Restored the main menu heading layout. Seven languages
  passed isolated row checks. Integrated English and Spanish passed.
- [x] M01 / M07 / N02 — Tested swapped keyboard banks, P2 directional repeat,
  results shortcuts and the offline lobby assist editor.
- [x] M07 / M08 / M09 — 96,161 emulated reference checks across 17 scripts
  passed for inputs, tournaments, replay, progress, menus, credits and Gallery.
- [x] P03 — All 17 focused tests passed. The local visual review has 97
  captures under `build/polish-02/review/index.html`.
- [x] P01 / P03 — [Local check 02](docs/checkpoints/polish-02.json) passed
  181/181 Windows tests and 15 additional data01 checks. Staged and verified
  the application, runtime data, desktop shortcut and rollback copy.
- [x] P01 — Reproduced a Cairo panel-edge seam and verified reflection
  using the platform fixture and Cairo 1.18.6 on Windows.
- [x] P01 / P03 — [Local check 03](docs/checkpoints/polish-03.json) passed
  all 181 Windows tests with no skips after the Linux source change updated
  the shared build ID. Verified both data paths, the new executable and the
  desktop shortcut. The Steam executable and all 34 archive pairs retained
  their original SHA-256 hashes.
- [x] P01 / P03 — [Local check 04](docs/checkpoints/polish-04.json) passed
  181/181 with zero skips and four additional data01 checks. Repeated the
  129 Story, 26 Challenge and 116 lesson starts on both layouts. Verified
  the staged executable, archive pairs and desktop shortcut.
- [x] M06 — Reproduced Blocking finishing in 770 or 775 ticks on data02.
  The ordered lesson callbacks gave six identical 775-tick traces. The
  first 18 saved keyboard paths also matched across data01 and data02.
- [x] N01 / N02 — The Windows online, netplay input, replay UI and lesson
  tests passed on the first check 05 candidate. These include Escape while
  loading and a new agreement while the old connection finishes closing.
- [x] E06 / M06 — Verified actual throw breaks, three distinct pushblocks,
  six rolls and Big Band's aerial A-Train. The expanded run completed 13
  tutorials and seven trials with 93 named steps on each layout, with the
  same frame counts. [Checks and scope](docs/polish-05.md)
- [x] M05 / M08 / M10 — Reproduced an unsaved Challenge 7 win and an extra
  character selection track before Challenge 8. After the fixes, the selector
  retried the write, and each of 26 launches requested the expected music.
- [x] M07 / M08 / M09 — Isolated Controls profiles survived a failed read,
  Back, and explicit replacement with a backup. New recordings in an earlier
  free slot preserved the Replay Theater selection.
- [x] M03 / M10 — Traced all 18 Story routes across 205 scenes and 3,707
  dialogue callbacks per layout. Fight outcomes were supplied by the test.
- [x] P01 / P03 — [Local check 05](docs/checkpoints/polish-05.json) passed
  all 181 Windows tests and six extra data01 checks. Both layouts passed
  the Story and Challenge start comparisons, all 116 lesson starts and
  all 20 full keyboard paths. Verified the staged desktop executable.
- [x] M03 / M04 / M10 — [Credits checks](docs/polish-06.md) passed on both
  layouts. All 72 ending probes requested only the credits track on entry
  and one menu track on return. Verified 90 more ticks after each exit.
- [x] M06 / M07 / M09 — The Controls and replay hint changes were confined
  to their footers. In isolated renders the smaller lesson counters passed
  80 overlap cases. All 64 non-lesson counter samples stayed identical.
- [x] P01 / P03 — [Local check 06](docs/checkpoints/polish-06.json) passed
  181/181 Windows tests and six extra data01 checks. Both private launches
  responded and exited cleanly. The 20 keyboard routes retained their exact
  timing and credit totals. Verified the staged build and desktop shortcut.
- [x] M07 / M10 — [Main menu rendering](docs/polish-07.md) now uses the
  supplied city and spotlight animations. Both layouts agreed on 18 captures
  per build. Team size and fighter selection matched their prior images.
- [x] M10 — Both muted XAudio2 runs processed samples from 34 English and
  Japanese character banks, announcers, Story speech and music transitions.
- [x] P01 / P03 — [Local check 07](docs/checkpoints/polish-07.json) passed
  181/181 Windows tests and five extra data01 checks. Verified both launches,
  20 saved paths per layout, all 34 archive pairs and the desktop shortcut.
- [x] M06 / E06 — On the check 08 candidate, the keyboard test saved all
  19 opening tutorials and seven trials on each layout. Corrected the
  grounded stagger into Merry Go-Rilla and counted repeated rows across
  different objective lists. The two logs matched on all 167 steps.
- [x] M07 — Traced the original background guard on controller cancellation,
  acceptance and menu return. Checked 13 return and cancel paths on each
  data layout in an isolated build.
- [x] M06 / E07 — Both Windows data layouts saved Stunt Doubles at
  992 ticks and Double Snap at 4,358 in the expanded 28-path test.
  The lesson changes cover scripted point attacks and assist contact.
- [x] M07 / M09 / M10 — Confirmed a single remapped A press issued two
  Voice Settings previews on both layouts. The focused fix gives one
  preview on A, none on B, and preserves deliberate directional repeats.
- [x] M05 / M07 — On each layout all 26 Challenge fights reached a natural
  loss and returned to the right row. The CPU won 18 by KO and eight by
  timeout. Four retained result images matched across layouts.
- [ ] M05 / E08 — Compare the remaining Challenge 23 intro and active
  timing differences between direct and sequential entry at the same
  seed. Check low activity during timeouts and verify win paths.
- [ ] M06 / E06 — Retest Tutorial 20's air chain. Compare IPS and Drama
  on other characters, projectiles, throws, assists and team routes.
- [x] P01 / P03 — [Local check 08](docs/checkpoints/polish-08.json)
  passed all 183 Windows tests and ten additional data01 checks. The two
  new suite entries cover muted audio output and saved lesson paths.
  Both layouts agreed on 116 lesson starts and all 174 steps across
  28 saved paths. Verified 129 Story starts, 26 Challenge starts,
  the 34 archive pairs, both application launches and the desktop link.
  [Scope and limitations](docs/polish-08.md)
- [x] M06 — On both data layouts the next candidate completed Tutorials
  21 and 22 through the keyboard. Recorded 23 and 25 credited steps,
  respectively. A controlled comparison reproduced the dropped kick and
  showed that tracking the physical key through the lock restored it.
- [x] E08 / M05 — Isolated the Challenge 23 timing split to Lua update
  order. The ordered diagnostic matched the 4,737-tick run. All 26 losses
  and recorded frame counts matched on both layouts with the candidate.
- [x] P01 / P03 — [Candidate 09](docs/polish-09.md) passed the 183-test
  suite but failed the extended roster run. Held it back from desktop
  testing. Individually rerunning the cases skipped by the two failed
  workers left 215 matching cases per layout and one reproducible crash.
- [x] E05 / E07 — Reproduced the tag-in collision on tick 11,501. An
  isolated change deferred the hurt animation until both strikes had
  resolved. The four mirrored cases kept both hits and 11 ticks of hit
  stop each. The full fight reached timeout on both layouts.
- [x] M07 / M10 — Reproduced both double pause and double cancel with
  keyboard and P2 pad in Credits. In Gallery a second player could play
  the first song or cancel the dialog on the same tick it opened. All
  four failures reproduced on both layouts. Both repaired menus passed
  on each layout in isolated Windows tests.
- [x] E05 / E07 / E08 — The [integrated repair](docs/polish-10.md)
  completed the full Filia 5/0 fixture in 12,662 ticks. Both layouts
  finished 216 CPU matches each, with 184 knockouts and 32 timeouts
  across 1,655,478 ticks per layout. The frame traces matched across
  layouts and all 215 completed cases from 09 kept their exact traces.
- [x] M07 / M10 — Compared 17 menu images on both layouts. Matched
  all seven of the previous Gallery captures after restoring the same
  capture times in a separate test.
- [x] P01 / P03 — [Local check 10](docs/checkpoints/polish-10.json)
  passed 184/184 Windows tests with zero skips, ten extra data01 checks
  and both window launches. Each layout passed 129 Story and 26 Challenge
  start comparisons, 116 lesson starts and 30 saved keyboard paths with
  222 steps. Verified all 34 archive pairs, the installed executable,
  desktop shortcut and rollback copy.
- [x] M06 / E06 — The isolated lesson tests now count 37 credited rows in
  Tutorial 23, including two lists with the same labels. Both Windows
  layouts saved 31 keyboard paths and 259 steps.
- [x] M06 / M10 — Isolated close and distant IPS Bursts started on ticks
  259 and 1,155. The first connected. The second missed after the jump
  back. The Drama Burst started at tick 2,110. Its counter-hit control
  stayed at 190 Drama and produced no Burst.
- [x] M10 — All 19 private gauge captures matched on both data layouts.
  Each of four lesson impacts per layout issued one sound request,
  one parent spark and one lettering effect. The probe covered both
  sides and the ordinary lesson routes in Tutorials 21–24.
- [x] M07 / M10 — On both layouts two pads could undo a Versus pick
  or skip team size and add an unwanted cue. Keyboard and pad together
  could also answer Exit as it opened. The isolated fix passed all six
  input cases, including release and re-press, and the Story regression.
- [x] N02 / M10 — Reproduced a spectator replacement after the previous
  scene had finished loading. Both layouts left the old fight active
  during the next load and retained its audio. The earlier test covered
  a replacement immediately before loading finished.
- [x] M07 / M10 / N02 — Integrated the menu and spectator changes.
  A direct replacement stops old audio and clears voices without
  requesting the lobby track. The new scene starts one stage track and
  one intro. A plain rematch also leaves the lobby theme silent.
  [Focused results](docs/polish-12.md) cover 16 Windows test runs and
  both launches.
- [x] M03 / M07 / M09 / M10 — Compared 31 pairs of Gallery, settings
  and Story images. Matching animation times resolved the return screen.
  Substituting only Parasoul's decoded artwork in an isolated probe
  accounted for all 2,041 changed encounter pixels.
- [x] P01 / P03 — Staged [check 12](docs/checkpoints/polish-12.json)
  after 184/184 Windows tests and eleven extra data01 checks. Each layout
  passed 129 Story and 26 Challenge start comparisons, 116 lesson starts
  and 31 keyboard paths with 259 named steps through save and reload.
  All 216 CPU traces matched check 11. Verified the desktop link and
  the previous executable's backup.
- [x] M06 / M10 — The supplied executable changed the outgoing label's
  alpha independently of the strike. Checked 140 label and outline cases.
  In controlled renders the candidate preserves the red mark and fades
  in the extra row. All 30 pairs (local file `build/polish-12/scroll/renders.json`)
  matched across layouts. A long player-driven list still needs review.
- [x] M03 / M08 — Reproduced the failed BossMarie win in Marie's first
  Story fight. A separate data02 run after the fix passed all seven
  fights, a retry, the StoryMarie award at node 26, 64 credit pages and
  the post-credits return.
- [x] M03 / E05 — Reproduced a stuck recovery in Peacock's Story after
  a forward roll into walking. The focused fix passed walk, punch and
  neutral exit tests in both facings on both layouts.
- [x] M05 / E05 — Fixed the health cap used by Eliza's blood in enhanced
  encounters. Tested Challenge 23 (local file `build/polish-12/challenge-timing/notes.md`)
  alone and after 22 fights on each layout. Both paths now have 5,437
  active ticks. Their two different intros and pickup times remain.
- [ ] M03 / M05 — Replay the remaining Story routes and win Challenges
  using player inputs. Record saves, failures, retries and credits.
- [x] M06 / M10 — Focused keyboard runs saved 33 paths with 268 steps
  on each layout. Tutorial 20 accepted three defensive taps during hitstop.
  Tutorial 25 accepted the last guard-cancel frame and rejected the next
  in separate probes. The two [effect layers](docs/polish-13.md#tutorials-and-trials)
  now have the same center.
- [x] M03 / M08 — On the first recovery candidate with ordinary hit
  exits, 18 separate data02 profiles completed all 129 Story fights,
  1,152 credit pages and 18 awards. The trace list (local file `build/polish-13/first-story.json`)
  includes 64 losses and two wins by timeout.
- [x] M05 / M08 / M10 — Challenge 5 KO and Challenge 7 timeout wins
  passed through the selector on both layouts. Confirmed one stage
  track, the ordered announcements and the saved badge after a loss.
- [x] M07 / M09 / M10 / N02 — The [menu checks](docs/polish-13.md#input-and-sound-between-menus)
  prevent same-update restarts of Credits and Contributors, skipping
  Replay Theater, closing Controls or submitting an unseen connection
  form. Verification uses simulated devices and no network worker.
- [x] M03 / M08 — The paired [Story logs](docs/polish-13.md#paired-route-evidence)
  now match across layouts for 129 wins, 60 losses, 18 saved awards,
  1,152 credit pages and all eight post-credits scenes. The comparison
  combines two documented recovery revisions.
- [x] M05 — Verified 32 paired Challenge fights per layout. The test
  profiles retained clears for 2, 3, 4, 5, 7, 14, 23 and 26.
- [x] E05 / P03 — Compared 26 roll exits for Peacock with the
  [original command scan](docs/polish-13.md#command-timing-and-cpu-matches).
  Target moves, current records and remaining durations matched.
- [x] E05 / M05 — A slide in Challenge 23 left a pending heavy kick
  from an interrupted move. A single tap now stays on the first kick.
  Both layouts passed held and fresh presses in both directions and
  cleared the stale command on roll exits into walking and attacking.
- [x] M03 / M04 / M10 — The input probes (local file `build/polish-13/narrative-audio/findings.md`)
  reproduced and repaired 17 skipped lines, eight premature credits
  exits and eight lost epilogues per layout. Tested overlapping Start
  and Back at the last Story and Arcade result screens separately.
- [x] M03 / M08 — The [keyboard runner](scripts/play-story.py)
  reached 129 victories, 57 retries, 18 awards, 1,152 credit pages
  and eight epilogues per layout in check 14. The runner uses
  Start to skip dialogue.
- [x] M08 / M09 — The profile probes (local file `build/polish-14/profiles/audit.md`)
  retained eight Gallery views during retry and preserved settings
  after a startup read lock. Two oversized updates failed without
  replacing readable files. Lesson, Challenge and Replay retries
  passed three cycles of obstructed storage in isolated tests.
- [x] M04 / M05 / M10 — Seven extra pause requests per layout fell
  to zero after returning to Character Select or reloading fixed teams.
  Fourteen natural-loss pairs checked retry input and announcements.
  See the [audio results](docs/polish-14.md#pause-and-retry-audio).
- [x] E05 / M05 — In [Challenge 22](docs/polish-14.md#challenge-22),
  Eliza's strike no longer reduces her own enhanced health to 14,300.
  The earlier apparent win now ends in a loss with the same inputs.
- [x] M06 — Filia's Specials path credited 19 objectives and saved at
  tick 4,645 on each layout.
- [x] M03 / M10 — A [separate renderer](docs/polish-14.md#separate-visual-candidate)
  corrected Hungern's font page and coordinates. Compared 18 rendered
  lines with 28 symbols per layout. All image pairs matched.
- [x] M04 / M05 / M08 / M10 — Both layouts [completed Arcade and
  Survival](docs/polish-15.md#arcade-and-survival) on Sleepwalk with
  three Filias. Checked all 36 health transfers, both loop restarts,
  220 announcer requests, four awards and two credit sequences.
- [x] M04 / M05 / M10 — [Give Up](docs/polish-15.md#leaving-a-run)
  waits for a fresh press. Overlapping input no longer restarts Arcade
  or Survival and requests the selection track after leaving the mode.
- [x] M05 — The [reserve and projectile probes](docs/polish-15.md#challenge-damage)
  protected forbidden contacts and retained permitted hits. Covered
  both data layouts and positive and negative controls.
- [x] M06 — All 18 first trials and the first 27 tutorials saved in
  a combined data02 run. The 11 [added trials](docs/polish-15.md#first-trials)
  reloaded after 53 steps and 7,132 ticks on each layout separately.
- [x] M03 / M09 / M10 — [Dialogue](docs/polish-15.md#story-frames)
  passed 25,949 caption checks per layout, including 844 cinematic
  lines per language. Reviewed 196 image pairs. A single differing
  supplied texture accounts for all seven unequal frames. The two
  German captions and the missing neutral portrait have local repairs.
- [x] M07 / M09 / M10 — A [Settings transition](docs/polish-15.md#settings-from-the-main-menu)
  no longer saves a zero master volume on entry. An overlapping confirm
  on the announcer row previews once and an orphan repeat is ignored.
- [x] M07 / M09 / M10 — [Pause and Help](docs/polish-16.md#pause-and-help)
  passed 120 isolated device states per layout in Training and local
  Versus. No accidental master mutes, Controls saves or early exits.
- [x] P03 — [Local check 15](docs/checkpoints/polish-15.json)
  passed 184 Windows tests and 18 additional data01 checks. Verified
  both window launches, the 15-scene benchmark, Play Latest and rollback.
- [x] E08 / M03 / M06 — Both layouts agreed on the 18 Story routes,
  45 saved paths, 340 steps and 216 CPU traces. Switching off the
  two capture fixes [reproduced the 13 changed matches and one
  changed route](docs/polish-15.md#paired-playthroughs).
- [x] M03 / M07 / M10 — The isolated [Story retry](docs/polish-16.md#story-retry)
  test passed 17 cases per layout. A [recorded match](docs/polish-16.md#replay-theater)
  with two Filias on one team played all 3,961 frames. Five short
  keyboard actions work. The [Gallery tests](docs/polish-16.md#gallery-failures)
  recovered from three missing-asset failures per layout.
- [x] N02 / P01 — [Windows lobby cancellation](docs/polish-16.md#cancelling-online-play)
  passed 12 isolated states per layout with synthetic input. No real
  services were used. Native Linux remains open.
- [x] M05 / M06 — [Tutorials 28–31](docs/polish-16.md#tutorials-and-restrictions)
  saved 78 steps in isolated runs. The paired recovery tests prevented
  80 prohibited specials in 288 cases per layout.
- [x] M04 / P01 — [Win32 memory](docs/polish-16.md#win32-memory) fell
  from 3.74 to 1.40 GiB in the isolated Arcade route on both layouts.
  Four rendered frames still differ from x64.
- [x] P03 — [Local check 16](docs/checkpoints/polish-16.json) passed
  184 Windows tests and 22 extra checks. Both layouts agreed on 18 Story
  routes, 216 CPU results and 49 saved lesson runs with 418 steps.
  Keyboard runs won 19 Challenges in 114 attempts per layout. The desktop
  shortcut and the previous executable were verified.
- [x] M10 — A [Boss Marie rematch](docs/polish-17.md#repeated-boss-voice)
  reproduced 170 hurt voice requests for one hit. The isolated correction
  produced one. A muted Windows test checked the two intended layers.
- [x] M07 / M09 — [Gallery, Replay and Controls](docs/polish-17.md#gallery-replay-theater-and-controls)
  accepted short taps in the private builds. Configured keys survived reload.
- [x] M02 / M08 — The [Training](docs/polish-17.md#training) and
  [save recovery](docs/polish-17.md#progress-recovery) checks passed
  with disposable profiles. Controller inputs were simulated.
- [x] M05 — [Challenges 12, 25 and 26](docs/polish-17.md#new-challenge-wins)
  passed on both layouts with keyboard input, matched state logs and
  separately reloaded clears. The old path to 26 no longer won.
- [x] M03 / E08 — Both layouts agreed on the [18 Story routes and
  216 CPU matches](docs/polish-17.md#full-routes). Boss encounters
  account for all 16 initial changes to the Story traces.
- [ ] M10 — Verify Umbrella’s Hunger tier after capture and recovery.
  The audio probe found 84 consecutive requests for the same sound.
- [x] P03 — [Local check 17](docs/checkpoints/polish-17.json) passed
  184 Windows tests and 22 additional checks. The desktop shortcut uses
  the verified executable and the previous version is retained.
- [x] M05 / M06 — Both layouts won 21 Challenges in 124 attempts and
  [saved 52 lessons](docs/lesson-coverage.md) across 499 steps. The 49
  previous paths kept their completion times.
- [x] M05 / M06 — The five Challenge wins missing here and two more
  tutorial saves passed on check 18. See check 19 for current coverage.
- [x] P03 — [Local check 14](docs/checkpoints/polish-14.json)
  passed 184 Windows tests, 16 additional checks on data01, the
  15-scene benchmark and launch checks on both layouts. Verified Play
  Latest and the previous desktop build.
- [x] E08 / M03 / M06 — The two layouts agreed on all 18 [Story
  routes](docs/polish-14.md#complete-story-fights), 34 saved paths
  with 287 objectives and all 216 CPU traces. Eight changed from
  check 13. [Paired reruns](docs/polish-14.md#cpu-recovery)
  reproduced each old trace by retaining one pending command.
- [ ] P01 — Verify Linux load timing, extra controller buttons and
  title-screen mouse handling in a native build.
- [x] P01 / P03 — [Local check 13](docs/checkpoints/polish-13.json)
  passed 184/184 Windows tests with zero skips and eleven extra data01
  checks. Both layouts matched the original at 129 Story and 26
  Challenge starts, loaded 116 lessons and saved 33 keyboard paths
  with 268 objectives. All 216 CPU frame logs matched across layouts.
  Verified both launches, the desktop shortcut, the rollback copy,
  the Steam executable and 34 archive pairs.
- [x] M06 / M10 — Compared both players' gauge regions across 16 pairs
  of lesson captures (local file `build/polish-11/review/index.html`). All matched.
  Traced differences in the portrait, costume and 17-hit caption to
  the supplied data layouts. Preserved both versions.
- [x] P01 / P03 — [Local check 11](docs/checkpoints/polish-11.json)
  passed 184/184 Windows tests with zero skips and eleven extra data01
  checks. Each layout passed 129 Story and 26 Challenge start comparisons,
  116 lesson starts and 31 keyboard paths through save and reload. All
  259 steps matched. The 216 CPU match traces per layout matched check 10.
  Verified both window launches, 34 archive pairs, the Steam executable,
  desktop shortcut and rollback copy.
- [ ] P01 / P04 — Run `scripts/test-linux-assets.sh --whole-game` on a native
  Linux host and verify live graphics, controllers and audio.

The repository's
[first-page checklist](README.md#completion-checklist) summarizes this document.
This is a feature/evidence audit, not a percentage derived from recovered
function counts. Historical notes under `docs/` retain their original dates;
older statements about deferred multiplayer or neutral AI are superseded by
[multiplayer](docs/multiplayer.md) and [original AI](docs/original-ai.md).

## What done means

- [ ] Every supported original mode completes without placeholder continuation.
- [ ] All 18 fighters and supported teams meet the combat comparison matrix.
- [ ] CPU opponents receive equivalent engine state and behave correctly across difficulties.
- [ ] Menus, presentation, settings, local saves and progression meet their acceptance criteria.
- [ ] Steam-free online play is reliable and deterministic across Windows/Linux.
- [ ] Both packaged platforms pass release checks, with outstanding blockers resolved.

Behavioral compatibility is the target; copying every internal function or
memory layout is unnecessary. Steam accounts, friends/invites, transport and
matchmaking services, achievements, cloud saves, Steam Input-specific setup and
retail-client interoperability are excluded. Controller input itself is included.
No original assets are redistributed.

## Status definitions

| Status | Meaning |
| --- | --- |
| Verified, bounded | A named behavior has reference-backed checks within an explicit scope. It does not certify the whole subsystem. |
| Implemented, unverified | Code and an accessible flow exist; full original-game equivalence or platform coverage has not been demonstrated. |
| Partial | A working subset exists with known missing behavior or remaining parity work. |
| Missing | The original user-facing flow is not implemented in this preview. |

Only a completed, specifically worded milestone gets a checked box. A test's
existence is not proof it passed in the current release. Asset-free CI cannot
validate full fights against original assets.

The [first quick-win batch](docs/completion-quick-wins.md) closes eight bounded
Controls, persistence, Help, data-layout and delivery milestones. It verifies
seven existing-behavior items and repairs two host input paths within the eighth.
The post-Preview-12 repair passed seven focused Windows tests and four additional
depot test executions. These checks do not close any whole subsystem below.

- [x] **Help Controller Remap (development, Q09)** — The authored screen handles
  two keyboard banks and five physical pad slots, including confirm/cancel and
  shared menu/gameplay routing. [Reference and acceptance](docs/controller-remap.md):
  5,148 native cases with zero mismatches, eight focused Windows tests and four
  depot executions. Hardware, Linux and other original entry contexts remain open.

- [x] **Offline pause Controls (development, Q10)** — Shared owner-aware entry,
  binding capture/save, untouched-pane closure and seven-frame exit are checked.
  [Reference and acceptance](docs/controls-contexts.md): 7,920 native cases with
  zero mismatches, thirteen focused Windows tests and eight depot executions.
  See Q11/Q12 below for the follow-on Help/settings work; other entry contexts
  and broad acceptance remain open.

- [x] **Original in-game How to Play (development, Q11)** — Authored artwork,
  localization, release gate, combined accept/cancel and five-frame return.
- [x] **Paused Settings (development, Q12)** — Original eight-row page, scoped
  defaults, persistence and return without changing the enclosing encounter.
  The [shared reference and acceptance](docs/ingame-help-settings.md) records
  13,290 matching native cases, 169/169 Windows CTests and eight depot executions.
  Full original presentation, hardware, Linux and the broad gates remain open.

- [x] **Local two-player Controller Choice (development, Q13)** — Both Local
  Versus and Tournament require both assignments before entering character
  select; cancel and simultaneous accept/cancel preserve the original order.
- [x] **Tournament setup and rules (development, Q14)** — Forced two-player
  button check, fixed round/clock overrides, twenty-frame configured Start
  hold, reselection and the original Controller Choice return loop are checked.
  The [shared reference and acceptance](docs/tournament-mode.md) records
  19,360 matching native cases, sixteen separate native return traces,
  170/170 Windows CTests and four additional depot executions. Full original
  select/pause timing, hold-progress artwork, hardware and Linux remain open.

- [x] **Completion records (development, Q15)** — Marked Story, Arcade and
  Survival victories persist to host-owned storage, preserve unknown records
  and retry failed saves. [Reference and acceptance](docs/gallery-progression.md):
  172/172 Windows CTests, six depot executions and 17,920 matching native
  comparisons across the writer and Gallery parsing foundation. Gallery's
  screen and viewed-state writer are added by Q17 below; Q16 adds the full-unlock consumer.

- [x] **Marie 300% route and isolated Gallery movies (development, Q16)** — The
  original Extras TOC reaches intro, boss fight, loss/retry, ending and credits;
  its full-unlock records persist. All 181 Gallery movies traverse independently.
  [Reference and acceptance](docs/gallery-routes.md): nine focused CTests, four
  depot executions and 18,496 matching native comparisons. Two existing host
  repairs and one local original-script patch are counted separately. Gallery's
  browser/viewer are added by Q17 below; notification artwork remains open.

- [x] **Official Art Gallery (development, Q17)** — Browse all 36 categories,
  view 930 full-size images, play isolated movies, choose among 49 BGM entries,
  and retain viewed progress and movie-return selection.
  [Reference and acceptance](docs/gallery-ui.md): 175/175 Windows CTests, six
  depot executions and 22,538 matching native comparisons. One new flow and
  four components are separate from existing verification and two intentional
  original-behavior corrections. Full presentation timing remains open.

- [x] **Replay file/control foundation (development, Q18)** — Four recovered
  components and paired-file storage pass one focused CTest and 9,273 matching
  native comparisons. [Reference and scope](docs/replay-foundation.md).
  Live recording/playback now have [development evidence](docs/replay-foundation.md).
  [Replay Theater integration](docs/replay-ui.md) now adds a reachable flow.
  Its wider acceptance remains unfinished; Q18 does not close M07.

## Engine and combat

| ID | Status | Current evidence | Completion requirement |
| --- | --- | --- | --- |
| E01 | Verified, bounded | [Archive reader](src/gfs.cpp), [FOIT reader](src/foit.cpp), [asset resolution](src/sprite_asset.cpp) load local original data. | Preserve validated bounds/format behavior and exercise both supported depot layouts; reject corrupt data safely. |
| E02 | Verified, bounded | [Movement audit](docs/character-movement.md) and [landing checks](docs/jump-landings.md). | Verify collision-clipped movement, state changes, facing, stage edges and all character exceptions in full matches. |
| E03 | Verified, bounded | [Damage arithmetic](docs/damage-scaling.md), [capture](docs/beowulf-function-parity.md), [capture tests](tests/foit_capture_test.cpp). | Finish per-record ordering/proration, lethal settlement, fractional transfers and all team/difficulty factors. |
| E04 | Partial | [Script evaluator](src/foit_script.cpp), [playback](src/cerebella.hpp), [contact state](src/foit_script.hpp). [Script flags](docs/script-flags.md) include captured and last-contact word writes. The Windows comparison runner matched 39,008 dispatcher cases. Missing optional operands remain explicit. | Inventory and resolve required engine operands, callbacks, related entities and scheduling behavior for every supported move. |
| E05 | Partial | [Combat/input host](src/main_menu.cpp), [live test suite](tests/). | Compare normals, specials, supers, cancel windows, buffering/negative edges, collision and hit/block outcomes in both facings and air/ground states. |
| E06 | Partial | Throws, captures, guard, pushblock, tech and burst paths exist. | Original-reference coverage for defense, IPS/undizzy, armor, invulnerability, recovery, corner and simultaneous-contact edge cases. |
| E07 | Partial | Local Versus supports teams, assists, tags, [team supers](docs/projectiles-and-menu-2026-12-14.md#team-supers), rounds, KO/timeouts and rematches. See [mode notes](docs/project.md#local-versus-match-flow-2026-11-27). | Exhaustive solo/team ratios, DHC/alpha counters, incoming, double KO, draw/tiebreaker and resource behavior. |
| E08 | Verified, bounded | [AI acceptance](docs/ai-completion-handoff.md): 216/216 full host fights across all 18 fighters, six difficulties and both orientations; 224 original API cases; 30 local script-patch families; rollback checks. | Full-match retail comparisons, remaining unconsumed entity fields, and wider decision coverage remain separate. Boss/debug/tutorial scripting is not certified by this CPU matrix. |


- [x] **Local Versus results menu** — Select rematch, character select, direct stage change or main menu. The [Windows tests](docs/encounter-comparison.md#local-versus) cover keyboard and controller input, canceling a stage change, and retaining palettes.
- [ ] **Hit recovery and wall bounce** — Match the retail stun update order and route ordinary wall-bounce hits through the authored impact, rebound and fall. [Retail function and move-record comparison](docs/character-follow-up.md#hit-recovery-and-wall-bounce-comparison).

## Characters

Current destination status: **1,630 active verified + 14 original-inactive +
0 unresolved = 1,644 residual destinations accounted for**. The corrected
gameplay checkpoint passed **164/164 tests** and **216/216 bot matches**.
The final Controls integration build separately passed **165/165 tests**
([current evidence](docs/remake-completion.md)). Its source/binary pin remains
separate from the earlier bot matrix and frozen-combat comparison receipts. The [current character audit](docs/character-completion-audit.md)
reconciles these results with the six wider acceptance workstreams. The
older per-character notes below retain historical scopes; do not count them
as current missing implementations without checking the later evidence.

The [per-character verification queue](CHARACTER_PARITY.md) tracks the
bounded first pass and outstanding cases. Full character acceptance below
also requires the remaining engine, presentation and team checks.

The [17-agent character pass](docs/roster-character-agents.md) records the
December 26 fixes and their original comparisons. Its
[W57 checkpoint](docs/roster-w57-checkpoint.md) retains the separate combat,
focused regression and broader acceptance results.

- [x] **Windows x64 live collision and team regression audit** — All 18 character suites and seven shared checks passed. Verified selected live hits, whiffs, captures, tags, assists, reserve entry and rollback. [Coverage and open cases](docs/character-follow-up.md#live-collision-and-team-audit).
- [x] **Simultaneous grounded jab trade** — Both Filias take damage on the same tick in both orientations. Lethal trades eliminate both fighters.
- [x] **Counter damage and trade replay** — [648 standing attack sequences](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades) cover all 18 mirror matches in both directions. Check full match timing separately.
- [x] **Mirrored light Napalm Shot clash** — In the 1,000-unit fixture both shots set tears on contact. The [clash comparison](docs/projectiles-and-menu-2026-12-14.md#projectile-clashes) matched 1,624 ordered tests, including passes above or below other projectiles.
- [x] **Meter on hit and block** — [3,780 samples](docs/projectiles-and-menu-2026-12-14.md#meter-on-hit-and-block) matched the original record calculations for both teams across the 18 defenders.
- [x] **Umbrella s.HK contact** — [Standing heavy kick](docs/projectiles-and-menu-2026-12-14.md#umbrella) produced 136 catches and 44 misses in 180 scenarios against all 18 defenders. Replaying from the leap reproduced the tracked state in each case.
- [x] **Point fighter separation** — The [native comparison](docs/projectiles-and-menu-2026-12-14.md#point-fighter-separation) matched 5,184 pairs of body corrections. A separate 8,640 horizontal motion samples compared the final X and signed correction. Captures, assist weighting and full stage interactions remain open.
- [x] **Standing LP into MP** — [3,080 input decisions](docs/projectiles-and-menu-2026-12-14.md#light-punch-into-medium-punch) agreed with the original matcher using each fighter's link and the contact tick observed in Training.
- [x] **Projectile edge flags** — [48,864 paired decisions](docs/projectiles-and-menu-2026-12-14.md#projectile-boundaries) matched the original for 1,018 child definitions. The same test compares all 512 combinations of the contact flags and relative team.
- [x] **Grounded projectile reactions** — [44 contacts](docs/projectiles-and-menu-2026-12-14.md#grounded-projectile-reactions) matched the original for facing, horizontal impulse, victim hitstop, stun and damage or chip.
- [x] **Contact protection** — The [class and projectile checks](docs/projectiles-and-menu-2026-12-14.md#contact-protection) agreed for 196,608 combinations of the two bytes and three projectile states.
- [x] **Diamond Deflector** — [416 input trials](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector) cover Bang, two George variants, seven small items and three Napalm Shot strengths.
- [x] **Filia to Robo-Fortune DHC regression** — The [Gregor follow-up](docs/combat-runtime-2026-12-14.md#cancel-conditions) switches to Robo-Fortune and spends the second bar. The retail cancel window still needs measurement.
- [x] **Reserve super commands** — The [roster comparison](docs/projectiles-and-menu-2026-12-14.md#team-supers) covers 11,448 inputs, 72 live handoffs and 1,512 position and velocity samples.
- [x] **Input after a jump** — The [landing comparison](docs/projectiles-and-menu-2026-12-14.md#landing-inputs) covers 7,560 decisions across the roster, with 432 held inputs and eight additional throw replays.
- [x] **Air attacks on descent** — The [floor comparison](docs/projectiles-and-menu-2026-12-14.md#air-attacks-at-the-floor) covers 108 jumping normals across 1,296 approaches and 38,896 stage contact cases.
- [x] **Landing-frame capture** — The [s.HK comparison](docs/projectiles-and-menu-2026-12-14.md#landing-frame-capture) checked 356 standing setups across 18 opponents. The original selected the same catch or miss on each attempt.
- [x] **Kick tears** — [Launch and flight](docs/projectiles-and-menu-2026-12-14.md#napalm-toss-flight) agreed for 72 throws with integer and fractional positions.
- [x] **Circular inputs** — [Four fighters](docs/projectiles-and-menu-2026-12-14.md#circular-inputs) matched 4,096 direction samples and 16,632 standing commands.
- [x] **Fukua’s five-bar grab** — [72 successful trials](docs/projectiles-and-menu-2026-12-14.md#fukuas-five-bar-throw) cover the timed capture, controlled drop, release, flight and landing hit against all 18 fighters. Corner behavior remains open.
- [ ] **Full roster acceptance** — Verify remaining move and team combinations, including other DHC routes, asymmetric projectile trades and matched retail recordings of the crossover routes.


See the [fighter progress table](RECOMP_TASKS.md#fighter-progress) for
the latest verified command counts and the next check for each fighter.
All 18 playable adapters are present. **None is marked fully retail-equivalent.**
Each row also requires E02–E08, move-by-move reference checks, team interactions,
both facings, input paths, resource boundaries and deterministic replay. The
specific remaining work below comes from source TODOs and existing audits;
absence of a named TODO is not evidence that a character is finished.

| Character | Status | Evidence / known remaining work |
| --- | --- | --- |
| Filia | Partial | [622 first-pass combat comparisons](docs/filia-comparison.md) covering 99,792 ticks, including movement, defense, throws, cancels and supers. [Gregor trades](docs/projectiles-and-menu-2026-12-14.md#gregor-trades) matched 144 incoming responses. [Gregor’s last hit and wall response](docs/projectiles-and-menu-2026-12-14.md#gregor-and-the-wall-rebound) matched 48 launches against Robo-Fortune. [Team checks](docs/filia-inventory.md) cover selection, outgoing tags, 54 named assist cases, 12 reserve throw contacts and 48 assist strikes in mirrors. Full match timing, incoming assist travel and interruptions remain open. |
| Cerebella | Partial | [Hitboxes](docs/cerebella-hitboxes.md), [visibility](docs/visibility-and-hud-border.md), [Diamond Deflector](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector), [adapter](src/cerebella.hpp). Full callbacks and team/defensive parity remain. |
| Peacock | Partial | [Combat checks](tests/peacock_moves_test.cpp) cover the projectile families, charged items, Argus and Lenny. Further clash, reflection, assist and team checks remain. |
| Parasoul | Partial | [Combat checks](tests/parasoul_moves_test.cpp) cover the six kick tosses, shot clashes and Egret Charge edges. [Charge timing](docs/projectiles-and-menu-2026-12-14.md#charge-timing) covers 9 moves. [Set tear ignition](docs/projectiles-and-menu-2026-12-14.md#set-tear-ignition) matched 140 focused trials. Verify reflection, supers and teams. |
| Ms. Fortune | Partial | [Head audit](docs/msfortune-audit-2026-12-03.md). Not every original head collision/callback or full-match behavior is recovered. |
| Painwheel | Partial | [Adapter](src/painwheel.hpp), [combat checks](tests/painwheel_moves_test.cpp). [Hatred Guard](docs/projectiles-and-menu-2026-12-14.md#armor-and-return-damage) matched the tested armor and return strikes. Check flight cancels, multi-target attacks and teams. |
| Valentine | Partial | [Adapter](src/valentine.hpp), [combat checks](tests/valentine_moves_test.cpp). [Revival and Countervenom](docs/projectiles-and-menu-2026-12-14.md#valentines-revival-and-counter) cover both reserve slots and point and assist strikes. Check additional projectiles, unusual knockout poses and other callbacks. |
| Squigly | Partial | [Adapter](src/squigly.hpp), [combat checks](tests/squigly_moves_test.cpp). Full charge/stance, command, super and team parity remains. |
| Fukua | Partial | [Five-bar throw](docs/projectiles-and-menu-2026-12-14.md#fukuas-five-bar-throw), [adapter](src/fukua.hpp). Check corners, shadow health drain and refund, armor, invulnerability and team behavior. |
| Double | Partial | [Adapter](src/double.hpp), [Nightmare Legion and Moai](docs/projectiles-and-menu-2026-12-14.md#doubles-transformations) use their authored links. Verify delayed projectile clashes, team transitions and all remaining callbacks. |
| Big Band | Partial | [Adapter](src/bigband.hpp), [combat checks](tests/bigband_moves_test.cpp). [Manual and Training parries](docs/projectiles-and-menu-2026-12-14.md#big-band-parries) match the original response calculations on 124 contacts. The [five-bar move](docs/projectiles-and-menu-2026-12-14.md#big-bands-five-bar-move) matched 40 releases in focused tests. The [armor responses](docs/projectiles-and-menu-2026-12-14.md#armor-and-return-damage) matched 22 move records. Check full input windows, presentation and teams. |
| Eliza | Partial | [Adapter](src/eliza.hpp). [Ground blood collection and Vampire healing](docs/character-follow-up.md) have focused tests. Natural pool creation, complete Vampire mode, reserve and team callbacks still need comparison. |
| Beowulf | Partial | [Bounded native probes](docs/beowulf-function-parity.md), [reference route](docs/beowulf-reference.md). Pin/referee, complete EX/regrab, Hype HUD/announcer and exact reference route remain. The recorded combat and intro checks now pass locally; see [combat follow-up](docs/combat-failures-2026-12-13.md) and [presentation validation](docs/presentation.md). |
| Robo-Fortune | Partial | [Adapter](src/robofortune.hpp), [combat checks](tests/robofortune_moves_test.cpp). Complete headrone, beam, resource and team interaction parity remains. |
| Annie | Partial | [Adapter](src/annie.hpp), [combat checks](tests/annie_moves_test.cpp). Team/DHC callbacks and dedicated Star Power HUD verification remain. |
| Umbrella | Partial | [Training Hunger settings](docs/character-follow-up.md) drive the manager. The [moving catches](docs/projectiles-and-menu-2026-12-14.md#attacker-hitstop-and-moving-catches), [standing HK](docs/projectiles-and-menu-2026-12-14.md#umbrella) and [jumping HP](docs/combat-failures-2026-12-13.md) checks exercise hits and whiffs. [Bubble attacks, jumps and Wish Maker](docs/projectiles-and-menu-2026-12-14.md#bobblin-bubble-and-bubble-jump) cover selected routes. [Return tags](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag) cover bubble recasts. Simultaneous bubbles, reflection and full Hunger HUD parity remain. |
| Marie | Partial | [Playable adapter](src/marie.hpp). [Dust Bunny](docs/projectiles-and-menu-2026-12-14.md#maries-dust-bunny) matched 96 tosses through removal and 48 follow-up scenarios in focused checks. Check Mortuary Charge, armor, reflection and team supers. |
| Black Dahlia | Partial | [Adapter](src/blackdahlia.hpp), [combat checks](tests/blackdahlia_moves_test.cpp). [Barrel launches](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers) now use the original signal. Counter, empower, secondary projectile interactions, reserve ammunition, full active-ammunition presentation and team supers remain open. |

## Modes and user-facing systems

- [x] **M04/M05 route rules** — The Windows development build passed the nine-fight Arcade route and two full Survival loops with the fight 10 modifiers, Boss Marie at fight 18, health recovery and KO revival.
- [ ] **M04/M05 gameplay and release** — Resolve the Win32 allocation failure, verify Linux gameplay and compare full encounters, presentation and progression against the original.

On 13 December 2026, Windows Release tests on local base `d0d5d25` with pending script changes passed `arcade-run` and `bossmarie-data` on Win32 and x64. The x64 `arcade-moves` test also passed boss phases, KO, retry, credits and the Survival loop. The Win32 `arcade-moves` run reported `bad allocation` after both boss phase transitions. Route tests use controlled outcomes. Preview 7 uses x64 on Windows. The [check 16 Win32 runs](docs/polish-16.md#win32-memory) passed that controlled route and reduced peak memory use. Full Win32 coverage remains open.

| ID | Status | Current behavior | Completion requirement |
| --- | --- | --- | --- |
| M01 | Partial | Local Versus includes a four-option results menu with direct stage changes. | Complete original rules and all round and team edge cases in E07. |
| M02 | Partial | Training has dummy settings, recording/playback, CPU, command lists, state save/load and overlays. | Complete every supported setting, reversal/playback condition, display and original training behavior. |
| M03 | Partial | [All 129 Story fights](docs/encounter-comparison.md#story) start, including 19 BossMarie appearances and six other modified encounters. A loss or draw offers a retry. [Keyboard runs](docs/polish-14.md#complete-story-fights) completed all 18 routes on Windows. | Compare complete fights, boss behavior, team scaling, progression, encounter overrides and presentation timing. |
| M04 | Partial | Local Arcade loads eight random fights, original BossMarie and credits; retry retains the encounter. [Evidence and scope](docs/arcade-endless.md). | Complete retail match/presentation, random eligibility/order and progression/record parity, including Linux asset-backed verification. |
| M05 | Partial | [Survival](docs/arcade-endless.md) loops after BossMarie. The local build also includes CPU Quick Match, [all 26 challenges](docs/encounter-comparison.md#challenges) and the [original Marie 300% Extras route](docs/gallery-routes.md). [Keyboard playthroughs](docs/challenge-coverage.md) cover wins and saved badges for all 26 Challenges. | Verify remaining Survival and Challenge rule boundaries, alternative teams, results and records. |
| M06 | Partial | [Preview 8 lesson runtime](docs/lessons-and-quick-match.md) loads 44 tutorials and 72 trials. [Keyboard runs](docs/lesson-coverage.md) cover 39 tutorials and 18 trials, including progress reload. | Verify remaining objectives and opponents, assist and move restrictions, presentation, resets, progression and Linux gameplay. |
| M07 | Partial | Title/main menu, selections, settings, Credits, all 19 Help command lists, the 23-row Controls editor, offline pause Controls, Help Controller Remap, [authored in-game Help/paused Settings](docs/ingame-help-settings.md), [bounded Tournament setup/rules with Local Controller Choice](docs/tournament-mode.md), [Official Art Gallery](docs/gallery-ui.md) and development [Replay Theater](docs/replay-ui.md) are reachable. None of the five initially inaccessible menu flows remain unavailable; full Replay Theater acceptance is open. | Finish replay online recording/compatibility, original select/pause presentation, remaining Controls/controller-choice entry contexts and full presentation/platform acceptance. |
| M08 | Partial | Settings, Controls profiles, lesson/challenge wins and [Story/Arcade completion records](docs/gallery-progression.md) use host-owned files. [Gallery unlocks and viewed progress](docs/gallery-ui.md), migration, transactional reload and [failed saves](docs/polish-14.md#saving-and-retrying) have bounded checks. | Complete progression, unlocks, records, migration and failure handling. Original save compatibility remains unverified. |
| M09 | Partial | [Original settings](docs/original-settings.md), voices, video options and localization consumers exist. [Startup read failures](docs/polish-14.md#saving-and-retrying) preserve saved options. | Exercise every supported consumer, platform mode switch and translated layout against original behavior. |
| M10 | Partial | Original sprites/stages, HUD, portraits, effects, super cut-ins, music/voices and announcers render/play. [Active Hunger/ammunition displays and normal/Perfect round-end artwork](docs/presentation.md) are implemented. [Retry tests](docs/polish-14.md#pause-and-retry-audio) cover overlapping inputs and pause sounds. | Finish camera/effect/UI timing, specialized resources/HUDs, audio edge cases and text/font/presentation parity. |

- [x] **New Meridian Boardwalk spectators** — Background characters render at left, center and right camera positions on Windows hardware and software renderers. [Stage audit](docs/character-follow-up.md#new-meridian-boardwalk-spectators).
- [x] **Help Movelist navigation, Windows x64** — The Help action opens all 19 installed command lists without starting a fight. Keyboard navigation, controller open/back and return-to-Help checks passed; rendered pages were inspected. [Evidence and remaining presentation/platform scope](docs/non-gameplay-completion.md#movelist-validation).
- [x] **Credits and Contributors navigation, Windows x64 development build** — Both original catalogs use recovered layouts and scrolling callbacks. Pause/resume, held actions, controller priority, all 422 page preparations, menu return and story-route handoff passed on both installed data layouts. [Evidence and remaining timing/platform scope](docs/non-gameplay-completion.md#credits-runtime-integration).
- [ ] **New Meridian Boardwalk skeletal scenery** — Verify wheel and other joint-driven scenery placement and animation against retail.

## Steam-free online play

| ID | Status | Current evidence | Completion requirement |
| --- | --- | --- | --- |
| N01 | Verified, bounded | [Recovered packet functions](docs/original-netplay-protocol.md), packet vectors and GGPO rollback tests. | Preserve protocol checks while validating real match convergence for all supported simulation behavior. |
| N02 | Implemented, unverified | [Lobbies, quick match, chat, challenger queue, spectators and rematches](docs/multiplayer.md); real two-process/late-spectator fixtures. | Real-network soak testing, latency/loss stalls, disconnect/rejoin behavior and all teams/characters. The temporary TCP relay retains head-of-line blocking. |
| N03 | Partial | Build/data compatibility checks, synchronized seed/rules and confirmed-frame checksums exist. | Windows↔Linux determinism with identical original assets and broad full-match coverage. CI does not contain those assets. |
| N04 | Implemented, unverified | [Standalone Linux/Windows host releases](https://github.com/Anonnie04/skullgirls-rough-cut-host/releases). | Validate the intended public deployment/load profile and document operational limits. GitHub hosts downloads, not a running public game server. |

## Platforms and release acceptance

| ID | Status | Evidence | Completion requirement |
| --- | --- | --- | --- |
| P01 | Implemented, unverified | Windows Direct3D/SDL3 input and Linux OpenGL/SDL2 input, shared simulation. | Asset-backed controller, rendering, audio and performance checks on representative hardware for both platforms. |
| P02 | Verified, bounded | [Preview 12 platform jobs and public downloads](docs/checkpoints/preview12.json) passed; [Windows 11-to-12 upgrade](docs/completion-quick-wins.md) preserves data paths/user files and validates both local depots. | Complete graphical launch and upgrade/install acceptance across supported systems; retain runtimes/notices and current release checks. |
| P03 | Partial | Focused synthetic/native/reference and asset-backed suites exist. | Complete the comparison matrix; record exact revision, executable/data identity, commands, expected/actual results and known failures for each release. |
| P04 | Partial | Asset-independent CI and local asset-backed testing have different coverage. | Do not claim asset-backed, cross-platform or hardware parity from asset-free CI. Complete those independent gates before a full-parity release. |

## Local Windows x64 verification (14 December 2026)

The Preview 8 Windows x64 build passed all 121 registered Release tests
and all 12 comparison groups against the installed executable on 48
fresh traces. The silent data check also passed. The local executable
had SHA-256 `4b2819119ede2b975af441f5fd3aee21e6b533c3feafeec9ad5b9363c8f59f8c`.
The release files have separate checksums.

The new [return checks](docs/projectiles-and-menu-2026-12-14.md#move-restrictions-after-a-return-tag)
exercise 160 switches across nine fighters and 176 of Umbrella's bubble
commands. The [barrel tests](docs/projectiles-and-menu-2026-12-14.md#barrel-launch-and-move-identifiers)
cover 16 launches. A previous build passed 120 of 121 Windows tests.
Decimal extraction rejected an unused argument. Restoring the original
handling of that argument fixed the regression.

Build dcd7922c passed all 118 Windows Release tests and all 12 original
comparison groups on 45 fresh traces. The original agreed on 3,408
[command selections](docs/projectiles-and-menu-2026-12-14.md#grounded-cancel-priority)
and the tested [projectile defenses](docs/projectiles-and-menu-2026-12-14.md#countervenom-and-reflected-shots-across-team-switches).
The silent runtime data check passed.

Build d2b64b66 passed all 115 Windows Release tests and all 12 original
comparison groups on 42 fresh traces. The [wall response](docs/projectiles-and-menu-2026-12-14.md#gregor-and-the-wall-rebound)
agreed over 2,084 updates using measured positions and camera limits.
The silent runtime data check passed.

Build 1dcd5e98 passed all 114 Windows Release tests and all 12 original
comparison groups on 41 fresh traces. This includes 10,564 set tear
updates and 136 checks of [projectile ownership after team changes](docs/projectiles-and-menu-2026-12-14.md#projectiles-after-tags-and-assists).
The silent runtime data check passed.

Build 5a8b7973 passed all 112 Windows Release tests and 12 original
comparison groups on 39 fresh traces. This includes Marie’s kick and
interruptions, Painwheel and Big Band’s armor and 72 Gregor trades.

Build 7a9d3b99 passed all 110 Windows Release tests, including the
18 character suites and rollback. The 12 original comparison groups
passed with 36 fresh traces. The silent runtime data check passed.
[Verification notes](docs/projectiles-and-menu-2026-12-14.md) distinguish
the focused tests for later changes.

The 0744f4f4 build passed 107 of 108 Windows tests and 11 of 12
original comparisons on 34 traces. [Dahlia’s trade and Beowulf’s
launcher](docs/projectiles-and-menu-2026-12-14.md#direct-hit-reactions-and-trades)
passed focused reruns and the complete 7a9d3b99 suite.

All 104 registered Release tests passed after the
[menu, projectile and reaction changes](docs/projectiles-and-menu-2026-12-14.md).
The first comparison passed 11 of 12 groups using 30 fresh traces.
The camera fixture overwrote state for the throw tests. The full
movement group then passed on the same traces with an isolated camera.
[Projectile motion](docs/projectiles-and-menu-2026-12-14.md#projectile-motion-and-defender-state)
matched 2,502 flight samples and 864 George launches after Bang.
The [follow-up comparison](docs/projectiles-and-menu-2026-12-14.md#buffered-follow-ups)
matched 5,314 repeat inputs for eight fighters.
The [camera comparison](docs/projectiles-and-menu-2026-12-14.md#tracking-launches-and-egret-charge)
matched 48,240 frames, including 216 rider releases.
The [character selector](docs/projectiles-and-menu-2026-12-14.md#character-and-stage-select)
passed 14 offscreen comparisons on the new GPU path. Live input and
display timing remain open.
The Windows suite now checks the menu and intro renderer, 180 Umbrella
crossing scenarios, 3,080 standing punch input timings and 3,780 meter cases. The projectile
boundary comparison matched 48,864 pairs and all 512 contact flag cases.
It also matched 196,608 protection cases. The [deflection test](docs/projectiles-and-menu-2026-12-14.md#diamond-deflector)
covers 416 trials. The original and reconstructed conditions agreed on
192 branch decisions and 32 repeat-contact checks.
The [combo comparison](docs/projectiles-and-menu-2026-12-14.md#combo-damage)
matched 10,824 damage calculations and 6,500 reaction updates. The 108
beam replays use the observed hit counts as inputs to the original routines.
The [assist comparison](docs/projectiles-and-menu-2026-12-14.md#projectiles-against-assists)
matched damage and stun for 250 observed hits in 432 scenarios.
The [strike comparison](docs/projectiles-and-menu-2026-12-14.md#point-strikes-against-assists)
matched reserve life on 326 observed contacts in 576 scenarios.
The [Filia comparison](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-reactions)
matched the original reaction checks for 576 Ringlet cases.
The [reserve comparison](docs/projectiles-and-menu-2026-12-14.md#filia-projectiles-against-assists)
matched 432 overlapping shots, including 176 protected contacts.
The [Filia clash test](docs/projectiles-and-menu-2026-12-14.md#filia-projectile-clashes)
matched 3,366 ordered decisions. The [life tests](docs/projectiles-and-menu-2026-12-14.md#counter-hits-and-trades)
check both health layers after rounding for 90 point contacts.
The [reserve attack checks](docs/projectiles-and-menu-2026-12-14.md#attacks-from-an-assist)
cover 432 scenarios and 210 comparisons with the original. The trade
test adds 756 jab cancel sequences. The [combined command](docs/projectiles-and-menu-2026-12-14.md#repeating-the-comparisons)
passed all 12 comparisons on the same build.
The [parry comparison](docs/projectiles-and-menu-2026-12-14.md#big-band-parries)
includes 16 airborne contacts and 36 repeated beam contacts.
The [helper checks](docs/projectiles-and-menu-2026-12-14.md#projectile-interception)
matched all 748 box pairs, including 266 intercepted shots.
The [air guard tests](docs/projectiles-and-menu-2026-12-14.md#air-guard)
matched 13,608 original jump guard decisions and 160 airborne contacts.
The [follow-up tests](docs/projectiles-and-menu-2026-12-14.md#follow-up-blocks)
matched 54,432 guard decisions during blockstun.
The [pushblock checks](docs/projectiles-and-menu-2026-12-14.md#pushblock)
matched 6,048 frames across 216 trials.
The [corner recoil checks](docs/projectiles-and-menu-2026-12-14.md#corner-recoil)
matched 12,240 samples and replayed 144 input sequences.
The [normal cancel checks](docs/projectiles-and-menu-2026-12-14.md#competing-follow-ups)
matched 4,736 additional input timings and 4,032 competing follow-ups.
The [Lenny checks](docs/projectiles-and-menu-2026-12-14.md#lenny-and-his-own-team)
matched 288 self-hit, guard and protection cases.
The [bubble checks](docs/projectiles-and-menu-2026-12-14.md#bobblin-bubble-and-bubble-jump)
cover 80 attacks, 12 jump routes and 216 Wish Maker inputs.
The [charge comparison](docs/projectiles-and-menu-2026-12-14.md#charge-timing)
matched 40,824 input decisions across 21 moves and four fighters.

The earlier 71-test run used the installed data on the development tree
based on `e56f8a1`. The [combat follow-up](docs/combat-runtime-2026-12-14.md)
checks both facings in Training and compares 44,010 box transforms and 352,080
edge decisions against the original code. The [encounter report](docs/encounter-comparison.md)
records the original executable and archive hashes, reproduction commands,
and the fixes for five failures in the first run. The eight shared combat
comparisons matched 137,518 cases. Story and challenge startup checks
matched timers, team meter and health for 155 encounters with shared
base life and ordinary offline settings.

The tests cover selected cases for all 18 fighters and local networking
with a late spectator and rematch. Complete playthroughs, remaining
character and team interactions, progression, real networks and Linux
gameplay remain open. The Windows build is a local development executable.

## Local combat follow-up (13 December 2026)

Both full Beowulf and Umbrella combat suites now pass locally. The Beowulf
landing cancellation was fixed; Umbrella's short-airtime j.HP fixture was
corrected and retained as an explicit whiff regression alongside a valid hit
case. [Evidence and validation scope](docs/combat-failures-2026-12-13.md).
The three checks that failed in Preview 6 now pass in focused local reruns;
this is not a new full-suite audit or full character parity certification.

## Local round-ending follow-up (13 December 2026)

[KO/time-out/draw/double-KO presentation](docs/round-end-presentation.md) now
uses original outcome keys, localized captions, font pages and label tracks,
with a continuous ending clock across knockout recovery and results.
Preview 7 includes this follow-up.
Full captured-match timing and platform acceptance remain open.

## Preview 7 presentation validation

The focused presentation target rebuilds the application, resource/HUD, intro,
match-start/result, Versus and rollback regressions. See [presentation evidence
and remaining acceptance requirements](docs/presentation.md) and [Preview 7
release notes](docs/releases/0.1.0-preview.7.md). Beowulf intro recovery now
passes. The later combat follow-up above resolves the two recorded combat
checks as well. No new whole-suite pass
count is inferred from that focused rerun.

## Previous full audit (Preview 6)

Before release preparation, the current Windows rebuild passed all five focused
checks: original AI API, all 18 original AI scripts (1,800 frames each), live CPU
combat/snapshot replay, regular story encounters and netplay combat regression.
This demonstrates those fixtures, not whole-game parity.

The release workflow builds the Windows installer and Linux AppImage from the
same tag, runs all available asset-independent checks on their respective native
runners, verifies both artifact checksums, then publishes both installers and
this checklist together. The checklist is also included inside both packages.

The complete rebuilt Windows x64 local suite ran **63 checks: 60 passed and 3
failed**, in 177.28 seconds. The failures recorded at that baseline were:

| Check | Observed failure |
| --- | --- |
| `beowulf-moves` | `Combat damages Parasoul: 124 facing=1` |
| `umbrella-moves` | `Umbrella combat damage move=171 facing=1` |
| `intro-moves` | `Returns to playable idle: beowulf` |

The Beowulf combat failure reproduces the one disclosed in Preview 4. The
Umbrella and intro failures are current findings; this audit does not establish
when they were introduced. At that baseline the two combat failures were release limitations. The local
follow-ups above now resolve all three recorded failing checks. This is
not a clean full-suite result or full character parity. The local run used
source `239819281c94bcadd39ba6088f5aa8ab53d03879` with packaging/docs-only
changes pending. See [the release notes](docs/releases/0.1.0-preview.6.md) for
the commands and platform distinction.

## Updating this checklist

- [ ] Pick a named unchecked requirement and its original reference behavior.
- [ ] Implement it and add meaningful comparisons/regressions for the affected scope.
- [ ] Run those checks on the actual revision/platform; record failures as well as passes.
- [ ] Update the relevant evidence/status and front-page milestone, then publish a matching preview.
- [ ] Mark the overall job complete only when the completion requirements above are met.

## Local Arcade and Endless follow-up (13 December 2026)

Preview 7 now exposes Arcade and Survival from Single Player. Survival
implements the requested Endless mode with the original 18-fight repeating
route and health carry-over. BossMarie uses her original separate character
and AI data. [Recovered functions, checks and remaining limits](docs/arcade-endless.md).
Preview 7 includes these modes. Linux gameplay with original assets remains unverified.
