"""Legal Peacock/Cerebella item controls with original RNG and response scans.

Positive responses retain the child-2 observer limit; only the native prefix
and the same-tick 182 -> 183 selection are claimed. No old bank is rewritten.
"""
from __future__ import annotations

import argparse
from functools import partial
import json
from pathlib import Path
import zlib

from cerebella_deflector_controls import SEEDS, scoped_oracle, runner
from filia_inventory import D, B, F, LP, MP, mirror
from filia_reference import UnsupportedTransition
import roster_native
from roster_projectiles import _Batch


def cases():
    for seed, item in SEEDS:
        for delay in (17, 19, 20, 29, 31, 36, 37, 38, 39):
            for defender in (1, 2):
                for right in (True, False):
                    shot = [0] * 4 + [D, D | B, B | MP] + [0] * 201
                    guard = [0] * len(shot)
                    guard[6 + delay - 2:6 + delay + 1] = [F, D, D | F | LP]
                    shot_right = right == (defender == 2)
                    if not shot_right:
                        shot = list(map(mirror, shot))
                    if shot_right:
                        guard = list(map(mirror, guard))
                    frames = [[g, a] if defender == 1 else [a, g]
                              for a, g in zip(shot, guard, strict=True)]
                    yield dict(id=f"cerebella.vs-peacock.p{defender}.item-{item}-{delay}.special.{'r' if right else 'l'}",
                               character="cerebella", opponent="peacock", player=defender,
                               facing_right=right, gap=520, x=1615 if right else 2135,
                               meter=[0, 0], seed=seed, item=item, delay=delay, frames=frames)


def observe(oracle, case):
    scene, rows, selections = oracle.collision, [], []
    create = scene.participants
    state = {"items": set()}

    def participants(*args):
        pair = create(*args)
        point = pair[2 - case["player"]]
        fn = point.tick_children
        while isinstance(fn, partial):
            batch = getattr(fn.func, "__self__", None)
            if isinstance(batch, _Batch):
                state["batch"] = batch
                def items(*_):
                    state["items"].update(c.current for c in batch.objects
                                          if c.child == 33 and c.current in (4, 6, 8, 10, 12, 14, 16))
                batch.observe = items
                batch.seeded = True
                break
            fn = fn.args[-1]
        if "batch" not in state:
            raise ValueError("Missing existing Peacock projectile batch")
        # The fixture normally seeds its first projectile with one. Here the
        # requested match seed is the initial condition for every native draw.
        oracle.native.put(0xc5efe4, "I", case["seed"])
        target = pair[case["player"] - 1]
        state["target"] = target
        select = target.select

        def record():
            previous = target.current
            result = select()
            if previous != target.current:
                selections.append([len(rows), previous, target.current])
            return result

        target.select = record
        return pair

    names = ("cerebella", "peacock") if case["player"] == 1 else ("peacock", "cerebella")
    scene.sides = tuple(oracle.table(n) for n in names)
    scene.meter = case["meter"]
    scene.participants = participants
    first, second = zip(*case["frames"], strict=True)
    stopped = None
    try:
        rows.extend(oracle.run(first, p2_inputs=second, right=case["facing_right"],
                               x=case["x"], gap=case["gap"]))
    except UnsupportedTransition as e:
        stopped = str(e)
        if stopped != f"tick {len(rows)}, cerebella child 2 in move 183":
            raise
    finally:
        scene.participants = create
    items = state["items"]
    target = state["target"]
    return dict(inputs=runner.key(case), frames=rows, stopped=stopped,
                item=sorted(items), selections=selections,
                reflected=bool(stopped) and target.current == 183,
                response_tick=len(rows) if stopped else None, victim_life=target.slot(0x40))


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
    sources = {}
    for filename in (__file__, scoped_oracle.__code__.co_filename):
        path = Path(filename)
        sources[path.name] = runner.filia.digest(path)
    for name in ("peacock", "cerebella"):
        sources.update({name + "/" + k: v for k, v in runner.dependencies(
            args, args.build / "skullgirls-foit-dump.exe", name).items()})
    bank = args.out / ".reference" / runner.key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    results, oracle = [], None
    for case in batch:
        path = bank / (runner.key(case) + ".z")
        if not path.is_file():
            if args.verify_only:
                raise ValueError("Missing native control " + case["id"])
            if oracle is None:
                oracle = scoped_oracle(args)
            runner.save(path, zlib.compress(runner.encode(observe(oracle, case))))
        data = json.loads(zlib.decompress(path.read_bytes()))
        if data["inputs"] != runner.key(case) or data["item"] != [case["item"]]:
            raise ValueError("Unexpected original item " + case["id"] + " " + repr(data["item"]))
        if data["reflected"] and data["victim_life"] != 15500:
            raise ValueError("Reflect_Success lost life " + case["id"])
        immediate = [e for e in data["selections"] if e[1:] == [182, 183] and
                     any(t == e[0] and dest == 182 for t, _, dest in data["selections"])]
        if not data["reflected"] and (len(data["frames"]) != len(case["frames"]) or data["victim_life"] >= 15500):
            raise ValueError("Incomplete original negative control " + case["id"])
        results.append(dict(id=case["id"], original_sha256=runner.filia.digest(path),
                            checked=len(data["frames"]), reflected=data["reflected"], stopped=data["stopped"],
                            selections=data["selections"], immediate=immediate))
    if not any(r["immediate"] for r in results):
        raise ValueError("Missing actual native same-tick 182 -> 183 chain")
    for item in (4, 6, 8, 10, 12, 14, 16):
        cohort = [r for r in results if ".item-" + str(item) + "-" in r["id"]]
        if not any(r["reflected"] for r in cohort) or not any(not r["reflected"] for r in cohort):
            raise ValueError("Missing positive or negative original item control " + str(item))
    report = dict(reference_key=runner.key(sources), reference_hashes=sources, inputs_key=runner.key(batch),
                  cases=len(batch), checked=sum(r["checked"] for r in results),
                  positive_prefixes=sum(r["reflected"] for r in results),
                  complete_negatives=sum(not r["reflected"] for r in results),
                  same_tick_selections=sum(bool(r["immediate"]) for r in results), results=results)
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Saved report changed")
    else:
        runner.save(args.out / "inputs.z", zlib.compress(runner.encode(batch)))
        runner.save(args.out / "report.json", runner.encode(report))
    print(report["cases"], "native item controls;", report["positive_prefixes"], "success prefixes;",
          report["complete_negatives"], "complete negatives;", report["same_tick_selections"], "same-tick chains")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
