# Arcade and Endless / Survival

Local implementation, 13 December 2026. Nothing in this change publishes a
release or modifies the original game's saves.

Single Player → Arcade Mode loads `core/arcade/random/arcade.ini` and its
`Default.stm`. Eight weighted random encounters lead to the original BossMarie
fight in Falling Wreckage, then the installed credits. On a decisive loss,
choose **Try Again** to retry the same opponent and stage. **Give Up** asks
for confirmation with **No** selected. See the [loss checks](polish-01.md#arcade-loss).

Single Player → Survival starts Endless with the installed `survival.ini` /
`SurvivalMain.stm` route. Its tenth encounter uses 150% enemy health and five
meter stocks. Fight 18 is BossMarie. Winning it repeats the route while retaining
the win count and player health. Losing ends the run; Enter starts a new run.
Pause offers resume, commands, character selection and the main menu.

## Recovered behavior

- `FUN_005ab1f0` and `FUN_005ad500`: native LCG (`0x41c64e6d`, `0x3039`,
  upper 15 bits); weighted team rolls are 1–30 solo, 31–70 duo, 71–99 trio.
  CPU teammates are distinct, and palettes come from the available local set.
- `FUN_005c5000`: selects the default Survival route.
- `FUN_00596540`: increases total wins before computing health recovery and
  reloads Survival at timeline position 180.
- Recovery is `max(0.05, (floor(time_remaining / clock_scale) - wins) / 100)`.
  Each member starts the next fight at
  `min(1, max(life, 0.1) / maximum_life + recovery)` of maximum health.
  This revives knocked-out teammates. The original's 250-unit clock and this
  host's 125-unit clock are normalized by their respective scales.
- Encounter `LuaFile`, `NumRounds`, health, meter, fixed fighter, color and
  stage settings come from the installed INIs. Nightmare uses BossMarie's
  native second palette.

BossMarie uses her own 88-move FOIT and 66 child tables, original art, HUD
portrait, super portrait and `AI/ArcadeMode/BossMarie.lua`. The root runs through
the common authored evaluator; child 1 supplies the original phase controller.
No playable-Marie substitution or invented health thresholds are used. The Lua
host now supports sprite field/flag writes and the boss's debug print binding.
Writes are forwarded to live point/assist/child script state and included in
AI snapshots. Previous encounter banks are released before loading the next.

## Validation and limits

Build and focused checks:

```powershell
cmake --build build-netplay-host --config Release --target arcade-preview-check -j 4
ctest --test-dir build-netplay-host -C Release -R '^(arcade-run|arcade-moves|bossmarie-data|original-ai-api|original-ai-scripts|versus-moves|cpu-moves)$' --output-on-failure
```

Windows x64 Release validation on 13 December 2026: **7/7 focused checks
passed**, 39.53 seconds. The rebuilt executable and the copy in `runtime/`
have matching SHA-256:
`3CACFE8A27D7BE4BA93C5A41798DB31BAB9943FCBFF254EBD4E5CC8654EB46C2`.
The local render fixture is `output/arcade-audit/endless-boss-phase3.png`;
original game artwork is not committed or redistributed.

`arcade-run` checks both installed routes, modifiers, two complete Survival
loops, recovery including KO revival, and native RNG vectors. `arcade-moves`
exercises the native menu actions, live loading, health, pause, HUD maxima,
boss Lua, authored intro and complete phases, actual boss KO, retries,
the Endless loop and Arcade's credits handoff. It uses controlled outcomes
for route transitions; it does not certify an entire unattended retail fight.

Full retail equivalence remains unverified: original random-pool ordering and
unlock eligibility, every boss attack/defense/callback and presentation frame,
all fighter/team/difficulty interactions, original game-over/progression/record
screens, and Linux asset-backed play. Original saves, unlocks and achievements
are untouched. Story's special encounter overrides remain a separate checklist
item. No new full-suite or cross-platform parity claim is made here.
