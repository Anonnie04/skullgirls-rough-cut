"""Additional Parasoul control inputs and a standalone combo-recovery comparison.

Use --emit FILE to generate the inputs. Without --emit this runs the paired
reference comparator, preserving the dependency keys of existing controls.
"""
import argparse
import importlib.util
from itertools import product
from pathlib import Path
import sys

from filia_inventory import LP, MP, HP, LK, MK, HK, B, F, D, U, mirror
from roster_first_pass import save_rows

CHARACTERS = frozenset({"parasoul"})
GROUPS = ("bounce", "super", "air", "defense", "kara")
BUTTONS = (("wp", LP), ("wk", LK), ("bwk", B | LK), ("mp", MP), ("mk", MK), ("dmk", D | MK))
ATTACKS = (132, 133, 134, 135, 136, 141, 159, 160)
# Keep the full timing scan separate from the six-button matrix at tick 37.
EDGES = (*range(29, 37), *range(38, 43), 46, 47, 48)
SETUPS = tuple(product(("parasoul", "filia"), (1, 2), (True, False)))


def _trial(label, source, link, public, commands, *, tail=118, dummy=(),
           category="cancel", gap=80, check_source=True, setups=SETUPS):
    attack = commands + [0] * tail
    other = list(dummy) + [0] * (len(attack) - len(dummy))
    for opponent, player, right in setups:
        frames = []
        for a, b in zip(attack, other, strict=True):
            if right != (player == 1):
                a, b = mirror(a), mirror(b)
            frames.append([a, b] if player == 1 else [b, a])
        ident = f"parasoul.vs-{opponent}.p{player}.first-{label}.{category}.{'r' if right else 'l'}"
        row = dict(id=ident, character="parasoul", opponent=opponent, player=player,
                   category=category, facing_right=right, gap=gap, intent="move",
                   meter=[500, 500], source=source, primary_target=link, expected_move=public,
                   requires="", frames=frames)
        if check_source:
            row["source_move"] = source
        yield row


def generate(groups=GROUPS):
    """Full orientation matrix per family, plus one single-button timing sweep."""
    idle = [0] * 4
    jump = idle + [U] * 4
    if "bounce" in groups:
        dive = jump + [0] * 14 + [D | MK]
        for i, (name, button) in enumerate(BUTTONS):
            yield from _trial("bounce-" + name, 142, 143 + i, ATTACKS[i], dive + [0] * 14 + [button])
        for tick in EDGES:
            yield from _trial(f"bounce-t{tick}", 142, 143, 132, dive + [0] * (tick - len(dive)) + [LP],
                              setups=(("filia", 1, True),))
    if "super" in groups:
        for name, direction, buttons, move in (("scope", F, LP | MP, 220), ("brigade", F, LK | MK, 224),
                                                ("hunting", B, LP | MP, 221)):
            command = idle + [HP] + [0] * 22 + [D, D | direction, direction | buttons]
            yield from _trial("cancel-" + name, 122, move, move, command, tail=330)
    if "air" in groups:
        toss = jump + [0] * 4 + [D, D | B, B | LK]
        for i, (name, button) in enumerate((*BUTTONS, ("hp", HP), ("hk", HK))):
            # The air tear does not have to make contact to enable this link.
            yield from _trial("toss-" + name, 201, 151 + i, ATTACKS[i], toss + [0] * 14 + [button],
                              gap=500, category="projectile", tail=195)
        yield from _trial("launch-sj", 130, 53, 64, idle + [D | HP] + [U | F] * 35)
    if "defense" in groups:
        yield from _trial("air-push-t25", 424, 427, 428, jump + [B] * 17 + [B | LP | MP] + [B] * 18,
                          dummy=jump + [0] * 3 + [LP], category="contact", check_source=False)
        yield from _trial("air-guard", 69, 402, 402, jump + [B] * 18, dummy=jump + [0] * 3 + [HP],
                          category="contact", check_source=False)
    if "kara" in groups:
        yield from _trial("kara-air", 132, 175, 174, jump + [LP, LP | LK], dummy=jump, category="contact")
        yield from _trial("kara-back", 112, 163, 165, idle + [LP, B | LP | LK], category="contact")


def _private_recovery():
    # The original module's participants hook closes over its module globals.
    # Keep the base fixture and its recovery list untouched, including imports
    # that run in the same Python interpreter.
    source = Path(__file__).with_name("roster_combo_recovery.py")
    spec = importlib.util.spec_from_file_location("_parasoul_recovery", source)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.CHARACTERS = adapter.CHARACTERS | CHARACTERS
    adapter.RECOVERY["parasoul"] = {20}  # Stand
    return adapter


_recovery = _private_recovery()
affects = _recovery.affects
configure = _recovery.configure


def install():
    import parasoul_followups as extension
    import roster_native

    runner = roster_native.runner
    if extension in runner.SCENE_FIXES:
        return runner
    roster_native.install()
    base = runner.dependencies

    def dependencies(args, dump, character=None):
        sources = base(args, dump, character)
        if character in CHARACTERS:
            file = Path(extension.__file__)
            sources[file.name] = runner.key([runner.filia.digest(file),
                                              runner.filia.digest(Path(_recovery.__file__))])
        return sources

    runner.SCENE_FIXES = (extension, *runner.SCENE_FIXES)
    runner.dependencies = dependencies
    return runner


def emit():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", type=Path, required=True)
    parser.add_argument("--group", action="append", choices=GROUPS)
    args = parser.parse_args()
    cases = list(generate(args.group or GROUPS))
    save_rows(args.emit, cases)
    print(len(cases), "trials,", sum(len(row["frames"]) for row in cases), "frames")


if __name__ == "__main__" and "--emit" in sys.argv:
    emit()
elif __name__ in ("__main__", "__mp_main__"):
    _runner = install()
    if __name__ == "__main__":
        raise SystemExit(_runner.main())
