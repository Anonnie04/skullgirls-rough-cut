# Double’s Rush Hour camera

The [Rush Hour adapter](../scripts/roster_rush_camera.py) supplies a
missing part of the point camera record for Double’s moves 185–187.
The earlier comparison supplied viewport edges but always exposed neutral
camera bits. In the right-facing P1 mirror, the first disagreement then
appeared at tick 223, after the host stopped tracking the car.

## Original measurement

The third FOIT flags byte is converted by `0044E3B7` through `0044E408`.
Source bits 3 and 1 become bits 5 and 6 of the native byte at record
`+1B`. The adapter executes this conversion on a temporary record and
supplies the two bits during the existing native camera update. The
[original test](../tests/roster_rush_camera_test.py) checks all 256
possible bytes and compares the replay with an ordinary camera record.

When `004A45C0` sees bit 5, the camera in `0057F150` uses the previous
tracking point saved at scene offsets `214/218` or `21C/220`.
The fighter can continue moving offscreen. The separate clipping slot
`A3` is zero while the car travels. A neutral camera record incorrectly
follows that travel and changes the viewport-dependent exit link.

For P1 facing right against Filia at gap 780, apply masks 4, 6 and 50
on ticks 4–6. The saved focus is (1500, 64) on ticks 100, 175, 198, 199
and 223. The actor reaches X 3037 on tick 198 and enters 187 on tick 199
at the same X. The mirror reaches X 3040. The earlier original trace
stayed in 186 on tick 199. The new measurement preserves every preceding
point observation.

## Return position and order

Record 2 of 187 reads the opponent’s facing and `11:A0` through the
opponent relation. `004981D0` publishes the coordinate at the start
of that actor’s scan. The P1 return against Filia on tick 244 therefore
uses X 574.875 plus 150, giving X 724.875. As P2 with the same initial
P1 orientation, Double reads P1's newer scan and uses X 3241.125 minus
150, giving X 3091.125. The different coordinates follow the update
order. The host pilot preserves the sampled opponent X and retained
camera focus in Double’s playback state and includes both in the logical
netplay checksum.

All 24 original streams shifted first on tick 199. Each ordinary,
minimum-meter and below-meter command ran against Double and Filia with
both player assignments and facings. The local host and restored replay
matched all 7,608 ticks. The eight below-meter cases retained the
separate intent note. This check covers the tested unlinked Rush Hour
camera path. It excludes attachment during the drive and other
characters’ camera modifiers.

```powershell
python -B tests/roster_rush_camera_test.py --dump build/roster-w38/skullgirls-foit-dump.exe -v
```
