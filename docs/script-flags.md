# Script flags on related entities

The local export in output/SkullGirls.cpp supplies three parts of the behavior.

- FUN_0048bec0 selects the entity. The implemented paths use self, parent, opponent, captured entity, last contact and spawner.
- FUN_0048bf30 reads a single flag, including when the operand also has the word-write modifier.
- FUN_0048c150 truncates the assigned number to an integer. Zero clears and other integers set the flag. With the word modifier it fills the containing 32-bit word. The three native words start at entity offset 0x2c4.

| Entity | Single flag | Word destination |
| --- | --- | --- |
| Self | 0x20 | 0x22 |
| Parent | 0x28 | 0x2a |
| Opponent | 0x30 | 0x32 |
| Captured entity | 0x60 | 0x62 |
| Last contact | 0xa0 | 0xa2 |
| Spawner | 0xb0 | 0xb2 |

Opponent writes update the current script's immutable view by replacement. Changed flags are queued individually for the existing combat commit path. Missing modeled flags remain unknown. The script tests exercise same-frame reads, saved state, replaying queued writes, word boundaries, and child-to-parent and spawner propagation.

Coverage is limited to modeled flags and valid integer indices. The capture and last-contact paths share the destination resolver. Last-contact writes use the same change queue logic as opponent writes. Captured state is updated directly and passed to the release script.

## Verification

The local Windows Release runner passed 19,504 cases per relation against the pinned original dispatcher at 0x48c260, with zero mismatches. Each run includes 48 additional checks comparing the entire first word after self and related writes. Unit tests cover the other two words, deferred replay, unsupported flags and saved state. These checks do not compare recorded retail matches.

Run from the repository root with pefile and unicorn available.

```powershell
foreach ($relation in 'capture','contact') {
    python scripts/compare-foit-capture.py --exe ../steamapps/common/Skullgirls/SkullGirls.exe --runner build/Release/foit-capture-test.exe --relation $relation --module-dir output/native-compare-deps
}
```
