"""Audit the frozen W37 combat inputs against an extended native comparison.

Re-run the old simulator on every refreshed original. This separates matches
gained by a better measurement from those requiring the current host.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import roster_native
from roster_combat_delta import inventory_hash
from roster_inventory import CHARACTERS, ROOT
from roster_reference_delta import original, runner
from roster_spawn_audit import comparator, freshness, load
from roster_spawn_regression import check_inputs, trace_bytes
from roster_status import gameplay_match


BASE_HOST = "617a5a52c3939db64de77f18e1f037025f2f91257888016004e8c2c2f72845d2"
BASE_PINS = Path(__file__).with_name("roster_w37.json")


def check_delta(case, before, after, adapters):
    """Never trim a prefix. Bound each change to its observed mechanism."""
    name = case["id"]
    if len(after) < len(before):
        raise ValueError(f"Shortened original for {name}")
    if len(before) < len(case["frames"]):
        if before != after[:len(before)]:
            raise ValueError(f"Changed stopped prefix for {name}")
        extensions = {"roster_special_capture", "roster_operation", "roster_action_categories",
                      "roster_zero_release"}
        if len(after) > len(before) and not adapters & extensions:
            raise ValueError(f"Unexplained extension for {name}")
        return "extended" if len(before) < len(after) else "control"
    first = next((i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b), None)
    if first is None:
        return "control"
    old, new = before[first], after[first]
    keys = {field for field in old.keys() | new.keys() if old.get(field) != new.get(field)}
    target = "p2_" if case["player"] == 1 else ""
    if adapters & {"roster_life_settlement", "roster_combo_recovery"}:
        if any({k for k in a.keys() | b.keys() if a.get(k) != b.get(k)} - {target + "life"}
               for a, b in zip(before, after, strict=True)):
            raise ValueError(f"Non-life change in damage measurement for {name}")
    elif "roster_rush_camera" in adapters:
        actor = "" if case["player"] == 1 else "p2_"
        if ((old[actor+"move"], new[actor+"move"]) != (186, 187) or
                keys - {actor+k for k in ("move", "pose", "record", "ticks_left", "x", "vx",
                                           "active", "damage", "facing")}):
            raise ValueError(f"Unexpected car return for {name} at {first} in {keys}")
    elif "roster_robo_wall" in adapters:
        if (new[target+"stop"] != 20 or old[target+"stop"] or target+"move" not in keys or
                keys - {target+k for k in ("move", "pose", "record", "ticks_left", "x", "y", "vx", "vy", "stop")}):
            raise ValueError(f"Unexpected wallsplat for {name} at {first} in {keys}")
    elif "roster_head_setup" in adapters:
        actor = "" if case["player"] == 1 else "p2_"
        if not ((old[actor+"move"], new[actor+"move"]) == (211, 212) or
                (old[actor+"move"] == 164 and new[actor+"hits"] == old[actor+"hits"] + 1)):
            raise ValueError(f"Unexpected head event for {name} at {first} in {keys}")
    elif "roster_roll_motion" in adapters:
        motion = {target+"x", target+"y"} if case["character"] == "marie" else {target+"x"}
        if not keys <= motion or not old[target+"stop"] or first == 0 or not before[first-1][target+"stop"]:
            raise ValueError(f"Unexpected frozen step for {name} at {first} in {keys}")
    elif "roster_move_camera" in adapters and case["character"] in ("bigband", "painwheel"):
        actor = "" if case["player"] == 1 else "p2_"
        if keys != {actor+"y"}:
            raise ValueError(f"Unexpected ceiling change for {name} at {first} in {keys}")
    elif case["character"] == "valentine" and "roster_incoming_gap" in adapters:
        actor = "" if case["player"] == 1 else "p2_"
        if old[actor + "move"] not in (202, 208, 220, 224) or actor + "record" not in keys:
            raise ValueError(f"Unexpected crossing branch for {name} at {first} in {keys}")
    elif "roster_incoming_gap" in adapters:
        if not keys <= {target + "vx", target + "vy"}:
            raise ValueError(f"Unexpected initial separation change for {name} at {first} in {keys}")
    elif adapters & {"roster_air_camera", "roster_move_camera"}:
        if not old["holding"] and not old["p2_holding"]:
            raise ValueError(f"Camera change outside attachment for {name}")
    else:
        raise ValueError(f"Unexplained original change for {name}")
    return "corrected"


def check_grade(key, old, new):
    if new.get("error") or "rollback" in new or new["status"] == "error":
        raise ValueError(f"Failed execution or restore for {key}")
    if gameplay_match(old) and not gameplay_match(new):
        raise ValueError(f"Gameplay regression for {key}")
    if old["status"] == "matched" and new["status"] != "matched":
        raise ValueError(f"Lost verified action for {key}")


def audit(args, name, pins, binary, previous):
    earlier, prior = load(args.baseline, name, BASE_HOST)
    latest, rows = load(args.reports, name, runner.filia.digest(binary))
    if inventory_hash(earlier) != pins[0]:
        raise ValueError(f"Frozen input or grade changed for {name}")
    check_inputs(prior, prior, rows)
    sources = runner.dependencies(args, args.build / ("skullgirls-foit-dump" + runner.EXT), name)
    active = [m for m in roster_native.ADAPTERS if name in m.CHARACTERS]
    legacy = {k: v for k, v in sources.items() if k not in {Path(m.__file__).name for m in active}}
    if (freshness(latest, sources, comparator()) or freshness(earlier, legacy, comparator())
            or latest["compared_fields"] != earlier["compared_fields"]):
        raise ValueError(f"Wrong comparator, native dependencies or field set for {name}")
    signature = hashlib.sha256()
    counts = Counter()
    changed, proofs, corrections = [], {}, {}
    for key, (case, new) in rows.items():
        old = prior[key][1]
        check_grade(key, old, new)
        item = runner.key(case) + ".z"
        raw = trace_bytes(args.cache, old, item)
        signature.update(hashlib.sha256(raw).digest())
        counts.update(cases=1, original_ticks=old["checked"], ticks=new["checked"],
                      previous_matches=int(gameplay_match(old)), matched=int(gameplay_match(new)),
                      different=int(new["status"] == "different"), incomplete=int(new["checked"] < new["frames"]))
        frames, reason = json.loads(raw) if active else ([], None)
        modules = {m.__name__ for m in active if m.affects(case, frames, reason)}
        if not modules:
            if old["reference_bank"] != new["reference_bank"]:
                raise ValueError(f"Unexpected replacement outside native scope for {key}")
            if gameplay_match(new) and not gameplay_match(old):
                counts["engine"] += 1
                corrections[key] = "engine"
            continue
        if new["reference_bank"] == old["reference_bank"] or new["reference_bank"] != runner.trace_path(
                case, sources, args.cache, False).parent.name:
            raise ValueError(f"Unrefreshed or incorrect bank for {key}")
        errors = []
        current = original(args.cache, case, new, errors)
        if errors:
            raise ValueError(f"{key} {errors}")
        kind = check_delta(case, frames, current, modules)
        counts[kind] += 1
        changed.append(case)
        proofs[key] = dict(modules=sorted(modules), kind=kind, checked=len(current),
                           digest=runner.key(current), old_checked=len(frames))
    if signature.hexdigest() != pins[1]:
        raise ValueError(f"Original W37 cache changed for {name}")
    if changed:
        play = runner.host(previous, args.data, changed, False)
        replay = runner.host(previous, args.data, changed, True)
        for case in changed:
            key = case["id"]
            old, new = prior[key][1], rows[key][1]
            frames, reason = runner.read_trace(args.cache / new["reference_bank"] / (runner.key(case) + ".z"))
            cross = runner.compare(case, play[key], replay[key], frames, reason)
            if "rollback" in cross or gameplay_match(cross) and not gameplay_match(new):
                raise ValueError(f"Regression against refreshed original for {key}")
            proofs[key]["previous_host_first"] = cross.get("first", {}).get("tick")
            if not gameplay_match(old) and gameplay_match(new):
                cause = "reference" if gameplay_match(cross) else "engine"
                counts[cause] += 1
                corrections[key] = cause
    if counts["matched"] - counts["previous_matches"] != len(corrections):
        raise ValueError(f"Unaccounted change in {name}")
    return dict(counts=counts, refreshed=proofs, gained=corrections, proof_digest=runner.key(proofs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=ROOT / "build/roster-full37")
    parser.add_argument("--previous", type=Path, default=ROOT / "build/roster-w37")
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    args = parser.parse_args()
    args.fast = True
    roster_native.install()
    previous = args.previous / ("filia-trace" + runner.EXT)
    binary = args.build / previous.name
    digest = runner.filia.digest(binary)
    if runner.filia.digest(previous) != BASE_HOST:
        raise ValueError("Expected the frozen W37 simulator")
    pins = json.loads(BASE_PINS.read_bytes())
    reports = {}
    total = Counter()
    for name in dict.fromkeys(args.character or CHARACTERS):
        row = audit(args, name, pins[name], binary, previous)
        reports[name] = row
        total.update(row["counts"])
        print(name, dict(row["counts"]), flush=True)
    if runner.filia.digest(binary) != digest or runner.filia.digest(previous) != BASE_HOST:
        raise ValueError("Build changed during audit")
    if not args.character and (total["cases"], total["previous_matches"], total["original_ticks"]) != (
            19544, 18770, 3047496):
        raise ValueError("Incomplete W37 cohort")
    runner.save(args.out, runner.encode(dict(simulator_sha256=digest, counts=total, reports=reports)))
    print("Total", dict(total))


if __name__ == "__main__":
    main()
