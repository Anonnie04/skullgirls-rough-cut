# Paired child objects

[The point comparison](roster-comparison.md) measures two fighters. A child can
change a fighter's state without a hitbox. Valentine’s Syringe Load, for
example, changes the spawner's slot 99 during initialization. Ignoring that
child because its first sprite is empty would skip a gameplay write.

## What is measured

`scripts/roster_entities.py` handles non-striking children in the paired
fixture. Each permitted root must pass a recursive check of every descendant,
including cycles, each variant, tick scripts, the initializers and all sprite
geometry. A hit descriptor with zero damage still disqualifies the tree.
An unknown relation, character callback, interactive box or request outside
the audited set stops the replay. The existing local-only effect rules still
apply to the same previously supported inputs.

The adapter loads the installed child definitions, places each actor in a
cleared private slot and binds separate team-owner, opponent and immediate
spawner pointers. The original code at `0049A320` places it from the carrier
and the authored offset. The original condition evaluator at `0046DC00`,
command scan at `0049876D`, record clock at `00499EF5`, script dispatch at
`004918C0`, timer pass at `0049B931` and floor routine advance the actor.
Branches are resolved from native state on each run. New descendants are
updated in the same pass. Destroyed children keep their storage for any
surviving descendant. The allocation limit is 48 slots per side per replay.
The reference stops if another slot is required.

For a tree with random operands, the adapter requires an untouched scene
stream and initializes it to the paired fixture’s seed of 1 before the first
such request. It refuses to overwrite a prior draw. The counted and fast
fixtures are tested against each other, including repeated use of the same
worker across fighters.

## Limits and reproduction

Matched results cover the published point fields over the input interval.
They do not certify each child's path, rendering, palette, lifetime or
off-screen behavior. [Paired projectiles](roster-projectiles.md) have their
own contact handling. Linked captures, last-contact-dependent scripts, scene
services and persistent companions require further measurement. Use
[the current issue index](roster-open.md) to find exact stopping ticks.

```powershell
python -B tests/roster_entities_test.py --dump build/parity-release/skullgirls-foit-dump.exe
python -B tests/roster_compare_test.py
```
