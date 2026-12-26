"""Original legal tear/Deflector boundaries and native small-item RNG seeds.

Positive tear streams stop at the original Reflect_Success child-2 request.
They prove the response boundary, not the unmodeled diamond's later recovery.
The old mixed-opponent fixture and every earlier capture bank stay untouched.
"""
from __future__ import annotations

import argparse
from copy import copy
import json
from pathlib import Path
import zlib

from filia_inventory import D, B, F, LP, MP, HP, mirror
from filia_reference import UnsupportedTransition
from original_floor import AirRecords
import roster_native

runner = roster_native.runner
SEEDS = ((0, 4), (12, 6), (22, 8), (21, 10), (27, 12), (1, 14), (9, 16))


def cases():
    for strength, button in enumerate((LP, MP, HP)):
        for delay in (0, 7, 8, 9, 10, 24, 25, 26, 27, 28, 29, 30):
            for defender in (1, 2):
                for right in (True, False):
                    shot = [D | B] * 47 + [F | button] + [0] * 160
                    guard = [0] * len(shot)
                    if delay >= 2:
                        guard[47 + delay - 2:47 + delay + 1] = [F, D, D | F | LP]
                    shooter = 3 - defender
                    shot_right = right == (shooter == 1)
                    guard_right = not shot_right
                    if not shot_right:
                        shot = list(map(mirror, shot))
                    if not guard_right:
                        guard = list(map(mirror, guard))
                    frames = [[g, a] if defender == 1 else [a, g]
                              for a, g in zip(shot, guard, strict=True)]
                    yield dict(id=f"cerebella.vs-parasoul.p{defender}.deflect-{strength}-{delay}.special.{'r' if right else 'l'}",
                               character="cerebella", opponent="parasoul", player=defender,
                               facing_right=right, gap=520, x=1615 if right else 2135,
                               meter=[0, 0], category="special", intent="move", requires="",
                               expected_move=182, strength=strength, delay=delay, frames=frames)


def scoped_oracle(args):
    runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
    oracle = runner.oracle
    create = oracle.collision.participants

    def participants(*a):
        pair = create(*a)
        oracle.deflector_pair = pair
        return pair

    oracle.collision.participants = participants
    return oracle


def native(oracle, case):
    names = ("cerebella", "parasoul") if case["player"] == 1 else ("parasoul", "cerebella")
    # This scoped mixed pair uses the existing original clocks, geometry and
    # contact procedure. The global roster's accepted-opponent list is intact.
    oracle.collision.sides = tuple(oracle.table(n) for n in names)
    oracle.collision.meter = case["meter"]
    oracle.native.put(0xc5efe4, "I", 0)
    first, second = zip(*case["frames"], strict=True)
    rows, stopped = [], None
    try:
        rows.extend(oracle.run(first, p2_inputs=second, right=case["facing_right"],
                               x=case["x"], gap=case["gap"]))
    except UnsupportedTransition as e:
        stopped = str(e)
        if stopped != f"tick {len(rows)}, cerebella child 2 in move 183":
            raise
    target = oracle.deflector_pair[case["player"] - 1]
    response = dict(reflected=target.current == 183 if stopped else False,
                    response_tick=len(rows) if stopped else None,
                    stopped=stopped, original_current=target.current,
                    victim_life=target.slot(0x40))
    if response["reflected"] and response["victim_life"] != 15500:
        raise ValueError("Reflect_Success lost life " + case["id"])
    return dict(inputs=runner.key(case), frames=rows, response=response)


