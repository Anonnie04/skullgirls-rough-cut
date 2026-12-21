# Black Dahlia's car rider

The original isolated entrance fixture gives each prop its own dummy
opponent. Black Dahlia's Car loads a rider in addition to the car and
tires. The rider looks up its opponent's target. In the isolated
fixture the dummy points back at the rider. In the paired setup the
rider and its owner share the opposing point.

The optional comparison changes only the rider's opponent pointer.
It uses the same assignment as the paired child fixture in
`roster_entities.py`. At `0048BEC0–0048BED8` the original operand
resolver follows two pointers at offset `+2D8` for operands 19 and
38. The controlled P1 fixture first measured
`1802A000 → 1802C000 → 1802A000`. The paired link instead resolves to
the active point at `0200A000`. The native game still executes the
scripts, attachment and movement.

All four side and facing combinations preserve the first 128 native
samples exactly. These observations use zero-based ticks.

| Tick | Native event |
| ---: | --- |
| 0 | The right-facing rider is at X 499, Y 350. The car turns after placing the four tires. |
| 128 | JumpRise_Setup reads the point's A0/A1. The right-facing rider reaches X 1245.23804, Y 369 with local speed 6.36904764 and vertical speed 16.7142849. The old dummy gave X 1232.5, speed 0 and vertical speed 17.121952. |
| 196 | JumpLand_Recovery_F sets bit 0 on the active point through operand 38. |
| 197 | The point leaves record 4 and selects record 6. |
| 303 | The car and the tire group have disappeared in the isolated script timeline. |

The linked input has 380 samples on P1 and 378 on P2 including the
last native marker. The older right-facing P1 input had 683 samples.
A shorter Car can change whether both entrances have already ended
at the last marker of the companion Walk. The comparison checks
all non-car controls first against the old reference, then repeats
the end-of-scene decision with the updated partner length. Only a
change in the expected scene boundary is allowed on those controls.
The scoring function, precision and restore replay remain identical.

On W49, the frozen Black Dahlia reference
(`a26a18cc033f1b51235c979b979367de2831e48e2f03eb8227c8a47f81c6d73a`)
had eight matching and four differing inputs. The fresh paired link
(`de53a56618c6dd1ca43d246a12d8ab4a0c1dfb6742f2306fe688fd0fd058ac4b`)
exposed two further differences. In each facing, the P2 Walk should
end at tick 414 after the P1 Car completes. The host still showed a
live actor there. The separate `w49-rider/report.json` recorded
six matches and six differences over 4,294 body and 7,092 paired
prop samples, with identical rollback results.

W50 matched all twelve linked inputs, including both Walk end markers,
with 4,290 body and 7,616 prop samples. Those two Walk results carry
`previous_status` and `linked_partner` in `w50-rider/report.json`.
The saved `w50-before-rider.json` still records the two old endpoint
differences separately.

## Running the comparison

Use a separate output folder. The ordinary report must come from
the same executable. The optional `--reference` argument can reuse a
rider output generated with identical native inputs and script digests.

```powershell
$base = "build/agent-character/p14/release"
python -B tests/roster_intro_rider_test.py
python -B scripts/roster_intro_rider.py --build build/roster-w49 --baseline "$base/w49-intros" --out "$base/w49-rider"
```

To make a separate combined report, also pass
`--combined "$base/w49-combined.json" --reader build/intro-tools/occupancy.exe`
using the same reader as the prior comparison. The adapter reruns the
ordinary combined validator and checks the saved combined report
byte for byte. Its output keeps the prior digest and the frozen
Black Dahlia digest. It substitutes just the twelve rechecked Black
Dahlia inputs and requires 220 unique IDs. It writes
`combined.json` inside the new output directory. A difference exits
nonzero after recording the report.

The fixture observes selected script records in a mirror setup.
It does not establish camera visibility or world culling, automatic
variant selection, audio or rendering. Other fighters' prop links
are unchanged.

