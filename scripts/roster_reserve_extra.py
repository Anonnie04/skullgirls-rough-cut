"""Strike controls for Fukua's legacy FOIT normal names."""

from pathlib import Path
import re

from filia_inventory import B, D, F, _first_contact
from roster_inventory import load_table
from roster_named_assists import headers
from roster_reserve import host, measure
from roster_reserve_tools import parser, runner, verify

NORMALS = {"Jab": "LP", "Short": "LK", "Strong": "MP", "Fwd": "MK", "Fierce": "HP", "RH": "HK"}


def cases(binary, data, name):
    if name != "fukua":
        raise ValueError("Legacy strike controls only apply to Fukua")
    moves = load_table(name, binary.with_name("skullgirls-foit-dump" + runner.EXT), data)["moves"]
    labels = headers(binary, data, [name])[name]
    entries = next(m["transitions"] for m in moves if m["name"] == "Assist_Called_DoAction")
    if len(entries) != len(labels):
        raise ValueError("Changed assist dispatcher")
    seen = set()
    for label in dict.fromkeys(labels):
        ordinal = labels.index(label)
        target = entries[ordinal]["target"]
        m = moves[target]
        match = re.fullmatch(r"([sc])\.(\w+)", m["name"])
        if not match or match[2] not in NORMALS:
            continue
        button = match[1] + NORMALS[match[2]]
        if not label.endswith("_" + button) or button in seen:
            raise ValueError("Unexpected Fukua assist alias")
        seen.add(button)
        height = _first_contact(m)[2]
        for side in (1, 2):
            for right in (True, False):
                guard = (F if right else B) | (D if height == 2 else 0)
                for other in (name, "filia"):
                    for intent, defense in (("hit", 0), ("block", guard)):
                        ident = f"{name}.vs-{other}.p{side}.{intent}-{ordinal}.{'r' if right else 'l'}"
                        yield dict(id=ident, character=name, player=side, right=right,
                                   name=label, ordinal=ordinal, target=target, probe="strike",
                                   opponent=other, gap=95, behind=215, intent=intent, defense=defense)
    if seen != {prefix + button for prefix in "sc" for button in NORMALS.values()}:
        raise ValueError("Missing Fukua normal")


if __name__ == "__main__":
    cli = parser(__doc__, "roster-reserve-extra")
    args = cli.parse_args()
    args.character = args.character or ["fukua"]
    files = [Path(__file__), *(Path(__file__).with_name(f + ".py") for f in
              ("filia_named_assists", "roster_named_assists", "roster_reserve", "roster_anchors",
               "roster_categories", "roster_inventory", "roster_contacts", "roster_predicates",
               "roster_spawn_scene", "roster_animation_flags", "roster_entities"))]
    raise SystemExit(verify(args, "legacy named strike controls", files, cases, measure, host, restore=True))
