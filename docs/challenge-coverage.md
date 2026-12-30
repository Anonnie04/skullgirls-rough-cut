# Challenge keyboard coverage

Check 19 cleared and reloaded all 26 badges in 54 attempts on each asset layout. The two runs matched for every recorded input, outcome, saved badge and reload log across 362,820 updates per layout.

Each profile starts empty. Challenge 9 follows Challenge 19 on profile 09. The other 24 have independent profiles. Moving Challenge 15 into its own profile removed an order dependency on a previous loss in Challenge 13. The earlier grouped run missed Challenge 15 and is preserved under `build/polish-19/victories/data02`.

The [runner](../scripts/play-challenges.py) uses the [keyboard inputs](../tests/challenge_inputs.json) through the game, including retries. The table shows aggregate health for the winning side and updates for the winning attempt. The total includes losses and the post-match sequence.

| Challenge | Profile | Attempts | Finish | Winning HP | Updates |
| ---: | :---: | ---: | :--- | ---: | ---: |
| 1 | 01 | 1 | KO | 12,872 | 12,208 |
| 2 | 02 | 2 | KO | 20,624 | 7,309 |
| 3 | 03 | 1 | KO | 6,175 | 4,105 |
| 4 | 04 | 3 | KO | 4,664 | 9,340 |
| 5 | 05 | 1 | KO | 31,111 | 4,823 |
| 6 | 06 | 3 | KO | 42,900 | 20,545 |
| 7 | 07 | 1 | timeout | 2,174 | 4,427 |
| 8 | 08 | 1 | KO | 6,359 | 7,627 |
| 9 | 09 | 2 | KO | 644 | 9,813 |
| 10 | 10 | 1 | KO | 85 | 5,710 |
| 11 | 11 | 4 | KO | 3,716 | 3,336 |
| 12 | 12 | 1 | KO | 2,860 | 9,788 |
| 13 | 13 | 1 | KO | 2,982 | 4,018 |
| 14 | 14 | 1 | KO | 5,720 | 3,020 |
| 15 | 15 | 1 | KO | 15,701 | 7,387 |
| 16 | 16 | 1 | KO | 40,950 | 752 |
| 17 | 17 | 1 | KO | 8,900 | 6,937 |
| 18 | 18 | 6 | KO | 19,846 | 7,567 |
| 19 | 09 | 2 | KO | 266 | 1,936 |
| 20 | 20 | 1 | KO | 2,193 | 5,447 |
| 21 | 21 | 1 | KO | 14,901 | 10,531 |
| 22 | 22 | 5 | KO | 2,000 | 4,737 |
| 23 | 23 | 10 | KO | 1,824 | 3,816 |
| 24 | 24 | 1 | KO | 640 | 4,155 |
| 25 | 25 | 1 | KO | 4,850 | 12,660 |
| 26 | 26 | 1 | KO | 8,843 | 8,605 |

## Reproduction

Run from the repository root with the game data installed and the Challenge test built. Give each run a new output directory.

```powershell
python -B scripts/play-challenges.py --data runtime/data02 --build build/roster-current-release --out build/challenge-keyboard-02 --jobs 3
python -B scripts/play-challenges.py --data runtime/data01 --build build/roster-current-release --out build/challenge-keyboard-01 --jobs 3
```

Passing these routes does not settle other teams, simultaneous inputs, every objective boundary or timing against the original.
