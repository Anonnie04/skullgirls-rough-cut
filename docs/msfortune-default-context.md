# Ms. Fortune default-suite reset contexts

The C63 default suite fails at “Quarter-circle back and LP calls a detached
head.” The fixture resets at the previous scenario's starts, then teleports
both bodies. In the mirrored Head Spike case it requests body X 1200 and
opponent X 450, but recovery actually ends at X 765 and X 1013.57, with Fortune
facing right. The fixture then enters its fixed rightward “back” motion.
That is a forward command in the recovered context and selects 182 instead
of recall 160. The right-facing control remains at 500/1250 and selects 160.

The patch declares the same intended starts before reset. It fixes three
fixtures: head lifecycle, Nom Nom Nom, and the bilateral combat matrix.
Every assertion remains unchanged, including guard tick 15, all eight bite
damage pulses, capture/release, recovery, the voice event, save/restore and
painted head pixels. No runtime function or timing constant is changed.

With only the first context corrected, the full suite reaches the blocked
Nom Nom Nom check. Declaring that fixture's starts fixes it with the original
guard timing. The final blocker is the mirrored s.WP combat case, corrected
by declaring the combat matrix's starts before reset.

## Original controls

`scripts/msfortune_default_context.py` measures eight complete unseeded
timelines: legal jump→QCB+HP Head Spike or QCB+LP Head Bowl, recovery, and
held QCB+LP recall, in both player assignments and both facings. All eight
reach their intended commands and reattach, through 3696 native ticks.

The native point uses the original input packer 0046C440, command scan
0049876D and record selector 00499EF5. The head uses the same native record
clock; scripts execute through 004918C0. The existing head adapter binds its
owner/opponent through 0049A412 and uses the native suppression block at
0049A5CE. This panel does not add a second command recognizer or infer a
replacement timing constant.

In the Spike controls, original recovery at 209 remains headless and retains
the declared facing and X 500/X 1200. Recall 160 starts at 212. The Bowl positive
controls recover at X 551.5/X 1148.5, retain the declared facing, and accept the
same recall tick. The saved verifier checks each complete bank and its
outcome; five offline tests reject reversed facing, missing detach/reattach
and the wrong command tick.

This native panel proves point command/facing/headless continuity. The
paired fixture excludes Head Spike's friendly strike against its own head.
It does not establish full self-contact, Nom Nom Nom capture equivalence,
live team lifetime or rendered-pixel equivalence. Those runtime checks are
retained in the default suite, with their existing scope.

Native report: `build/agent-msfortune/default-context-native/report.json`,
SHA256 `4626495ab939ed2bab7b9dd58f739095c40ef7cf8b03154163b326779c96b537`.
It binds each reference file, all native fixture dependencies, the installed
executable and the unchanged exporter. No global `original_*.py` helper was
added or changed.

## Private C63 validation

The private candidate is `build/agent-msfortune/default63/bin/msfortune-moves-test.exe`,
SHA256 `7d44cb72bcd80343da038ee9f79ad7a27877e4c183266dd61f21b62707e2a3c3`.
It uses all 118 raw C63 runtime sources, with aggregate
`b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`.
Only `tests/msfortune_moves_test.cpp` differs among the 212 frozen inputs.
The final link uses all nine sealed C63 libraries, including C63's
source-derived netplay handshake ID, and all four sealed support objects.
Earlier diagnostic links used C62 libraries and were offline probes only.

`build/agent-msfortune/default63/pins.json` binds the actual sources, test
inputs, libraries, objects, compiler response files and executable. Its
SHA256 is `52312bd1b49771ec8ed7b69cfbb1a4be0431228b2ae7476db736c0f306fcab22`.

The complete default suite passes, preserving every damage, capture and
recovery check. The output is `build/agent-msfortune/default63/default-final.log`,
SHA256 `8c2721d023be219ac9f041658161af8510c0a2e1b62cdb21f9d89aa860d935d0`.
The focused 16 legal Cat Call checks also pass, including restore immediately
before the cancellation marker.

The unchanged strict 32 head-cycle panel checks all 16576 ticks. All 32 cases
agree on every field after tick zero. The 32 raw birth-row mismatches remain
explicit, with zero intent failures and zero rollback differences. Normal
and restored outputs both hash to
`10a4e956d2cd17120223ab9207214bc56dfe681f59715061aac4c2862c46f6df`.
The complete audit is `build/agent-msfortune/head-cycle-default63/full-audit.json`.
The unresolved birth phase and broader acceptance limits remain in
[the head-cycle notes](msfortune-head-cycle.md).

The patch is `build/agent-msfortune/default-starts63.patch`, SHA256
`4829eb92f53d0a3abcad60062da18e992fefad0256c19334a91f8a20c1b86791`.
It passes `git apply --check` against the frozen shared source.

```powershell
build/agent-msfortune/default63/bin/msfortune-moves-test.exe runtime/data02
build/agent-msfortune/default63/bin/msfortune-moves-test.exe runtime/data02 --head-cancel
python -B scripts/msfortune_default_context.py --out build/agent-msfortune/default-context-native --cache build/agent-msfortune/default-context-original --verify-only
python -B tests/msfortune_default_context_test.py -v
python -B scripts/msfortune_head_audit.py --run build/agent-msfortune/head-cycle-default63 --host build/agent-msfortune/default63/bin/msfortune-moves-test.exe --out build/agent-msfortune/head-cycle-default63/full-audit.json --verify-only
```

The strict head comparison retains its raw failure classification for the
birth rows. This fixture correction does not close full character acceptance.
