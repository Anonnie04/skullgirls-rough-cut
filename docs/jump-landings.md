# Jump entry and air-attack landing audit

Source: the local original `SkullGirls.exe` (SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`)
and the character definitions from `characters-foits.gfs`.

## Air attacks sliding on the floor

The common body integrator clipped height to the floor and immediately set
downward velocity (slot `9f`) to zero. Original conditional landing links test
both grounded (`05 != 0`) and downward motion (`9f < 0`). Erasing the second
condition prevented the landing link, leaving the air animation and horizontal
velocity active indefinitely. A recorded Cerebella jump into LP reached height
zero at tick 43, then continued moving seven units per tick in `j.WP`, its end
animation, and eventually `JumpFall_F_Loop`.

The integrator now retains downward velocity at floor contact. The original
landing link runs on the next update and its authored record clears horizontal
and vertical velocity. This applies to all 17 adapters using the shared body
integrator. The native physics path in `FUN_0049a7f0` updates velocity without
the extra zeroing operation; the original move tables supply landing behavior.

## Consecutive jumps reversing direction

The host replaced original jump links with a direct jump to an inner takeoff
animation. Cerebella entered `Jump_Start_F/B/N` (52/53/51) while skipping
`JumpStart` (43). The skipped immediate record clears the previous direction
latch (`a8`). The previous jump's direction could therefore win on the next
takeoff: the regression requested -7 horizontal speed and observed +7.

All 17 FOIT adapter input handlers now retain their character table's selected
jump entry instead of replacing it with the template's inner-animation indices.
The shared record evaluator executes the original entry, conditional branches,
direction reset, takeoff, and successor records. Each character's own links also
select normal, dash, and super-jump entries.

## Regression scope

Cerebella coverage exercises six air normals, neutral/forward/backward takeoff,
and both facings, checking original landing entry, stopped velocity, and return
to idle. A consecutive-jump sequence alternates forward/backward and neutral
without reconstructing the actor between jumps, exposing stale direction state.
The roster movement check exercises consecutive directional jumps and all six
air-normal exits in both facings for all 18 characters, including Filia's
separate adapter. Existing hitbox, capture, voice, rendering, and movement checks
remain part of the full suite.

This audit corrects these execution paths. It does not establish that every
combat function in the reconstruction matches the executable.
