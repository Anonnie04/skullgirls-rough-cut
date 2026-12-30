# Tutorial and trial coverage

All 44 tutorials and 72 trials loaded and ran for 120 ticks on each layout in [check 19](checkpoints/polish-19.json). [Check 20](checkpoints/polish-20.json) reached a saved result in 39 tutorials and 18 trials. Both layouts agreed on the named steps and completion frame. The other 59 rows still need playthroughs.

The ID is the one-based position in the installed menu. A saved result requires all named steps and a successful progress reload. A dash means the keyboard test has no complete path for that entry. Repeated objective lists count separately when the script replaces the list. Retries keep the current list. Tutorial 12 was previously undercounted by one. Individual mechanics may have separate tests.

The inputs are in [lesson_objectives.inc](../tests/lesson_objectives.inc). Run [the route checker](../scripts/check-mode-routes.py) against both layouts and use the resulting objective logs to update this table.

## Tutorials

| ID | Section | Lesson | Saved | Steps | Frames |
| ---: | --- | --- | :---: | ---: | ---: |
| 1 | Beginner | Introduction to Movement | Yes | 2 | 1848 |
| 2 | Beginner | Introduction to Defense | Yes | 5 | 781 |
| 3 | Beginner | Basic Attacks | Yes | 3 | 473 |
| 4 | Beginner | Advanced Movement | Yes | 4 | 669 |
| 5 | Beginner | Special and Blockbuster Attacks | Yes | 5 | 1224 |
| 6 | Beginner | Team Dynamics | Yes | 6 | 2173 |
| 7 | Intermediate | Defending Against Mix-ups | Yes | 3 | 2810 |
| 8 | Intermediate | Punishing | Yes | 2 | 6786 |
| 9 | Intermediate | Hit Confirmation | Yes | 3 | 1663 |
| 10 | Intermediate | Mix-up Offense | Yes | 3 | 2710 |
| 11 | Intermediate | Throwing | Yes | 5 | 4348 |
| 12 | Combo system | Basic Chains | Yes | 11 | 648 |
| 13 | Combo system | Advanced Chains | Yes | 13 | 1156 |
| 14 | Combo system | Canceling into Special Attacks | Yes | 12 | 2355 |
| 15 | Combo system | Air Chains | Yes | 24 | 1906 |
| 16 | Combo system | Defensive Techniques | Yes | 3 | 2117 |
| 17 | Combo system 2 | Advanced Techniques | Yes | 16 | 1905 |
| 18 | Combo system 2 | Canceling into Air-dashes | Yes | 6 | 306 |
| 19 | Combo system 2 | Blockbuster Sequels | Yes | 2 | 595 |
| 20 | Combo system 2 | Infinity Breakers | Yes | 1 | 1613 |
| 21 | Combo system 2 | Combo Stages | Yes | 23 | 1444 |
| 22 | Combo system 2 | Infinite Prevention System | Yes | 25 | 1282 |
| 23 | Combo system 2 | Drama Gauge | Yes | 37 | 3474 |
| 24 | Combo system 2 | Stunt Doubles | Yes | 4 | 1001 |
| 25 | Combo system 2 | PBGC | Yes | 8 | 1214 |
| 26 | Combo system 2 | Double Snap | Yes | 3 | 4358 |
| 27 | Specials 1 | Filia | Yes | 19 | 4645 |
| 28 | Specials 1 | Cerebella | Yes | 22 | 6766 |
| 29 | Specials 1 | Peacock | Yes | 20 | 5660 |
| 30 | Specials 1 | Parasoul | Yes | 14 | 3847 |
| 31 | Specials 2 | Ms.Fortune | Yes | 22 | 5223 |
| 32 | Specials 2 | Painwheel | Yes | 16 | 3993 |
| 33 | Specials 2 | Valentine | Yes | 24 | 6743 |
| 34 | Specials 2 | Double | — | — | — |
| 35 | Specials 3 | Squigly | Yes | 41 | 14095 |
| 36 | Specials 3 | Big Band | — | — | — |
| 37 | Specials 3 | Eliza | Yes | 47 | 16505 |
| 38 | Specials 3 | Fukua | Yes | 26 | 12463 |
| 39 | Specials 3 | Beowulf | Yes | 143 | 36188 |
| 40 | Specials 3 | Robo-Fortune | Yes | 53 | 15189 |
| 41 | Specials 4 | Annie | Yes | 46 | 14425 |
| 42 | Specials 4 | Umbrella | — | — | — |
| 43 | Specials 4 | Black Dahlia | — | — | — |
| 44 | Specials 4 | Marie | — | — | — |

## Trials

