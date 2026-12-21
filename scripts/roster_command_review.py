"""Classify residual input destinations and probe unsubmitted Stand commands."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from filia_inventory import B, F, D, U, LP, LK, mirror
from roster_inventory import CHARACTERS, DEFAULT_DATA, DEFAULT_DUMP, load_table
from roster_scenarios import _label, _stream, _threshold, _visible
from roster_first_pass import save_rows, save_json

COMMANDS = {
    "umbrella": ("s.Taunt_Kara",),
    "cerebella": ("s.GorillaThrow", "s.SuperThrow"),
    "fukua": ("s.CmdThrow", "s.ArmoredCmdThrow", "s.SuperThrow"),
}


def command_probes(table):
    slug = table["entity_name"].lower()
    moves = table["moves"]
    ids = {g["name"]: g["index"] for g in moves}
    start = ids["Stand"]
    for name in COMMANDS[slug]:
        target = ids[name]
        links = [edge["condition"] for edge in moves[start]["transitions"] if edge["target"] == target]
        rotation = name in ("s.Taunt_Kara", "s.SuperThrow")
        if rotation:
            # The installed test reads local turn counter 23, requiring
            # more than five consecutive eighths of a turn before LP+LK.
            cond = next(c for c in links if _stream(c) == [LP | LK] and
                        any(t[0] == 17 and t[2] == [1, 0x23] and t[4] == [0, 0x40a00000]
                            for t in c["steps"][0]["tests"]))
            motion = [B, B | D, D, D | F, F, U | LP | LK]
            if name == "s.Taunt_Kara":
                # The extra hash predicate reads slot b0. Cutie Ptooie
                # publishes it on its first record and lists this link.
                # Keep the measured miss if the turn count is insufficient.
                lead = ids["s.CutiePtooie"]
                opener = next(e["condition"] for e in moves[start]["transitions"] if e["target"] == lead)
                motion = _stream(opener) + [D, F, U | LP | LK]
        else:
            cond = links[0]
            motion = _stream(cond)
        grab = "Throw" in name
        category = "throw" if grab else "special"
        tail = 650 if _threshold(cond) else 260
        masks = [0] * 4 + motion + [0] * tail
        for opponent in (slug, "filia"):
            for player in (1, 2):
                for right in (True, False):
                    active = masks if right == (player == 1) else list(map(mirror, masks))
                    frames = [[a, 0] if player == 1 else [0, a] for a in active]
                    ident = f"{slug}.vs-{opponent}.p{player}.command-{_label(name)}.{category}.{'r' if right else 'l'}"
                    yield dict(id=ident, character=slug, opponent=opponent, player=player, facing_right=right,
                               meter=[500, 500], gap=95, category=category, source=start, primary_target=target,
                               expected_move=_visible(moves, target), requires="", intent="throw" if grab else "move",
                               frames=frames)


def route(dest, origins):
    """Partition reviewed destinations by the context of their actual incoming links."""
    name = dest["name"]
    if origins == {"Assist_Called_DoAction"}:
        return "assist-dispatch"
    if name.startswith("Intro_"):
        return "intro"
    if name.startswith(("TagOut", "TagIn", "Possibly_Called", "AlphaCounter", "DHC")):
        return "team"
    if name.startswith(("Tech_", "Burst_From_")):
        return "recovery-or-burst"
    if "Block" in name:
        return "defense"
    if name in ("Normals", "FlyingNormals"):
        return "normal-dispatch"
    if name.startswith(("Crouch", "Uncrouch", "Walk", "Dash", "ButtonDash", "Jump_Start", "SuperJump_Start",
                        "AirDash", "AirBackdash", "DoubleJump_", "BackdashJumpStart")):
        return "movement"
    if origins & {"Stand", "Normals"}:
        return "direct"
    if "Kara" in name or "SnapOut" in name:
        return "kara-or-snap"
    if name.startswith(("Reverse_j.", "NewChain_j.", "j.WK_Kick_", "j.MK_Float")):
        return "air-follow-up"
    if name.startswith(("Sekh", "s.Sek_", "j.Sek_", "GrabMode_", "WhipStance_", "DragonStance_")):
        return "stance"
    return "other-follow-up"


def classify(review, slug):
    folder = review / slug
    listing = json.loads((folder / "inventory.json").read_bytes())
    queue = [json.loads(line) for line in (folder / "queue.jsonl").read_bytes().splitlines()]
    expected = {r["target"]: r for r in queue if r["kind"] == "inspect"}
    moves = listing["moves"]
    observed = {m["index"] for m in moves if m["native_cases"]}
    direct = set()
    for dest in listing["destinations"]:
        target = dest["target"]
        if target not in expected:
            continue
        item = expected.pop(target)
        if (dest["scenario_ids"] or dest["proposed_ids"] or dest["name"] != item["name"]
                or item["incoming"] != len(dest["links"])):
            raise ValueError(f"{slug}: inventory and queue disagree on {target}")
        source_ids = {link[0] for link in dest["links"]}
        origins = {moves[i]["name"] for i in source_ids}
        group = route(dest, origins)
        if group == "direct":
            direct.add(dest["name"])
        visible = dest["visible"]
        status = ("seen" if target in observed else
                  "successor-only" if visible in observed else "unseen")
        # Preserve each incoming ordinal in the source inventory. This
        # index merely identifies a representative and its command shape.
        representative = next((link for link in dest["links"] if moves[link[0]]["name"] == "Stand"),
                              dest["links"][0])
        yield dict(character=slug, target=target, name=dest["name"], route=group, observation=status,
                   immediate=target != visible, visible=visible, visible_name=moves[visible]["name"],
                   sources=sorted(source_ids), sources_seen=sorted(source_ids & observed),
                   first_source=moves[representative[0]]["name"], sample_link=representative,
                   shapes=sorted({link[2] for link in dest["links"]}),
                   representative_case=moves[target]["example_native"],
                   successor_case=moves[visible]["example_native"])
    if expected or direct != set(COMMANDS.get(slug, ())):
        raise ValueError(f"{slug}: uncovered direct inputs changed. Review the installed dispatcher.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--review", type=Path, required=True, help="Complete roster_first_pass inventory")
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=DEFAULT_DATA)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    dump = args.build / ("skullgirls-foit-dump" + DEFAULT_DUMP.suffix)
    review = json.loads((args.review / "summary.json").read_bytes())
    if hashlib.sha256(dump.read_bytes()).hexdigest() != review["dump_sha256"]:
        raise ValueError("Table extractor differs from the inventory")
    with (args.data / "characters-foits.gfs").open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != review["table_sha256"]:
            raise ValueError("Installed fighter data differs from the inventory")
    output, probes = [], []
    summary = dict(review_host=review["simulator_sha256"], characters={})
    for slug in CHARACTERS:
        batch = list(classify(args.review, slug))
        output.extend(batch)
        summary["characters"][slug] = dict(routes=Counter(r["route"] for r in batch),
                                           observations=Counter(r["observation"] for r in batch))
        if slug in COMMANDS:
            table = load_table(slug, dump, args.data)
            probes.extend(command_probes(table))
    summary.update(destinations=len(output), immediate=sum(r["immediate"] for r in output),
                   routes=Counter(r["route"] for r in output), observations=Counter(r["observation"] for r in output),
                   probes=len(probes), frames=sum(len(c["frames"]) for c in probes))
    save_rows(args.out / "commands.jsonl", probes)
    save_rows(args.out / "classified.jsonl", output)
    save_json(args.out / "summary.json", summary)
    print(summary["destinations"], "destinations,", summary["probes"], "additional trials")
    print(dict(summary["routes"]), dict(summary["observations"]))


if __name__ == "__main__":
    main()
