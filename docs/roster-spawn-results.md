# Child requests in the paired original replay

Compared `build/roster-full24` with `build/roster-spawns` on Windows trace `643de77a7434cc7a0b10fe5b7f7e2f809969811d8359403f343947974d14fc70`. The earlier run stopped at a child request on **2,872 inputs**. Of those, 312 already differed on a measured frame. The tables below track those same inputs in the new run.

The original supplied additional frames for **2,872 inputs**. It reached the end of 2,872 and stopped again at another child request on 0 longer timelines. The host matched 1,420 complete cases covering 299,494 frames. The longer comparisons exposed 1,020 first differences.

The audit compared every prior frame in both compressed originals. 2,872 of 2,872 inputs preserved their full earlier prefix. Checked frames changed from 168,078 to 672,396 (+504,318). 2,872 inputs changed reference banks.

## How far the original progressed

| Result | Inputs | Interpretation |
| --- | ---: | --- |
| Complete | 2,872 | Every input tick has an original observation |
| Later child | 0 | More frames, followed by a numbered child request |
| Later other | 0 | More frames, followed by a different reference limit |
| Same stop | 0 | Same reason and tick |
| Changed stop | 0 | New reason on the same tick, no extra observed frame |
| Invalid | 0 | Failed an evidence check |

In total, 0 inputs still ended on a numbered child request, including unchanged stops. A later stop can involve the same child again. Complete describes original coverage alone. Only matching streams with the requested action and any required control earn a pass. These inputs belong to the combat inventory, so the totals overlap the full roster report.

## Comparison grades

| Earlier grade | New grade | Cases |
| --- | --- | ---: |
| different | different | 312 |
| unsupported | different | 1,020 |
| unsupported | matched | 1,420 |
| unsupported | unreached | 104 |
| unsupported | unsupported | 16 |

## By fighter

| Fighter | Cases | Already different | Longer | Complete | Later child | Added frames | Matched | Different | Unsupported | Unreached |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parasoul | 152 | 0 | 152 | 152 | 0 | 20,264 | 96 | 56 | 0 | 0 |
| peacock | 120 | 8 | 120 | 120 | 0 | 23,600 | 72 | 40 | 0 | 8 |
| umbrella | 192 | 40 | 192 | 192 | 0 | 34,768 | 48 | 136 | 0 | 8 |
| cerebella | 24 | 8 | 24 | 24 | 0 | 5,040 | 0 | 24 | 0 | 0 |
| msfortune | 16 | 0 | 16 | 16 | 0 | 4,160 | 0 | 16 | 0 | 0 |
| painwheel | 64 | 0 | 64 | 64 | 0 | 9,424 | 48 | 16 | 0 | 0 |
| valentine | 176 | 16 | 176 | 176 | 0 | 29,784 | 144 | 32 | 0 | 0 |
| double | 168 | 0 | 168 | 168 | 0 | 28,584 | 138 | 22 | 0 | 8 |
| squigly | 152 | 24 | 152 | 152 | 0 | 30,088 | 88 | 64 | 0 | 0 |
| bigband | 16 | 0 | 16 | 16 | 0 | 3,744 | 0 | 16 | 0 | 0 |
| fukua | 240 | 56 | 240 | 240 | 0 | 50,744 | 104 | 128 | 8 | 0 |
| eliza | 120 | 0 | 120 | 120 | 0 | 20,712 | 64 | 32 | 8 | 16 |
| beowulf | 144 | 0 | 144 | 144 | 0 | 16,392 | 112 | 32 | 0 | 0 |
| robofortune | 224 | 32 | 224 | 224 | 0 | 31,168 | 112 | 104 | 0 | 8 |
| annie | 248 | 24 | 248 | 248 | 0 | 49,198 | 40 | 208 | 0 | 0 |
| blackdahlia | 456 | 56 | 456 | 456 | 0 | 81,312 | 162 | 238 | 0 | 56 |
| marie | 360 | 48 | 360 | 360 | 0 | 65,336 | 192 | 168 | 0 | 0 |
| Total | 2,872 | 312 | 2,872 | 2,872 | 0 | 504,318 | 1,420 | 1,332 | 16 | 104 |

