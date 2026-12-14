# Training and single-player modes in Preview 8

Preview 8 adds lesson progress, CPU Quick Match, challenge selection and the Marie 300% encounter. These features use your installed game data.

## Playing a lesson

Open Training and choose Tutorials or Trials. Up and Down select an entry. Left and Right move four entries at a time in Trials. Enter starts a lesson, dismisses an explanation or moves to the next lesson after completion. R restarts and Escape returns to the list. Keyboard and controller selection use the existing Training controls.

The game reads the installed training and trial tables of contents, chapter files and encounter definitions from core.gfs. Lesson setup reads the configured palettes, starting corner and assist names. The original Lua scripts run in the existing interpreter with the original LuaLib and TutorialLib modules. The script controls objective order, progress counters, opponent inputs, hit checks, explanations, resets and the completion event. Restore closures refer to combat snapshots taken at frame boundaries. Restoring leaves the teaching coroutine running. The text uses the current game language with a fallback to the key.

The game appends completed script paths to rough-cut-lessons.txt beside the audio preferences. Replaying a completed lesson does not append a second entry. Original game saves and unlocks are untouched.

## Other modes

- In Single Player, CPU Quick Match lets player one pick both teams and the stage. It uses the Versus rules, original AI and Single Player difficulty. Rematch retains the matchup. Changing Difficulty updates the separate Rough Cut preferences.
- Training → Challenges offers [all 26 installed entries](encounter-comparison.md#challenges). Each specifies teams, stage, starting resources, opponent AI and rules.
- Extras → Marie 300% uses the separate Extras version of SquiglyvsTrollMarie.ini. Squigly faces Boss Marie on Class Notes. MatchLength -2 selects the standard 99 count with ordinary offline settings. The encounter keeps the selected difficulty. Challenge 26 is a separate 310% fight.
- Extras → Credits opens the existing credits playback.

## Test boundaries

The installed-data original-ai-scripts test advances 44 tutorials and 72 trials through initialization and 120 synthetic ticks per entry. It also supplies ordered sprite states through Basic Attacks and Filia Trial 1. It checks for script errors, early completion and missing objective lists. The asset-free original-ai-api test distinguishes two independent restore closures.

The lesson-moves test checks that every configured fighter and stage resolves. It exercises the real menu and combat engine. It positions the opponent in range, uses keyboard inputs for all three Basic Attacks objectives, reopens saved progress, and checks both credit and dropped-combo reset in Filia Trial 1. It exercises CPU selection, action, rematch and exit, verifies the opening state of Challenge 2 and Marie 300%, tests the Marie rematch, and enters Credits. It does not play through all encounters or verify every boss attack.

## Remaining work

Full objective completion across all scripts remains unverified. Individual lesson restrictions beyond the Attack, Movement and Jump input locks, team assists, projectile and hit metadata, checkpoint timing and special character behavior need further comparisons. The objective panel uses text for button glyphs. Original fades, slow motion, input-display overrides and full lesson presentation remain incomplete. No unlock gating is applied. Assist names without a matching command or move use the existing fallback. The [challenge audit](encounter-comparison.md#challenges) covers rule checks and local completion records. Full playthroughs, retail results and unlock behavior, the Marie Extras scenes and Linux asset-backed checks remain open.
