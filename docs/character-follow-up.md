# Character checks after Preview 7

These changes are local to the development build. Every test below uses the installed data02 archives. No character artwork or scripts are distributed.

## Big Band

Move 20 creates child 44, ParryTracker_StartState. The child evaluates the input history, direction relative to the opponent, and its own timers. Its writes to owner flags 20 and 21 arm high and low parries. The hit handler now reads those flags for either player and lets the original move links select the response. The Training Parrying setting can supply flags for the dummy without overriding human inputs in competitive matches. Tag entry recreates a missing tracker.

The Big Band suite tests forward against Parasoul standing light punch and down against crouching light kick from both sides in both facings. It checks that neutral, diagonal, mismatched and expired inputs take damage. The [parry comparison](projectiles-and-menu-2026-12-14.md#big-band-parries) now covers chip, recoverable life, meter, movement and hitstop on 124 contacts, including 16 airborne and 36 consecutive beam contacts. Full input windows, team interactions and the five-bar performance callback remain open.

## Eliza

The Vampire success timeline in move 257 samples captured health in record 11. Record 12 uses the difference after damage to calculate healing. The host now commits queued capture damage before the immediate continuation. The original script performs the percentage, rounding and cap calculations. Owner default queries in child scripts now read the root table's initial value before current-value substitution.

The focused test enters the success record directly. With 1,100 damage, 8,000 health becomes 8,825 and 14,250 becomes 14,300. A separate test enters Blood_Ground_Loop on child 65 with a grounded owner. The collected timeline restores 200 health at distances 80 and 149 and leaves health unchanged at 150 and 200. Natural pool creation across all damage routes, reserve behavior and full Vampire mode still need comparison.

## Umbrella

The Training menu reads Hunger Mode and Hunger Level from the installed options. The original option reader writes the gauge to offset 0x264c. None maps to 1,000, numeric choices 0 through 8 run from 999 down to 111 in steps of 111, and Max maps to zero. The default 5 yields 444. The host applies Start With on reset, Hold each tick and Refill at combo recovery. Those timings are implementation choices pending a retail frame comparison. The original Hunger manager still selects the mode and teeth.

The Umbrella suite checks all 11 starting levels, Hold, Refill, and isolation from Versus.

The standing heavy kick test also verifies the four-tick capture activation in both facings after a controlled crossover. Live collision and capture eligibility still need verification.

## Roster regression results

All 18 character move suites passed in Windows x64 Release with the installed game data. The portable executable matched the tested build output by SHA-256. The character checklist remains partial because the suites cover selected paths and the project still has open character and team interactions.

## Live collision and team audit

Windows x64 Release with the installed data02 archives.

| Check | Result | Coverage |
| --- | --- | --- |
| 18 character move suites | Pass | Selected normal, special, throw and projectile paths. Cerebella's keyboard-driven lunge test covers hits and whiffs at all three strengths in both facings in Training and Versus. |
| Mixed-team tags and assists | Pass | Cerebella's mixed-team fixture checks tag and assist return. Big Band, Annie, Eliza and Beowulf also exercise tag-in, tag back to Filia and assist action through exit. |
| Filia Stunt Double | Pass | Cancels burst, brings in the selected teammate, spends one bar and rejects the action without meter. |
| Beowulf live capture | Pass | Dedicated capture gameplay suite. |
| Movement and damage | Pass | Character movement, landing, replay and selected damage settlement, including scaling during capture. |
| Local Versus | Pass | Point KO brings in a living reserve. Final reserve KO ends the match. Also checks timeout, draws and rematch. |
| Throw release | Pass | Selected victim reactions, interruption by a new hit and replay from a saved state. |
| Reference combat and rollback | Pass | Filia's 15-hit Gregor-to-Fenrir sequence against Robo-Fortune completes and releases the victim. Both rollback peers converge in the tested fixture. |

All 25 suite runs passed. The Versus, throw-release, reference and rollback executables were rebuilt from the working tree before testing.

Umbrella's standing heavy kick passed its descriptor activation test with a controlled crossover. A live standing-opponent distance sweep produced no captures. The audit has no retail result for that sweep, so live collision and capture eligibility remain open.

## DHC, simultaneous contact and Umbrella s.HK

The Windows x64 Versus audit sent both players' light punch inputs on the same simulation tick with two Filias in reach. Both sides lost 300 life on the same tick in both starting orientations. Starting at 200 life produced a double KO in each orientation. The rebuilt Versus suite passed.

The initial DHC probe started Filia's Gregor Samson at three bars, then submitted repeated grounded forward-quarter-circle and two-punch inputs for Robo-Fortune while the point super was active. The reserve never became active and two bars remained after Gregor. The [subsequent Versus regression](combat-runtime-2026-12-14.md#cancel-conditions) now switches to Robo-Fortune with one bar remaining. The probe samples repeated inputs across the active super and does not establish the retail cancel window or every DHC path.

The installed retail move table confirms s.HK entry 141, jump 142, loop 143 and capture follow-up 144. The jump initializes a countdown of four. The loop decrements it after the facing-relative crossover check and installs a zero-damage descriptor with response bytes [3, 2, 3, 2] at zero. This agrees with the controlled crossover drill in both facings. The standing-opponent live capture result still lacks a matched retail gameplay run.

The local retail executable has SHA-256 c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509. The installed characters-foits.gfs used for the data comparison has SHA-256 2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20.

## Follow-up retail references and projectile audit

The [retail team mechanics reference](https://wiki.biligame.com/skullgirls/%E7%BB%84%E9%98%9F#DHC) gives a visible DHC window. It starts after the super flash and closes when the super background tint ends. The installed Blockbuster Sequels tutorial waits for Roach and then Diamond Dynamo tags. It can confirm that the incoming move began, but provides no frame boundary for Gregor Samson. The exact first and last retail cancel frames remain unmeasured.

The [retail Rough Housing reference](https://wiki.biligame.com/skullgirls/%E5%B0%8F%E4%BC%9E) lists spacing-dependent startup of 30 to 42 frames and describes activation after Umbrella crosses the opponent. That is consistent with the installed move table and the controlled crossover drill. No matched live retail run was captured, so the standing-opponent sweep remains open.

The early Windows fixture recorded separate fighter hits on ticks 42 and 49. That run preceded the corrections to mirrored motion and projectile collision. The [updated comparison](projectiles-and-menu-2026-12-14.md#projectile-clashes) shows both light Napalm Shots clashing and setting tears before either reaches a fighter.

### Retail session on 14 December 2026

The installed retail executable opened to team-size selection. Left Arrow, Enter, Z, A and J produced no observed selection change through the desktop input tool. The game stayed at team-size selection, so neither retail fixture reached combat and this session provided no frame measurements or matched capture result. The existing move-table and projectile checks retain their prior scope.

After the display-mode change, desktop capture showed retail Training with Filia against Cerebella. The user confirmed arrows and A/S/D plus Z/X/C as Filia's physical bindings. The automated quarter-circle-back plus two kicks attempt produced no confirmed super or meter change, and a separate heavy-kick tap produced no visible change in the input history. These attempts do not establish frame-accurate retail input delivery.

### Retail post-match options

The observed retail post-match menu offers Play Again, Change Characters, Change Stage and Return to Main Menu. The [development build](encounter-comparison.md#local-versus) now offers those choices and retains the keyboard shortcuts.

### New Meridian Boardwalk spectators

During the live retail Filia versus Annie session, camera movement along New Meridian Boardwalk revealed café patrons, seated spectators, and a large green frog mascot. Rough Cut was using the flat backdrop for this stage. With the 3D scene enabled and its horizontal orientation corrected, Windows hardware and software captures at camera positions 640, 1875, and 3110 show the spectators across the stage. The Ferris wheel uses the first idle pose of its parent joints. Individual joint animation and a synchronized retail match comparison remain open.

### Hit recovery and wall bounce comparison

The following observations predate the [Filia recovery and wall-impact
changes](combat-runtime-2026-12-14.md#motion-and-contact). The subsequent
[encounter audit](encounter-comparison.md#regression-findings) also traces
Blockbuster recoil and the Squigly and Fukua launcher ranges.

The recovered retail `FUN_00498ae0` calls the actor update before decrementing stun slot `0x35` by one integer tick, and skips that decrement while hitstop is active. The Filia host decrements `hurt_hold` before selecting that tick's pose and testing the transition thresholds. The captured-victim playback also decrements before advancing. The installed Filia records agree with the host's grounded thresholds: recovery transitions at 11 and 5 remaining ticks, or 9 and 3 for crouching low, with the final transition at zero. The order of update and decrement still differs. Peacock's ordinary hurt adapter animates its selected reaction while `hurt_hold` is positive and explicitly exits at zero, so that path needs its own comparison with the authored recovery links.

The installed Filia, Peacock and Squigly wall flight records test the signed wall indicator in slot `0x0d` and reaction velocity in slot `0x9e`. Their impact records have three one-tick entries. On the third entry, they subtract 30 from slot `0xa1`, set `0x9f` to `max(0x9f, 8)`, and set `0x9e` to `max(0x9e, -0.8 * 0x9e)`. The subsequent `Wallbounce_ForReal` records have seven authored ticks for Filia and six for Peacock and Squigly, before the front-fall transition records. Rough Cut's legacy Filia path combines the impact and hold into ten stationary ticks and applies `-0.8` horizontal reversal and `+8` vertical speed only after that hold, with no matching position adjustment. The Peacock ordinary-hit path selects a generic airborne reaction and exits at stun expiry, while the captured-victim path can execute the authored wall-bounce records. These are comparisons of recovered code and move data. Live tick-by-tick parity is open.