## By original object

Object numbers are local to each fighter. A post-contact child is requested by the hit dispatcher. Tear contact and nested item requests originate in an existing projectile.

| Fighter | Original object | Cases | Longer | Complete | Later child | Later other | Same stop | Changed stop | Added frames | Matched | Different |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fukua | 2 (direct) | 168 | 168 | 168 | 0 | 0 | 0 | 0 | 37,152 | 96 | 64 |
| marie | 35 (direct) | 152 | 152 | 152 | 0 | 0 | 0 | 0 | 24,952 | 72 | 80 |
| annie | 11 (direct) | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 13,312 | 32 | 64 |
| beowulf | 1 (direct) | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 10,512 | 68 | 28 |
| blackdahlia | 28 (direct) | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 12,480 | 48 | 0 |
| double | 51 (direct) | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 13,824 | 96 | 0 |
| parasoul | 66 (tear contact) | 88 | 88 | 88 | 0 | 0 | 0 | 0 | 6,488 | 80 | 8 |
| blackdahlia | 36 (direct) | 80 | 80 | 80 | 0 | 0 | 0 | 0 | 15,176 | 0 | 80 |
| marie | 27 (direct) | 80 | 80 | 80 | 0 | 0 | 0 | 0 | 11,336 | 48 | 32 |
| blackdahlia | 37 (direct) | 72 | 72 | 72 | 0 | 0 | 0 | 0 | 9,576 | 50 | 22 |
| squigly | 66 (direct) | 72 | 72 | 72 | 0 | 0 | 0 | 0 | 18,288 | 48 | 24 |
| umbrella | 57 (direct) | 72 | 72 | 72 | 0 | 0 | 0 | 0 | 17,408 | 0 | 72 |
| valentine | 34 (direct) | 72 | 72 | 72 | 0 | 0 | 0 | 0 | 10,008 | 72 | 0 |
| annie | 22 (direct) | 64 | 64 | 64 | 0 | 0 | 0 | 0 | 15,936 | 0 | 64 |
| robofortune | 36 (direct) | 56 | 56 | 56 | 0 | 0 | 0 | 0 | 7,856 | 24 | 32 |
| valentine | 19 (direct) | 56 | 56 | 56 | 0 | 0 | 0 | 0 | 7,272 | 56 | 0 |
| beowulf | 4 (direct) | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 5,880 | 44 | 4 |
| blackdahlia | 30 (direct) | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 14,400 | 16 | 32 |
| blackdahlia | 31 (direct) | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 11,904 | 32 | 16 |
| eliza | 39 (direct) | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 6,960 | 32 | 16 |
| fukua | 10 (direct) | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 6,896 | 8 | 40 |
| eliza | 32 (direct) | 40 | 40 | 40 | 0 | 0 | 0 | 0 | 9,320 | 16 | 0 |
| marie | 33 (direct) | 40 | 40 | 40 | 0 | 0 | 0 | 0 | 5,480 | 40 | 0 |
| marie | 39 (direct) | 40 | 40 | 40 | 0 | 0 | 0 | 0 | 11,920 | 0 | 40 |
| peacock | 5 (direct) | 40 | 40 | 40 | 0 | 0 | 0 | 0 | 4,312 | 40 | 0 |
| annie | 17 (direct) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 8,280 | 8 | 24 |
| blackdahlia | 42 (direct) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 2,128 | 8 | 24 |
| double | 49 (direct) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 3,096 | 10 | 22 |
| robofortune | 2 (direct) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 3,048 | 12 | 12 |
| robofortune | 28 (direct) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 2,976 | 20 | 12 |
| squigly | 89 (post-contact) | 32 | 32 | 32 | 0 | 0 | 0 | 0 | 3,576 | 24 | 8 |
| annie | 18 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 5,736 | 0 | 24 |
| blackdahlia | 11 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 7,344 | 0 | 24 |
| blackdahlia | 20 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 1,560 | 0 | 24 |
| blackdahlia | 34 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,032 | 0 | 16 |
| double | 82 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,976 | 16 | 0 |
| fukua | 6 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,696 | 0 | 24 |
| marie | 41 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,600 | 16 | 8 |
| peacock | 49 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 5,544 | 0 | 24 |
| peacock | 52 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 5,632 | 16 | 0 |
| robofortune | 53 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 4,176 | 0 | 24 |
| robofortune | 55 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 5,928 | 16 | 8 |
| umbrella | 66 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 3,688 | 16 | 0 |
| umbrella | 67 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 4,848 | 0 | 24 |
| valentine | 39 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,288 | 0 | 24 |
| valentine | 40 (direct) | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 6,216 | 16 | 8 |
| annie | 15 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 3,984 | 0 | 16 |
| annie | 35 (post-contact) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 1,950 | 0 | 16 |
| bigband | 55 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 3,744 | 0 | 16 |
| cerebella | 5 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 3,904 | 0 | 16 |
| double | 80 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,688 | 16 | 0 |
| eliza | 34 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,208 | 16 | 0 |
| eliza | 35 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,224 | 0 | 16 |
| marie | 42 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,736 | 16 | 0 |
| msfortune | 45 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,160 | 0 | 16 |
| painwheel | 26 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,224 | 16 | 0 |
| painwheel | 27 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,032 | 16 | 0 |
| painwheel | 28 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,032 | 16 | 0 |
| painwheel | 40 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 3,136 | 0 | 16 |
| parasoul | 44 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,496 | 16 | 0 |
| parasoul | 45 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,400 | 0 | 16 |
| parasoul | 47 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,176 | 0 | 16 |
| parasoul | 53 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,704 | 0 | 16 |
| peacock | 20 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,176 | 16 | 0 |
| robofortune | 0 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 1,200 | 16 | 0 |
| robofortune | 33 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,256 | 0 | 16 |
| robofortune | 57 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,656 | 16 | 0 |
| squigly | 51 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,112 | 0 | 16 |
| squigly | 53 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,000 | 16 | 0 |
| squigly | 76 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 4,112 | 0 | 16 |
| umbrella | 50 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,272 | 8 | 8 |
| umbrella | 65 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,208 | 16 | 0 |
| umbrella | 68 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 2,016 | 8 | 8 |
| umbrella | 74 (direct) | 16 | 16 | 16 | 0 | 0 | 0 | 0 | 1,488 | 0 | 16 |
| blackdahlia | 27 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 712 | 8 | 0 |
| cerebella | 3 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 1,136 | 0 | 8 |
| marie | 47 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 312 | 0 | 8 |
| peacock | 39 (nested item) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 1,752 | 0 | 8 |
| peacock | 54 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 4,184 | 0 | 8 |
| robofortune | 46 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 1,072 | 8 | 0 |
| umbrella | 64 (direct) | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 840 | 0 | 8 |

## Evidence checks

The baseline cohort SHA-256 is `829c4fe7c030fb6f2bdb8c41e55953b187ffaf46189ec1d54cab34018b0a1771`. It covers the case IDs, input digests, earlier stop descriptions, grades and measured lengths. Both reports use the same recorded original executable, character archive and exporter hashes. The earlier comparator digest is `bef27e9c7c4858944c4bb2c43727068479b81a81f2bd6bdf00e6f78a482ce511` and the later one is `52ef6d3ccd7d62628dc793aef5450f5921bfae8b1f53e44cca06be087c550c13`.

The current comparator and original dependencies agree with the new reports. No stale bank, changed original prefix, earlier discrepancy, rollback difference or unsubstantiated grade was found in this cohort.

This is an offline check of point observations and saved first differences. It cannot establish child trajectory, render or attachment equality outside those fields.