def item_seeds(oracle):
    # Use a real post-Stand owner, then dispatch the installed child's random
    # assignment and ordered native predicates. No item index is assigned.
    oracle.collision.sides = (oracle.table("peacock"), oracle.table("cerebella"))
    oracle.collision.meter = [0, 0]
    list(oracle.run([0] * 6, p2_inputs=[0] * 6, right=True, x=1615, gap=520))
    owner, enemy = oracle.deflector_pair
    table = owner.fighter["children"][33]
    selected = []
    for seed, expected in SEEDS:
        n = copy(oracle.native)
        n.entity = 0x2060000
        body = AirRecords(n, table, True, 0, 0, 100, 0, 0)
        n.put(body.actor + 0x2d4, "I", owner.actor)
        n.put(body.actor + 0x2d8, "I", enemy.actor)
        n.put(0xc5efe4, "I", seed)
        move = table["moves"][3]
        body.dispatch(move["script"])
        body.dispatch(move["frames"][0]["script"])
        target = next(link["target"] for link in move["transitions"] if body.matches(link["condition"]))
        if target != expected:
            raise ValueError(f"Unexpected native item seed {seed}: {target} != {expected}")
        selected.append(dict(seed=seed, random_value=body.slot(0xa8), target=target,
                             owner_25=owner.slot(0x25)))
    return selected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    p.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    p.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    p.add_argument("--verify-only", action="store_true")
    args = p.parse_args()
    args.fast = True
    roster_native.install()
    batch = list(cases())
    binary, dump = (args.build / n for n in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    sha = runner.filia.digest(binary)
    sources = {Path(__file__).name: runner.filia.digest(Path(__file__))}
    for character in ("cerebella", "parasoul", "peacock"):
        sources.update({character + "/" + k: v for k, v in runner.dependencies(args, dump, character).items()})
    args.out.mkdir(parents=True, exist_ok=True)
    reference = args.out / ".reference" / runner.key(sources)
    reference.mkdir(parents=True, exist_ok=True)
    if args.verify_only:
        normal, restored = (json.loads(zlib.decompress((args.out / (n + ".z")).read_bytes()))
                            for n in ("normal", "restored"))
    else:
        normal, restored = (runner.host(binary, args.data, batch, restore) for restore in (False, True))
        for name, data in (("normal", normal), ("restored", restored), ("inputs", batch)):
            runner.save(args.out / (name + ".z"), zlib.compress(runner.encode(data)))
    oracle, results = None, []
    for case in batch:
        path = reference / (runner.key(case) + ".z")
        if not path.is_file():
            if args.verify_only:
                raise ValueError("Missing original " + case["id"])
            if oracle is None:
                oracle = scoped_oracle(args)
            runner.save(path, zlib.compress(runner.encode(native(oracle, case))))
        data = json.loads(zlib.decompress(path.read_bytes()))
        if data["inputs"] != runner.key(case):
            raise ValueError("Changed original inputs")
        response, prefix = data["response"], data["frames"]
        row = runner.compare(case, normal[case["id"]], restored[case["id"]], prefix, response["stopped"])
        # Partial positives retain their unsupported label. Their native
        # success event is compared separately, never promoted to full matches.
        who = "" if case["player"] == 1 else "p2_"
        host_response = next((i for i, r in enumerate(normal[case["id"]]) if r[who + "move"] == 183), None)
        row.update(response=response, host_response=host_response, original_sha256=runner.filia.digest(path))
        if bool(host_response is not None) != response["reflected"] or host_response != response["response_tick"]:
            raise ValueError("Changed native response boundary " + case["id"] + " " + repr(row))
        if row.get("first") or "rollback" in row:
            raise ValueError("Native prefix or restoration differs " + case["id"] + " " + repr(row))
        results.append(row)
    seed_file = reference / "item-seeds.json"
    if not seed_file.is_file():
        if args.verify_only:
            raise ValueError("Missing original item seeds")
        if oracle is None:
            oracle = scoped_oracle(args)
        runner.save(seed_file, runner.encode(item_seeds(oracle)))
    seeds = json.loads(seed_file.read_bytes())
    if [(s["seed"], s["target"]) for s in seeds] != list(SEEDS):
        raise ValueError("Changed native item seeds")
    report = dict(simulator_sha256=sha, reference_key=runner.key(sources), reference_hashes=sources,
                  inputs_key=runner.key(batch), cases=len(batch),
                  checked=sum(r["checked"] for r in results),
                  positive_prefixes=sum(r["response"]["reflected"] for r in results),
                  complete_negative_controls=sum(not r["response"]["reflected"] for r in results),
                  item_seeds=seeds, item_seed_sha256=runner.filia.digest(seed_file), results=results)
    if runner.filia.digest(binary) != sha:
        raise ValueError("Host changed")
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Saved report changed")
    else:
        runner.save(args.out / "report.json", runner.encode(report))
    print(report["cases"], "legal controls;", report["positive_prefixes"], "native success prefixes;",
          report["complete_negative_controls"], "complete negative controls;", report["checked"], "prefix frames; 7 native item seeds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
