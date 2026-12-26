"""Umbrella live guard switches from earned blockstun through assist entry.

Uses the existing original paired-contact, reserve and stage handoff routines.
The command is submitted after the mirror jab's hitstop ends, while the actual
blocked point still has positive blockstun. No guard or switch state is seeded.
"""
from pathlib import Path

from filia_inventory import B, F, HP, HK, LP, MP, MK, mirror
import parasoul_live_stunts as suite


def cases(character="umbrella"):
    if character != "umbrella":
        raise ValueError("This fixture owns only Umbrella")
    when = 22
    for opponent in (character, "filia"):
        for player in (1, 2):
            for right in (True, False):
                for slot, chord in ((1, MP | MK), (2, HP | HK)):
                    for meter in (99, 100, 500):
                        keys = [B] * when + [F | chord] + [0] * 59
                        enemy = [0] * 4 + [LP] + [0] * (len(keys) - 5)
                        if not right:
                            keys, enemy = [mirror(m) for m in keys], [mirror(m) for m in enemy]
                        yield dict(id=f"umbrella.vs-{opponent}.p{player}.live-guard-{slot}"
                                   f".{meter}.{'r' if right else 'l'}", character=character,
                                   opponent=opponent, player=player, right=right, slot=slot,
                                   action="stunt", meter=meter, when=when, keys=keys, enemy=enemy,
                                   ordinals=list(suite.stunts.ORDINALS[character]))


def outcome(case, native):
    rows, when = native["frames"], case["when"]
    if not any(row["blocks"] == 1 and row["blockstun"] > 0 for row in rows[:when]):
        return "The actual jab did not earn blockstun before the command"
    if rows[when]["stop"] != 0 or rows[when]["blockstun"] <= 0:
        return "The command did not occur after hitstop during earned blockstun"
    if case["meter"] < 100:
        if native["selected"] or any(row["active"] or row["slot"] for row in rows):
            return "The below-meter command selected a reserve"
    elif (native["selected"] != [[when, case["slot"]]] or not native["branch"]
          or rows[-1]["active"] != case["slot"]):
        return "The intended live guard switch did not reach its assist action"


_dependencies = suite.dependencies


def dependencies(args, dump):
    sources = _dependencies(args, dump)
    sources[Path(__file__).name] = suite.runner.filia.digest(Path(__file__))
    return sources


if __name__ == "__main__":
    suite.cases = cases
    suite.outcome = outcome
    suite.dependencies = dependencies
    raise SystemExit(suite.main())