| ID | Section | Lesson | Saved | Steps | Frames |
| ---: | --- | --- | :---: | ---: | ---: |
| 1 | Filia | Trial 1 | Yes | 7 | 581 |
| 2 | Filia | Trial 2 | — | — | — |
| 3 | Filia | Trial 3 | — | — | — |
| 4 | Filia | Trial 4 | — | — | — |
| 5 | Cerebella | Trial 1 | Yes | 6 | 668 |
| 6 | Cerebella | Trial 2 | — | — | — |
| 7 | Cerebella | Trial 3 | — | — | — |
| 8 | Cerebella | Trial 4 | — | — | — |
| 9 | Peacock | Trial 1 | Yes | 5 | 545 |
| 10 | Peacock | Trial 2 | — | — | — |
| 11 | Peacock | Trial 3 | — | — | — |
| 12 | Peacock | Trial 4 | — | — | — |
| 13 | Parasoul | Trial 1 | Yes | 4 | 689 |
| 14 | Parasoul | Trial 2 | — | — | — |
| 15 | Parasoul | Trial 3 | — | — | — |
| 16 | Parasoul | Trial 4 | — | — | — |
| 17 | Ms. Fortune | Trial 1 | Yes | 4 | 585 |
| 18 | Ms. Fortune | Trial 2 | — | — | — |
| 19 | Ms. Fortune | Trial 3 | — | — | — |
| 20 | Ms. Fortune | Trial 4 | — | — | — |
| 21 | Painwheel | Trial 1 | Yes | 6 | 690 |
| 22 | Painwheel | Trial 2 | — | — | — |
| 23 | Painwheel | Trial 3 | — | — | — |
| 24 | Painwheel | Trial 4 | — | — | — |
| 25 | Valentine | Trial 1 | Yes | 7 | 818 |
| 26 | Valentine | Trial 2 | — | — | — |
| 27 | Valentine | Trial 3 | — | — | — |
| 28 | Valentine | Trial 4 | — | — | — |
| 29 | Double | Trial 1 | Yes | 4 | 615 |
| 30 | Double | Trial 2 | — | — | — |
| 31 | Double | Trial 3 | — | — | — |
| 32 | Double | Trial 4 | — | — | — |
| 33 | Squigly | Trial 1 | Yes | 5 | 369 |
| 34 | Squigly | Trial 2 | — | — | — |
| 35 | Squigly | Trial 3 | — | — | — |
| 36 | Squigly | Trial 4 | — | — | — |
| 37 | Big Band | Trial 1 | Yes | 4 | 808 |
| 38 | Big Band | Trial 2 | — | — | — |
| 39 | Big Band | Trial 3 | — | — | — |
| 40 | Big Band | Trial 4 | — | — | — |
| 41 | Eliza | Trial 1 | Yes | 4 | 617 |
| 42 | Eliza | Trial 2 | — | — | — |
| 43 | Eliza | Trial 3 | — | — | — |
| 44 | Eliza | Trial 4 | — | — | — |
| 45 | Fukua | Trial 1 | Yes | 9 | 827 |
| 46 | Fukua | Trial 2 | — | — | — |
| 47 | Fukua | Trial 3 | — | — | — |
| 48 | Fukua | Trial 4 | — | — | — |
| 49 | Beowulf | Trial 1 | Yes | 5 | 431 |
| 50 | Beowulf | Trial 2 | — | — | — |
| 51 | Beowulf | Trial 3 | — | — | — |
| 52 | Beowulf | Trial 4 | — | — | — |
| 53 | Robo-Fortune | Trial 1 | Yes | 4 | 771 |
| 54 | Robo-Fortune | Trial 2 | — | — | — |
| 55 | Robo-Fortune | Trial 3 | — | — | — |
| 56 | Robo-Fortune | Trial 4 | — | — | — |
| 57 | Annie | Trial 1 | Yes | 5 | 655 |
| 58 | Annie | Trial 2 | — | — | — |
| 59 | Annie | Trial 3 | — | — | — |
| 60 | Annie | Trial 4 | — | — | — |
| 61 | Umbrella | Trial 1 | Yes | 4 | 583 |
| 62 | Umbrella | Trial 2 | — | — | — |
| 63 | Umbrella | Trial 3 | — | — | — |
| 64 | Umbrella | Trial 4 | — | — | — |
| 65 | Black Dahlia | Trial 1 | Yes | 4 | 583 |
| 66 | Black Dahlia | Trial 2 | — | — | — |
| 67 | Black Dahlia | Trial 3 | — | — | — |
| 68 | Black Dahlia | Trial 4 | — | — | — |
| 69 | Marie | Trial 1 | Yes | 5 | 741 |
| 70 | Marie | Trial 2 | — | — | — |
| 71 | Marie | Trial 3 | — | — | — |
| 72 | Marie | Trial 4 | — | — | — |
