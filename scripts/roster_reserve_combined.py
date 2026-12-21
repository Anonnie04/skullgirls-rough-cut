"""Audit grounded reserves and overlapping original probes on one host build."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from roster_inventory import CHARACTERS
from roster_reserve import FIELDS
from roster_reserve_tools import runner, first_difference

# The output is an index of independently recorded runs. The composite
# key commits to all 17 W46 input keys and original JSON file digests.
PRIMARY = "305ec15165869d6291cfb22e648ca1651f0c02bc1552cc8f815e79b8466510ec"
CAMERA = "ab760c003cca07be5ad881b1bf4bfd54d8ad55116317343a7d869820a5864b65"
CHILDREN = "273f056616ac9f69d29badfa046d0e4e946bcde1fc01c89cdc91305ef9952587"
FOLLOWUP = "3019310075943c8f74939736be516ba68fba9eb5b511a96cf9a26e7640d6af95"
DIRECTION = "7dd4bf4e10b5029d72df11870d3671541aa28271e97975f759a9e241c137cddb"
KICK = "81997c2e3548d360ddabba20c97882da22819251e0844645b0b7940c9e18b493"
COMMANDS = "77c4e0609a4b3ffe89e2a78aeffe04f32585309cae776afb0ca2e90b98539cbb"
PUNCH = "2f3396db4bc27b9ab156a52b8157970c0bd2be379f5b76c3d277c4af9471b80b"
COMMAND_TARGETS = {"valentine": {200}, "robofortune": {164, 174}}
ENTRIES = {"squigly": {203, 188}, "marie": {165, 166, 167, 175, 176, 177}}
INVENTORY = "dff47cb54a69242d90783155300483b45907cd9cd9507951664a65cb91dbba8b"


def require(value, detail):
    if not value:
        raise ValueError(str(detail))


def inspect(case, result, original, *, punch=False):
    key = case["id"]
    rows = original["frames"]
    status = result["status"]
    require(result["original_ticks"] == len(rows) and result.get("reason") == original.get("reason"), key)
    fields = set(FIELDS[case["probe"]])
    if punch:
        from roster_reserve_punch import CONTACT_FIELDS
        fields.update(CONTACT_FIELDS)
    require(all(set(r) == fields and r["tick"] == i for i, r in enumerate(rows)), key)
    if status == "error":
        require(result["checked"] == 0 and (result.get("host_error") or result.get("reverse_error")), key)
        return
    require(result["checked"] == min(len(rows), result["host_ticks"]), key)
    for field, value in original.items():
        if field != "frames":
            require(result.get(field) == value, key)
    changed = result.get("first")
    if changed:
        tick = changed["tick"]
        if "length" in changed["differences"]:
            n = min(result["host_ticks"], len(rows)) if original.get("reason") else result["host_ticks"]
            require(tick == min(n, len(rows)) and n != len(rows)
                    and changed["differences"] == {"length": [len(rows), n]}, key)
        else:
            require(0 <= tick < result["checked"] and changed["original"] == rows[tick], key)
            diff = first_difference([rows[tick]], [changed["host"]])
            require(diff and diff["differences"] == changed["differences"], key)
    if not changed:
        require(result["host_ticks"] >= len(rows) and
                (result["host_ticks"] == len(rows) or original.get("reason")), key)
    expected = ("different" if changed or result.get("reverse") else
                "unsupported" if original.get("reason") else
                "unreached" if original.get("unreached") or not rows else "matched")
    require(status == expected, key)


def read(folder, name, binary, source):
    path = folder / (name + ".json")
    report_data = path.read_bytes()
    doc = json.loads(report_data)
    label, bank = {"camera": ("reserve camera and release order", CAMERA),
                   "children": ("reserve action children", CHILDREN),
                   "followup": ("reserve throw and anchor follow-up", FOLLOWUP),
                   "direction": ("reserve held direction", DIRECTION),
                   "kick": ("reserve kick contact", KICK),
                   "punch": ("reserve punch contact", PUNCH),
                   "commands": ("reserve command state", COMMANDS),
                   "reserve": ("grounded reserve actors", PRIMARY)}[source]
    require(doc["fixture"] == label and doc["character"] == name, path)
    require(doc["simulator_sha256"] == binary and doc["order_checked"] and doc["restore_checked"], path)
    require(runner.key(doc["reference_hashes"]) == bank, path)
    inputs = path.with_suffix(".jsonl").read_bytes()
    cases = list(map(json.loads, inputs.splitlines()))
    index = runner.key(cases)
    relative = f".reference/{bank}/{index}.json"
    require(doc["reference_key"] == index and doc["reference_file"] == relative, path)
    raw = (folder / relative).read_bytes()
    originals = json.loads(raw)
    results = doc["results"]
    ids = [c["id"] for c in cases]
    require(set(ids) == originals.keys() and len(set(ids)) == doc["cases"] == len(ids), path)
    require(ids == [r["id"] for r in results], path)
    require(Counter(r["status"] for r in results) == doc["counts"], path)
    require(sum(r["checked"] for r in results) == doc["checked"], path)
    rows = {}
    for c, row in zip(cases, results, strict=True):
        key = c["id"]
        require(c["character"] == name and c["opponent"] in (name, "filia") and c["player"] in (1, 2), key)
        require(c["probe"] in FIELDS, key)
        if source == "camera":
            require(c["probe"] == "throw", key)
        if source == "children":
            require(c["probe"] == "named" and c["target"] in ENTRIES[name], key)
        ref = originals[key]
        inspect(c, row, ref, punch=source == "punch")
        rows[key] = c, row, ref
    sources = dict(reference_key=index, reference_file=relative, reference_sha256=sha256(raw).hexdigest(),
                   inputs_sha256=sha256(inputs).hexdigest(), report_sha256=sha256(report_data).hexdigest(),
                   counts=doc["counts"], checked=doc["checked"])
    return rows, sources


def evidence(row, original):
    return dict(status=row["status"], checked=row["checked"], original_ticks=len(original["frames"]),
                reference_sha256=runner.key(original), result_sha256=runner.key(row))


def named_projection(rows):
    return [{k: r[k] for k in FIELDS["named"]} for r in rows]


def verify_followup(c, before, after):
    key = c["id"]
    if c["character"] == "marie" and c["probe"] == "named":
        # The isolated child bank ends immediately before the fist can
        # strike. Retain all earlier named fields and require the actual
        # original impact, recoil and exit on the live pair.
        require(c["target"] == 177 and c["gap"] == 1300 and not c["behind"], key)
        require(before.get("reason") == "child 35 overlaps isolated dummy", key)
        require(not after.get("reason") and not after.get("unreached"), key)
        require(before["dispatch"] == after["dispatch"] and after["dispatch"][2] == 177, key)
        require(before["moves"] == [[0, 178], [13, 179]] and
                after["moves"] == before["moves"] + [[129, 180]], key)
        prefix, rows = len(before["frames"]), after["frames"]
        require(prefix == 115 and len(rows) == after["exit_tick"] == 145 and
                after["departure"] == "NotPoint_ExitScreen_Taunt", key)
        require(before["frames"] == named_projection(rows[:prefix]), key)
        require(all(not (r["hits"] or r["blocks"]) for r in rows[:prefix]), key)
        impact, = after["impacts"]
        require((impact["tick"], impact["damage"], impact["child_stop"], impact["victim_stop"]) ==
                (prefix, 1000, 11, 16), key)
        hit = rows[prefix]
        require((hit["hits"], hit["blocks"], hit["p2_life"], hit["p2_stop"], hit["punch_stop"]) ==
                (1, 0, 14500, 16, 11), key)
        require(hit["p2_pose"] == impact["victim_pose"] and hit["punch_pose"] == impact["pose"], key)
        require(after["created"] == [35, 35, 32] and
                after["removed"] == [[33, 32, 1], [248, 35, 18], [304, 35, 18]], key)
        return prefix
    if c["character"] == "marie" and c["probe"] == "strike":
        require(c["target"] == 117 and before.get("reason") == "Marie s.HK conditional contact", key)
        require(not after.get("reason") and not after.get("unreached"), key)
        require(after["moves"] == before["moves"] and after["dispatch"] == before["dispatch"], key)
        prefix = len(before["frames"])
        require(prefix > 0 and len(after["frames"]) == prefix + 1 and after["linked_contact"] == prefix, key)
        require(before["frames"] == after["frames"][:prefix], key)
        require(all(not (r["hits"] or r["blocked"]) for r in before["frames"]), key)
        last = after["frames"][-1]
        require((last["hits"], last["blocked"]) == (int(c["intent"] == "hit"), int(c["intent"] == "block")), key)
        return prefix
    require(not after.get("reason") and after["frames"] and after.get("departure"), key)
    require(len(after.get("dispatch", [])) >= 3 and after["dispatch"][2] == c["target"], key)
    if c["character"] in COMMAND_TARGETS:
        require(c["probe"] == "named" and c["target"] in COMMAND_TARGETS[c["character"]], key)
        require(before["dispatch"] == after["dispatch"] and after["role"] == 0, key)
        require(not after.get("unreached"), key)
        if c["target"] == 200:
            boundary = 38
            require(len(before["frames"]) == 79 and len(after["frames"]) == 75, key)
            require(dict(after["crossing"])[37] == -91 and dict(after["crossing"])[38] == -181, key)
            require(after["moves"] == [[0, 201], [21, 202], [51, 203]], key)
        elif c["target"] == 164:
            boundary = 104
            require(len(before["frames"]) == len(after["frames"]) == boundary, key)
        else:
            boundary = 87
            require(before.get("reason") == "action did not finish in observation window" and
                    len(before["frames"]) == 480 and len(after["frames"]) == 226, key)
            require(after["head_slots"] == [[20, 4, 3], [107, 3, 2], [194, 2, 1]], key)
            require(after["departure"] == "Uncrouching", key)
    elif c["character"] == "eliza" and c["probe"] == "throw":
        require(before["dispatch"] == after["dispatch"] and before["moves"] == after["moves"], key)
        require(not after.get("unreached") and len(before["frames"]) == len(after["frames"]), key)
        if c["target"] == 150 and c["intent"] == "tech-last":
            expected = 1 if c["right"] else -1
            require(after["direction_changes"] == [[19, -expected, expected]], key)
            boundary = 21
            a, b = before["frames"][boundary], after["frames"][boundary]
            require(a["p2_facing"] != b["p2_facing"] and a["p2_x"] != b["p2_x"], key)
            require(b == dict(a, p2_facing=b["p2_facing"], p2_x=b["p2_x"]), key)
        else:
            boundary = len(before["frames"])
    elif c["character"] == "blackdahlia":
        require(c["probe"] == "throw" and c["target"] in (134, 135), key)
        require(bool(before.get("unreached")) == bool(after.get("unreached")), key)
        require(before["dispatch"] == after["dispatch"] and before["moves"] == after["moves"], key)
        require(len(before["frames"]) == len(after["frames"]), key)
        require(after["unlinked"] == 53 and after["write"] ==
                dict(tick=54, move=140, before=0, after=12, owner=0), key)
        boundary = after["write"]["tick"]
    elif c["target"] == 188:
        require(before.get("reason") == "scripted shared effect on reserve" and not before["frames"], key)
        require(after["moves"] == [[0, 189]] and 41 in after["created"], key)
        boundary = 0
    else:
        require(before.get("reason") == "action did not finish in observation window", key)
        require(before["dispatch"] == after["dispatch"], key)
        require(42 in after["created"] and 43 in after["created"] and after["actor_updates"] > 0, key)
        require(before["moves"] == after["moves"][:-1] and after["moves"][-1][1] == 214, key)
        if c["right"]:
            boundary = after["moves"][-1][0]
        else:
            # Child 42 writes owner flag 15. Return record 295:2
            # reads it to reverse a left-facing actor toward the anchor.
            enter, = (tick for tick, move in after["moves"] if move == 295)
            boundary = enter + 2
            a, b = before["frames"][boundary], after["frames"][boundary]
            require(a["facing"] == 0 and b == dict(a, facing=1), key)
    require(before["frames"][:boundary] == after["frames"][:boundary], key)
    return boundary


def combine(args):
    binary = runner.filia.digest(args.build / ("filia-trace" + runner.EXT))
    selected = args.character or list(CHARACTERS)
    require(len(set(selected)) == len(selected), "duplicate character")
    full = set(selected) == set(CHARACTERS)
    counts, changes, sources, seen = Counter(), Counter(), Counter(), set()
    losses, changed_matches, rejected = [], [], []
    characters, inventory = {}, {}
    keys = dict(reserve=PRIMARY, camera=CAMERA)
    folders = dict(reserve=args.reserve.as_posix(), camera=args.camera.as_posix())
    if args.children:
        keys["children"] = CHILDREN
        folders["children"] = args.children.as_posix()
    if args.followup:
        keys["followup"] = FOLLOWUP
        folders["followup"] = args.followup.as_posix()
    if args.direction:
        keys["direction"] = DIRECTION
        folders["direction"] = args.direction.as_posix()
    punch = getattr(args, "punch", None)
    if punch:
        require(args.children, "Punch validation requires the earlier child observations")
        keys["punch"] = PUNCH
        folders["punch"] = punch.as_posix()
    kick = getattr(args, "kick", None)
    if kick:
        keys["kick"] = KICK
        folders["kick"] = kick.as_posix()
    commands = getattr(args, "commands", None)
    if commands:
        keys["commands"] = COMMANDS
        folders["commands"] = commands.as_posix()
    later = Counter()
    total_ticks = 0
    for name in selected:
        previous, standard = read(args.reserve, name, binary, "reserve")
        latest, revised = read(args.camera, name, binary, "camera")
        inventory[name] = [standard["reference_key"], standard["reference_sha256"]]
        throws = {key: c for key, (c, _, _) in previous.items() if c["probe"] == "throw"}
        require(throws == {key: c for key, (c, _, _) in latest.items()}, name)
        matrix = Counter((c["player"], c["right"], c["opponent"], c["intent"]) for c in throws.values())
        require(matrix == Counter({(s, d, o, action): 2 for s in (1, 2) for d in (True, False)
                                   for o in (name, "filia") for action in ("grab", "tech-last", "tech-late")}), name)
        child_ids = set()
        direction_ids = set()
        followup = {}
        banks = dict(reserve=standard, camera=revised)
        if args.followup and name in ("blackdahlia", "eliza"):
            followup, banks["followup"] = read(args.followup, name, binary, "followup")
            required = throws if name == "blackdahlia" else {
                key: c for key, (c, _, _) in previous.items()
                if c["probe"] == "named" and c["target"] in (188, 204, 205, 206)}
            require(len(required) == (48 if name == "blackdahlia" else 16), name)
            require(required == {key: c for key, (c, _, _) in followup.items()}, name)
        if args.direction and name == "eliza":
            direct, banks["direction"] = read(args.direction, name, binary, "direction")
            require(throws == {key: c for key, (c, _, _) in direct.items()}, name)
            direction_ids = set(direct)
            followup.update(direct)
        command_ids = set()
        if commands and name in COMMAND_TARGETS:
            actions, banks["commands"] = read(commands, name, binary, "commands")
            required = {key: c for key, (c, _, _) in previous.items()
                        if c["probe"] == "named" and c["target"] in COMMAND_TARGETS[name]}
            require(len(required) == 4 * len(COMMAND_TARGETS[name]), name)
            require(required == {k: c for k, (c, _, _) in actions.items()}, name)
            command_ids = set(actions)
            followup.update(actions)
        kick_ids = set()
        if kick and name == "marie":
            strikes, banks["kick"] = read(kick, name, binary, "kick")
            required = {key: c for key, (c, _, _) in previous.items()
                        if c["probe"] == "strike" and c["target"] == 117}
            require(len(required) == 16 and required == {k: c for k, (c, _, _) in strikes.items()}, name)
            kick_ids = set(strikes)
            followup.update(strikes)
        if args.children and name in ENTRIES:
            supplement, banks["children"] = read(args.children, name, binary, "children")
            active = {key: c for key, (c, _, _) in previous.items()
                      if c["probe"] == "named" and c["target"] in ENTRIES[name]}
            require(len(active) == len(ENTRIES[name])*4, name)
            require(active == {key: c for key, (c, _, _) in supplement.items()}, name)
            child_ids = set(active)
            latest.update(supplement)
        punch_ids = set()
        if punch and name == "marie":
            punches, banks["punch"] = read(punch, name, binary, "punch")
            required = {k: c for k, (c, _, _) in supplement.items() if c["target"] == 177}
            require(len(required) == 4 and required == {k: c for k, (c, _, _) in punches.items()}, name)
            punch_ids = set(punches)
            followup.update(punches)
        cases = []
        for key, (c, first, old) in previous.items():
            require(key not in seen, key)
            seen.add(key)
            source = "children" if key in child_ids else "camera" if key in latest else "reserve"
            _, row, ref = latest.get(key, previous[key])
            item = dict(id=key, probe=c["probe"], source=source, input_sha256=runner.key(c), **evidence(row, ref))
            if key in latest:
                if source == "camera":
                    require(ref["frames"] and not ref.get("reason"), key)
                    # Dahlia's tick-20 escape is already late in both
                    # original banks, even where another field differs.
                    require(bool(ref.get("unreached")) == bool(old.get("unreached")), key)
                    require(row["status"] in ("matched", "unreached", "different")
                            and not row.get("reverse"), key)
                    require(len(old["frames"]) == len(ref["frames"]), key)
                else:
                    require(old.get("reason") == "action did not finish in observation window", key)
                    require(old["dispatch"] == ref.get("dispatch"), key)
                    require(ref["moves"][:len(old["moves"])] == old["moves"], key)
                    # A live child may only alter the old loop from the first
                    # newly reached parent transition. Preserve every earlier
                    # observed field. An earlier stop cannot truncate evidence.
                    extra = ref["moves"][len(old["moves"]):]
                    boundary = extra[0][0] if extra else len(ref["frames"])
                    require(boundary > 0 and old["frames"][:boundary] == ref["frames"][:boundary], key)
                    item["unchanged_prefix"] = boundary
                    if not ref.get("reason") and not ref.get("unreached"):
                        require(extra and ref.get("departure") and ref["actor_updates"] > 0, key)
                        require(row["status"] in ("matched", "different") and not row.get("reverse"), key)
                first_native = first_difference(old["frames"], ref["frames"])
                if first_native:
                    item["native_change"] = dict(tick=first_native["tick"],
                                                 differences=first_native["differences"])
                    if first["status"] == "matched":
                        changed_matches.append(key)
                elif (first["status"] != row["status"]
                      and bool(old.get("reason")) == bool(ref.get("reason"))
                      and bool(old.get("unreached")) == bool(ref.get("unreached"))):
                    raise ValueError(f"Host status changed with identical native fields for {key}")
                if source == "children" and (ref.get("reason") or ref.get("unreached")):
                    require(row["status"] == "unsupported" or row["status"] == first["status"], key)
                    rejected.append(key)
                    item = dict(id=key, probe=c["probe"], source="reserve", input_sha256=runner.key(c),
                                **evidence(first, old), rejected=item,
                                stop=ref.get("reason") or ref.get("unreached"))
                    source, row = "reserve", first
                else:
                    item["replaced"] = evidence(first, old)
                changes[first["status"] + " to " + row["status"]] += 1
                if first["status"] in ("matched", "unreached") and row["status"] != first["status"]:
                    losses.append(key)
            if key in followup:
                _, final, reference = followup[key]
                boundary = verify_followup(c, ref, reference)
                require(final["status"] in ("matched", "unreached", "different") and not final.get("reverse"), key)
                if row["status"] in ("matched", "unreached") and row["status"] != final["status"]:
                    losses.append(key)
                later[row["status"] + " to " + final["status"]] += 1
                if key in command_ids:
                    source = "commands"
                elif key in punch_ids:
                    source = "punch"
                elif key in kick_ids:
                    source = "kick"
                else:
                    source = "direction" if key in direction_ids else "followup"
                item = dict(id=key, probe=c["probe"], source=source, input_sha256=runner.key(c),
                            **evidence(final, reference), replaced=item, unchanged_prefix=boundary)
                projected = named_projection(reference["frames"]) if key in punch_ids else reference["frames"]
                change = first_difference(ref["frames"], projected)
                if change:
                    require(change["tick"] == boundary, key)
                    item["native_change"] = dict(tick=change["tick"], differences=change["differences"])
                    if row["status"] == "matched":
                        changed_matches.append(key)
                row = final
            cases.append(item)
            sources[source] += 1
            counts[row["status"]] += 1
            total_ticks += row["checked"]
        characters[name] = dict(**banks, inputs=cases)
    if full:
        require(runner.key(inventory) == INVENTORY, "Primary inputs or original traces differ from W46")
        adopted = 32 - len(rejected) if args.children else 0
        directions = 48 if args.direction else 0
        punches = 4 if punch else 0
        kicks = 16 if kick else 0
        entries = 12 if commands else 0
        require(sources == Counter(reserve=5188-adopted-(16 if args.followup else 0)-kicks-entries-punches,
                                   kick=kicks, commands=entries, punch=punches,
                                   camera=(768 if args.followup else 816)-directions,
                                   children=adopted, direction=directions,
                                   followup=64 if args.followup else 0), "Incomplete roster")
    return dict(full_roster=full, simulator_sha256=binary, inventory_sha256=runner.key(inventory),
                original_keys=keys, reports=folders,
                total=len(seen), counts=counts, sources=sources, checked=total_ticks,
                replacements=changes, followups=later, lost=losses, changed_matches=changed_matches,
                rejected=rejected, characters=characters)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("reserve", "camera", "build", "out"):
        cli.add_argument("--" + flag, required=True, type=Path)
    cli.add_argument("--children", type=Path, help="Audit and merge the 32 child-controlled actions")
    cli.add_argument("--followup", type=Path, help="Check the 48 delayed Dahlia writes and 16 Eliza actions")
    cli.add_argument("--commands", type=Path, help="Check Robo-Fortune and Valentine reserve commands")
    cli.add_argument("--kick", type=Path, help="Check Marie's 16 heavy kick contacts and original prefixes")
    cli.add_argument("--punch", type=Path, help="Check the four live Gigan fist contacts after the child prefix")
    cli.add_argument("--direction", type=Path, help="Check Eliza's held throw direction against all 48 controls")
    cli.add_argument("--character", action="append", choices=CHARACTERS,
                     help="Audit a subset and mark the manifest as partial")
    args = cli.parse_args()
    manifest = combine(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    runner.save(args.out, json.dumps(manifest, allow_nan=False, indent=2).encode())
    print(manifest["total"], "inputs", manifest["checked"], "ticks", dict(manifest["counts"]))
    print("Overlapping inputs", dict(manifest["replacements"]))
    if manifest["followups"]:
        print("Follow-up inputs", dict(manifest["followups"]))
    if manifest["rejected"]:
        print("Incomplete supplements retained separately", len(manifest["rejected"]))
    if manifest["lost"]:
        raise SystemExit(f"Lost earlier comparisons: {manifest['lost'][:8]}")
    if manifest["changed_matches"]:
        raise SystemExit(f"Changed previously matched original observations: {manifest['changed_matches'][:8]}")
