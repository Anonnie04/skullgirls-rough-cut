# Character implementation and verification

The 26 December 2026 pass assigned one agent to each of the 17 fighters after Filia. The changes reuse the existing authored command selectors, animation handoff and movement functions. Original executable measurements, input files and failed comparison banks remain available separately from rebuilt results.

| Fighter | Changes and evidence |
|---|---|
| Parasoul | [Live blockstun and Stunt Double reference](parasoul-live-stunts.md); existing 2,440-input point audit retained. |
| Peacock | [Held entrance contexts](peacock-transition-audit.md), including mixed-button fallback, and crouch drag. |
| Umbrella | [Takeoff commands and crouch movement](umbrella-transition-audit.md), with 176 branch comparisons and 368 resource controls verified on W55. |
| Cerebella | [Takeoff dispatch and uncaught Showtime movement](cerebella-transition-audit.md). |
| Ms. Fortune | [Takeoff inputs](msfortune-takeoff.md). |
| Painwheel | [Takeoff inputs and crouch drag](painwheel-transition-audit.md), preserving Hatred Install context. |
| Valentine | [Takeoff inputs](valentine-takeoff.md). |
| Double | [Takeoff inputs](double-takeoff.md), preserving the animation's returned displacement. |
| Squigly | [Takeoff inputs](squigly-takeoff.md), preserving stance and meter callbacks. |
| Big Band | [Takeoff inputs and crouch drag](bigband-takeoff.md). |
| Fukua | [Takeoff inputs](fukua-takeoff.md). |
| Eliza | [Takeoff inputs](eliza-takeoff.md), preserving capture and Sekhmet callbacks. |
| Beowulf | [Takeoff inputs and crouch drag](beowulf-takeoff.md), preserving capture settlement. |
| Robo-Fortune | [Takeoff inputs](robofortune-takeoff.md), preserving dispatch and head state. |
| Annie | [Takeoff inputs and owner-team throw awards](annie-transition-audit.md). |
| Black Dahlia | [Takeoff inputs](blackdahlia-takeoff.md), preserving ammunition and random state. |
| Marie | [Takeoff inputs and crouch drag](marie-takeoff.md). |

The shared [throw-meter correction](roster-capture-meter.md) publishes authored `19:42` writes for every fighter. Independent original x86 calls confirm that this destination reaches the owner's team. The installed root tables have 102 direct `1:42` assignments, all on PushBlock timelines; none conflict with the capture publication. The separate ordinary-throw bank checks both teams' exact balances through attachment and release.

## Recorded results

W55 trace `75d5dfdb` agrees throughout all 1,000 additional timing inputs and 108,592 original ticks, including restored execution. There are 840 confirmed actions and 160 complete equal-frame notes. The frozen W53 run had 776 differences on these same inputs. The 968 ordinary cases and 32 immediate-dispatch cases have separate reports under `build/roster-takeoff-w55` and `build/roster-takeoff-dispatch-w55`.

The owner-team publication pilot, trace `88fe3737`, matches all 408 ordinary throws over 70,888 ticks. The 16 diagnostic controls also agree. All four independent bank tests pass with `--require-matched`. Reports are in `build/roster-first56/resources/captures`; the original banks remain under `build/roster-first54/resources/captures/.reference`.

Peacock's frozen seed-one entrance bank matches 252/252 inputs over 6,552 ticks. Corrected native mirror-context banks also match all 252 inputs for each of seeds 0, 1 and 12. The context adapter derives the other actor's entrance from the declared mirror setup and original tables. The earlier stationary-opponent reference remains a separate diagnostic. Her 232 projectile comparisons and 72 item-selector comparisons pass on W55.

Four initial focused C++ failures were fixture errors: Peacock compared local speed with a world-facing sign; Eliza and Black Dahlia omitted the original floor height of 64; Beowulf compared an internal clock with a display clock. Their expected original observations are retained with the correct coordinate and clock conventions.

## Earlier common W56 validation

The frozen combat audit passes all 19,544 non-Filia inputs over 3,074,736 ticks. Every input, original reference and original action grade agrees with W53; there are no frame differences, incomplete references or rollback differences. The original records confirm 18,283 actions, with 1,225 equal action misses and 36 equal missing-positive-control annotations retained separately. Filia also passes her 622 combat comparisons and 176 additional team and intro checks.

All 16 focused CTest suites and the scoped 30-test Windows selection pass. The independent 1,208-case roster regression, 10,824 damage comparisons and 3,080 cancel comparisons pass. The scoped Windows result retains the separate deferred mixed interception test; it does not relabel that historical failure.

The 48 command-grab inputs retain all 19,128 original ticks and their original 32 confirmed outcomes and 16 notes. An independent augmented bank also matches 38,256 settled team-meter samples, with original stage-cap execution and unchanged historical fields. Cerebella's separate 152-case matrix matches all 40,448 ticks, including restored execution.

## Common W57 corrections

Additional original comparisons exposed two remaining timing defects: first-marker mobility commands outside the attack range were discarded, and scripted guard counters accepted the final display tick after the native counter window closed. W57 repairs the full ordered handoff, preserves one final timer update and checks the actual guard-counter phase.

A separate 136-case unseeded double-jump panel exposes 40 W56 differences across five fighters. The common W57 trace `887b0298` repairs those differences, with 72 confirmed jumps and 64 equal original misses over 14,824 ticks. It also matches all 128 authentic Circuit Breaker air-dash comparisons over 55,040 ticks. Native activation is earned through the super and its actual timer child. Both saved-result verifiers pass against the unchanged original banks.

Parasoul's common W57 checks pass all 48 visible live-counter inputs, 32 late inputs and 128 deadline decisions. All 208 original files and input/dependency keys remain unchanged. The late requests at 33–35 still have a separately documented full-continuation reference limit; the measured deadline decisions are complete.

The final common build passes all 18 focused CTest suites. Its frozen combat replay retains all 19,544 non-Filia behavioral matches across 3,074,736 ticks with no rollback differences. Filia retains all 622 combat matches and 176 additional checks. Inputs, original banks and original action grades are unchanged from W56. See the [W57 checkpoint](roster-w57-checkpoint.md) for the final build identities and remaining validation results.

All 1,000 original timing inputs also agree on W57 through 108,592 ticks,
with 840 confirmed actions and 160 retained misses. Every original file,
input digest, dependency key and action grade agrees with W55 and the
timer-corrected private prototype. The final scoped Windows proof passes
all 30 selected suites, 1,208 roster regressions, 10,824 native damage
comparisons and 3,080 native cancel decisions, binding the playable and
trace binaries to this same source snapshot.

W57 retains the 408 ordinary throws, 48 supplemental command-grab meter
streams, Cerebella's 152 branch inputs and Umbrella's 176 branch inputs.
Their independent validators pass against the existing original banks.
Umbrella's separate four resource panels also retain all 368 results.
Peacock retains all four overlapping 252-input intro panels, 232 projectile
comparisons and 72 item comparisons, including restored execution and the
saved validators. Her earlier original banks and action grades are preserved.

Wider first-pass completion still requires the remaining live team, recovery, resource and presentation coverage in the per-character documents and [first-pass queue](roster-first-pass.md). The private candidate results and earlier common-build results retain their separate binary identities. Completion of this implementation pass does not mark those wider requirements complete.

These panels overlap existing surveys. Their counts must remain separate from the frozen 20,166 combat comparisons and earlier team suites.
