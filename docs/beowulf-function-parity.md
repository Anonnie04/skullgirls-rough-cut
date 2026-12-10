# Beowulf function parity audit

**Correction verified on 2026-12-10:** the capture, reset, timer and immediate-loop
mismatches found below have been corrected. The bounded native comparisons now
pass. This establishes agreement for the tested branches, not complete native
function or full-match equivalence.

## Corrected implementation and validation

- Capture hit increments (`73`) and signed damage (`74`) are independent events.
  Hit-only, damage-only, multiple-hit and negative-damage events reach the host
  without inventing or dropping HUD hits. Legacy adapters keep their existing
  request behavior.
- Each evaluator pass clears the native transient slots. Conditional variants
  finish choosing the amount before capture settlement. Settlement updates the
  host and live victim health before subsequent links inspect that victim.
- Immediate passes use generic authored links, including conditional self-links.
  Eligibility is cached and consumed at the next record update. The old
  Fisherman/Bulldog and held-normal move-number exceptions are removed.
- The loop permits one update plus 500 repeats, preserves authored multi-tick
  record durations, and retains a cached link across the repeat limit. Final
  passes advance timers using native integer conversion; immediate passes skip
  that timer block. Ground/air slot `3e` is republished after transient reset,
  as in the original evaluator.

The final adapter header SHA-256 is
`f98eaf18d45e90828d5d7fb2bad34f1d4f87d1835e477cacd6de4134e6fa557c`.
`output/beowulf-function-audit/native-comparison-fixed.json` records:

| Native comparison | Final result |
| --- | --- |
| Capture gates/counters | 0 mismatches / 25 cases |
| Slot `80` timer arithmetic | 0 mismatches / 12 cases |
| Transient record reset | Matches; no stale callback |
| Immediate repeat limit (`00498e82..00498ed1`) | Matches: 501 updates |
| Immediate capture-before-link dispatch | Native callback order retained in 5 probes |

All five focused CTest cases pass: `foit-script`, `foit-capture`, `foit-damage`,
`beowulf-playback` and `beowulf-capture-gameplay`. The playback checks cover
generic/self links, record duration, final-pass timers, the repeat limit,
cached eligibility and settlement before victim reads. Asset-backed gameplay
checks cover independent hit/damage channels, signed healing, five grab entries,
chair pickup and finishers, held-LP Hype, rollback replay, launcher chains and
the Annie regrab sequence in both facings. The Release runtime is rebuilt.

The broader suite still stops at `Combat damages Parasoul: 124 facing=1`.
The pre-correction adapter reproduced that same failure; this change does not
resolve that separate crouching-LK issue. Logs are retained in
`output/beowulf-function-audit/fixed-tests.log` and `fixed-broad-test.log`.

The following sections retain the initial audit and its pre-correction results.

## Pinned evidence

The installed `steamapps/common/Skullgirls/SkullGirls.exe` has SHA-256
`c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509`.
This matches the executable hash in `output/SkullGirls.cpp`. Function addresses
below apply to that build only. The audited `src/beowulf.hpp` has SHA-256
`c8d2047bef5380ca0a28352730037d9f1600380186f5151ed6de216f3b26d8c0`.

The audit used the recovered Ghidra output, original instruction bytes decoded
with Capstone, and Unicorn execution of bounded native instruction ranges.
The C++ probe includes the actual current adapter header and links the existing
Release libraries. It does not implement a second copy of the adapter logic.

Machine-readable results: `output/beowulf-function-audit/native-comparison.json`.
Disassembly and extracted helper pseudocode are in the same directory.

## Initial findings (before correction)

