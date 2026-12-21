# Beowulf's paired mirror entrances

This page records the W51 paired stage comparison. The later
[immediate birth comparison](roster-intro-birth.md) retains the
camera, physical slots and initial appearance times but supersedes
the flash positions and the ordering of their random draws.

The isolated fixture sets the native scene seed to zero for a
selected actor. The host comparison uses seed one and starts both
entrants. That distinction affects Finger Point and Second Wall.
The paired fixture starts both entrances, seeds the original scene
once, and follows every draw at `0048BE70`. It records tick, physical
slot, bound and incoming state, then independently checks that the
next observation follows the original generator. All comparison
fields, precision and rollback rules are unchanged.

The P1 Finger Point trial runs against P2 Second Wall. On tick zero
the latter draws with bound 1000. P1's first timer draw with bound
12 arrives at tick 29 and sees state 1103527590. Its first camera
flash appears at tick 32. P2 Finger Point runs against the Flex
variant without that early draw and its first flash is at tick 36.
The camera is snapped from both starting positions by the original
`0057F150` routine. Each camera flash receives the four original
viewport slots from `00498423–00498456`. In the right-facing
fixture these are 1250, 2530, 720 and 0. In the left-facing fixture
the horizontal pair is 1220 and 2500.

| Selected slot | Facing | First flash | X | Y |
| --- | --- | ---: | ---: | ---: |
| P1 | Right | 32 | 2877 | 636.799988 |
| P1 | Left | 32 | 873 | 636.799988 |
| P2 | Right | 36 | 2900 | 488 |
| P2 | Left | 36 | 850 | 488 |

The original traces come from the supplied installation through
the existing offline actor and camera tools. The
control checks all earlier Flex samples and all samples before the
first change at tick 30 for Finger Point or tick 110 for Second Wall.
The full input lengths must remain unchanged. A separate seed-zero
diagnostic reproduced all older Wall samples and the P2 Finger Point
draw timing when the other actor had not drawn first.

The host keeps the stream on the first Beowulf intro actor. The
existing snapshot stores that actor's generator state. A held frame
can emit a flash when the conditional script resets its timer.
This verifies selected entrances on a flat stage. It does not
measure automatic variant choice, camera pans on other stages, the
gameplay RNG after a skip or the rendered effects.

The W51 native comparison recorded 12 matches across 2,642 body
and 900 paired prop samples. All restores reproduced the normal
host input. The output is in `w51-paired/report.json`.

## Reproduction

Use a fresh output directory for each build. The paired script can
run independently with just `--build`, `--baseline` and `--out`.
For a combined report, pass the ordinary plus ending report *before*
the rider overlay and the same occupancy reader used to generate it.

```powershell
$e = "build/agent-character/p14/release"
python -B tests/roster_intro_beowulf_test.py
python -B scripts/roster_intro_beowulf.py --build build/roster-w51 --baseline "$e/w51-intros" --out "$e/w51-paired" --combined "$e/w51-before-rider.json" --reader build/intro-tools/occupancy.exe --rider-reference "$e/w49-rider"
```

The rider subdirectory contains the rechecked Black Dahlia results
and the report after the partner correction. The top-level paired
`combined.json` retains those results and the native digests for both
versions of Beowulf. The merger requires exactly 220 unique inputs.
The offline test also checks prop serials 9 and 10 across the
canonical JSON boundary. When reloading an ending trace, use the
earlier saved prefix's creation order and sort the new final marker
by numeric prop serial.

