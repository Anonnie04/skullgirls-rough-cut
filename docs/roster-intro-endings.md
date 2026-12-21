# The last entrance tick

This optional fixture continues the existing [entrance comparisons](roster-intros.md)
for Annie, Fukua and Painwheel. It runs the original routines offline, keeps
the ordinary reference bank unchanged and writes to a separate directory.
The script checks the original image, archive, exporter, emulator and
reference module digests against the old bank. It remeasures stopped
inputs from the beginning and requires every old native row to agree
byte for byte in the canonical encoding. Each extension must contribute
exactly one new row with the completion signal cleared.

## Reproduction

The reader uses the project's asset loader. In a Visual Studio developer
shell, build the ordinary exporter, intro test and sprite libraries first.
The following commands create a separate reader in a local working
directory, then replay the extended observations. The baseline directory
must contain the saved three-character reports and their compressed
native inputs. An ordinary full `roster_intros.py --fast` run supplies
them.

```powershell
New-Item -Path build/intro-tools -ItemType Directory -Force
cl.exe /nologo /EHsc /std:c++17 /MD /DNDEBUG /I src /Fobuild/intro-tools/occupancy.obj /Febuild/intro-tools/occupancy.exe tests/roster_intro_occupancy.cpp /link /LIBPATH:build/parity-release skullgirls_sprite_assets.lib skullgirls_sprite.lib skullgirls_gfs.lib
python -B scripts/roster_intro_endings.py --build build/roster-w47 --baseline build/agent-character/p14/release/w47-intros --reader build/intro-tools/occupancy.exe --out build/agent-character/p14/release/w47-endings
```

The metadata reader requires the installed game data. It returns only
the grid dimensions, tile count and tile mask for the relevant Fukua
sprite. No image or texture values are supplied by the simulator.

## Observed branches

* **Annie.** The child number is 65535. With the installed child count
  at definition offset 348h, the original factory checks the unsigned
  index at 0049A28F–0049A295 and returns through 0049A63A without
  allocating an actor. The probe executes that branch before continuing.
* **Fukua.** The Glowball's mode 4 is a one-time attachment through
  0049C71D, 0049C0D0 and 0049C7B0. Stand pose 5 has one primary grid,
  18 columns by 21 rows with 195 occupied tiles. The original uses an
  occupied tile to compute the displacement. A points-only sprite would
  incorrectly take the empty-layer fallback. Both points finish on the
  sampled update, so the host has already removed the prop. Its terminal
  X and Y in the native events are **original-only observations**.
  All earlier visible prop positions and the final end marker are checked.
  A different completion boundary stops this specialized check.
* **Painwheel.** Setup object 34 reaches the native marker limit on
  Turn and Jump. Every marker runs through the normal x86 selector,
  scripts and predicates. The probe then verifies the outer clock at
  00498E82–00498ED1 using those 501 measured rescan and removal flags.
  It requires one initial call and 500 further calls before running the
  terminal timer and movement pass. This limit applies only to the
  measured setup, with the owner's completion signal clear.

The comparison reports a first difference even if later samples cannot
be paired. Any missing position before the end marker is also recorded
as incomplete position coverage. The normal return status is nonzero
if any comparison differs or stops.

## W47 check

Of 40 overlapping inputs, 24 had a stopped original and 16 served as
controls. The revised measurements established all 24 last updates.
W47 matched all 16 Fukua, 6 of 12 Painwheel and 8 of 12 Annie inputs.
The 20 earlier incomplete verdicts became 14 matches and six visible
differences on Painwheel's child 34. On those six, the final original
record is 10 with one tick left and pose 1327. W47 shows 11 with no
ticks left and pose 1328. The other four Annie cases already differed
on tick zero. Their later prop counts also differ, so their position
coverage remains incomplete. All 40 restore replays reproduced the
host's emitted samples. The 40 cases are part of the main 220 and
cannot be added to the main sample count.

## Validated aggregate

Use a fresh host directory for each build. The W47 reference anchor
remains separate. The ordinary runner can reuse copied original
`.z` files when their dependency digests match.

```powershell
$evidence = "build/agent-character/p14/release"
python -B scripts/roster_intros.py --fast --build build/roster-w48 --out "$evidence/w48-intros"
python -B scripts/roster_intro_endings.py --build build/roster-w48 --baseline "$evidence/w48-intros" --reader build/intro-tools/occupancy.exe --out "$evidence/w48-endings"
python -B scripts/roster_intro_merge.py --build build/roster-w48 --baseline "$evidence/w48-intros" --endings "$evidence/w48-endings" --reader build/intro-tools/occupancy.exe --anchor "$evidence/w47-intros" --out "$evidence/w48-combined.json"
```

The ordinary and ending comparisons can exit nonzero while recording
differences. The merge succeeds only after validating the reports,
including the installed data, script digests, host executable and
native reference keys. Use the same reader executable for both the
ending and validation steps. The validator reruns all normal and
restored host traces and checks both inputs and outputs against the
saved bytes. It also compares each continuation with its old prefix,
checks that controls did not change and recalculates the verdicts.
Only the 220 unique inputs contribute to the combined counts. The
combined JSON is accepted by `roster_first_pass.py --evidence`.

The W48 run preserved the W47 native keys. The ordinary report had
168 matching inputs, 32 differences and 20 incomplete inputs. The
continuations added 20 matches. The merged report at
`build/agent-character/p14/release/w48-combined.json` records
188 matches out of 220 with 50,922 paired body samples, 48,934
paired prop samples and zero restore differences. The four Annie
Wave to Audience inputs with missing positions already differed
before the end of the comparison. Fukua's last hidden Glowball
location remains a native-only observation.