| Behavior | Original evidence | Adapter before correction | Initial result |
| --- | --- | --- | --- |
| Capture hit count | `FUN_004978c0`, `00497c2e..00497c59`: truncate slot `73`; a positive integer increments the victim's hit count by that integer and invokes `004a3420`. Damage is not required. | `flush_capture_damage()` queues one damage request only when `73 != 0` and `74 > 0`; HUD hit counting is tied to damage requests. | Different. `(73,74)=(1,0)` adds one native hit but no adapter request. `(2,250)` adds two native hits but queues one adapter damage event. |
| Capture damage dispatch | `00497c59..00497c69`: truncate slot `74`; any nonzero signed integer reaches the damage path, independently of slot `73`. | Slot `73` gates damage and negative amounts are rejected. | Different. `(0,250)` reaches native damage processing but queues nothing in the adapter. These probes stop before scaling/health commit. |
| Transient record values | `FUN_0049a7f0`, `0049a9bd..0049a9d1`: clear slots `73` and `74` before evaluating the current record. | `load_frame()` does not clear both slots. Flush clears `73` after a queued request but retains `74`. | Different. With prior `(1,250)` and an empty record, the adapter queues stale damage; the native initializer clears both values. |
| Immediate processing | `FUN_0049a7f0`, `0049b8ef..0049b92c`: when `3a != 0`, call capture processing `004978c0(0)`, then conditional-link evaluation `004985c0(0, ...)`, and return before timer updates. | Checks selected immediate links (`317 -> 318`, `326 -> 327`, held LP/MP), and starts the chosen target directly. Timers have already advanced. | Same broad need to inspect links between immediate passes, but not equivalent scheduling or link machinery. |
| Timer arithmetic | `0049b941..0049b96f`: slot `80` is truncated to an integer, moved one toward zero, then stored as float. | Subtract/add one from the float, clamping at zero. | Different for fractional values: `1.9 -> 0` natively, approximately `0.9` in the adapter. Integer inputs tested agree. |
| Immediate-loop control | `FUN_00498ae0` calls `00499980` once, then repeats while `3a != 0`, the native stop flag is absent and the repeat count is below 500. `00499980` consumes cached eligible links and advances records; it calls `0049a7f0`. | A 32-pass local loop combines record advancement and selected direct transitions. | Structurally different; not a port of the original control flow. |

The hit-count issue is relevant to real authored data, not just fractional or
negative test inputs: Beowulf move 170, `s.ThrowToGrabMode`, record 0 sets slot
`73` to one without assigning slot `74`. Native hit bookkeeping therefore
cannot be modeled solely as “one hit for every positive damage request.” This
does not by itself prove the supplied clip's complete hit count or damage.

`004985c0` evaluates conditional links into per-entity eligibility bits. The
subsequent `00499980` consumes those bits when choosing the next move. The
adapter's immediate `start()` shortcut is not an exact copy of either helper.

## Initial executed checks and continuing limits

- Capture gates/counters: **18 mismatches in 25 synthetic cases**.
- Slot `80` timer arithmetic: **2 mismatches in 12 cases**.
- Immediate dispatch tail: **5 cases** logged capture processing followed by
  generic conditional-link evaluation, for move IDs 112, 184, 300, 317 and 326.
  These callbacks were intercepted, not fully executed.
- Record-reset block: native clears both transient values; the adapter queues
  the stale 250-damage fixture instead.

These are direct executions of the original instruction bytes, with a pinned
hash and explicit entry/exit addresses. They are **basic-block tests**, not full
function or full-game emulation. Capture hit notification was intercepted after
the native counter increments. Immediate attachment/link callbacks were logged
and returned. Rendering, dynamic category lookup, health commit, team
multipliers, full link selection, Hype callbacks and the clip's complete route
are not verified by these probes. Synthetic states are not all claimed to occur
in normal play. The reproduced differences are sufficient to disprove full
function equivalence, not to quantify all gameplay differences.

The existing damage-arithmetic test for `0049dd80` is a separate, narrower audit;
even matching that arithmetic would not establish equivalent record scheduling,
hit bookkeeping or capture settlement.

## Reproduction

Build `scripts/beowulf-parity-probe.cpp` as Win32 C++17 with `/MD`, including
`src`, and link the existing Release `skullgirls_sprite`,
`skullgirls_sprite_assets` and `skullgirls_gfs` libraries. The local audited
build command is retained in `output/beowulf-function-audit/build-probe.cmd`.

```powershell
python scripts/compare-beowulf-functions.py `
  --exe D:/Steam/steamapps/common/Skullgirls/SkullGirls.exe `
  --runner output/beowulf-function-audit/probe.exe `
  --module-dir D:/Steam/sg_decode_tools `
  --module-dir output/native-compare-deps `
  --report output/beowulf-function-audit/native-comparison-fixed.json `
  --require-match
```

With `--require-match`, any mismatch in the capture, timer, reset or repeat-limit
comparisons fails the command. The report continues to state the limits of the
probes; a successful bounded comparison does not assert whole-game parity.
