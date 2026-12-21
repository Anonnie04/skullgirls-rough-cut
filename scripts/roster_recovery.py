"""Bilateral roll and burst tests using installed links and the paired x86 runner.

The only seeded state is the source dispatcher and its recovery condition.
The transition, displayed motion and any contact still run through both engines.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import filia_inventory as filia
import roster_native
from roster_inventory import CHARACTERS, load_table

runner = roster_native.runner
ROOT = runner.ROOT
SOURCES = {
    "OTG_Hit_Back_Land": "early", "OTG_Hit_Front_Land": "early",
    "OnFloor_Back_Bounce_TechCheck": "assist", "OnFloor_Front_Bounce_TechCheck": "assist",
    "OnFloor_Back_LieThere": "late", "OnFloor_Front_LieThere": "late",
    "OnFloor_Back_Revive_TechCheck": "revive", "OnFloor_Front_Revive_TechCheck": "revive",
    "s.HitHigh1": "ips", "SnappedOut_Start": "safe",
}


def generate(name, table, template, seeds):
    """Resolve each Filia input by name and check the fighter's own input links."""
    moves = table["moves"]
    ids = {m["name"]: m["index"] for m in moves}
    output = []
    for seed in seeds:
        source, target, visible = (template["moves"][seed[k]]["name"]
                                   for k in ("source", "primary_target", "expected_move"))
        if source == "j.PreBlock":
            continue  # Air guard uses a separate, character-specific remaining dash count.
        kind = SOURCES[source]
        start, route, result = ids[source], ids[target], ids[visible]
        if not any(link["target"] == route and filia._reads_input(link["condition"])
                   for link in moves[start]["transitions"]):
            raise ValueError(f"{name}: missing input link {source} -> {target}")
        for opponent in (name, "filia"):
            for player in (1, 2):
                # Filia masks are already absolute. Swap the participants,
                # preserving the actor's physical facing and controller.
                right = seed["facing_right"] == (player == 1)
                frames = seed["frames"] if player == 1 else [[b, a] for a, b in seed["frames"]]
                ident = seed["id"].replace("burst-" + str(seed["primary_target"]), "burst-" + kind)
                intent = ("hit" if seed["gap"] == 110 else "miss") if kind in ("ips", "safe") else "move"
                output.append(dict(id=f"{name}.vs-{opponent}.p{player}.{ident}", category="recovery",
                                   character=name, opponent=opponent, player=player, facing_right=right,
                                   meter=seed["meter"], gap=seed["gap"], frames=frames, intent=intent,
                                   source=start, primary_target=route, expected_move=result,
                                   setup=source, requires=""))
    if len(output) != 192 or len({c["id"] for c in output}) != len(output):
        raise ValueError(f"{name}: incomplete roll and burst matrix")
    return output


def seed_point(point, source, name):
    """Same initial native slots as the Filia fixture, keyed by the installed move."""
    move = point.tables.moves[source]
    if move["name"] != name:
        raise ValueError(f"Wrong recovery actor or move {source} for {name}")
    kind = SOURCES[name]
    point.current, point.move = source, move
    point.native.put(point.actor + 0x2EC, "I", point.tables.prepare(source))
    point.set(0x27, source)
    if kind in ("ips", "safe"):
        point.set(0x16, 1)
        point.set(0x3D, 4)
    elif kind == "early":
        point.dispatch([[1, False, [0, 0x3F800000], [0, 0], [0x20, 0x3F800000]]])
    elif kind == "assist":
        point.set(0x5E, 1)


def configure(oracle):
    scene = oracle.collision
    create, play = scene.participants, oracle.run_case

    def run(case):
        def participants(*args):
            pair = create(*args)
            seed_point(pair[case["player"] - 1], case["source"], case["setup"])
            return pair
        scene.participants = participants
        try:
            yield from play(case)
        finally:
            scene.participants = create

    oracle.run_case = run


def affects(case, frames=None, reason=None):
    return True


_regular_stream = runner.serialize


def serialize(rows):
    return _regular_stream([dict(c, recovery_source=f"{c['player']}:{c['source']}") for c in rows])


def install():
    roster_native.install()
    module = sys.modules[__name__]
    if module not in runner.SCENE_FIXES:
        runner.SCENE_FIXES += (module,)
    runner.serialize = serialize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--batch", type=int, default=96)
    parser.add_argument("--fast", action="store_true")
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if args.jobs < 1 or args.batch < 1:
        parser.error("jobs and batch must be positive")
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    template = load_table("filia", dump, args.data)
    seeds = [s for s in filia.generate_scenarios(template) if "recovery_source" in s]
    codes = []
    with ProcessPoolExecutor(args.jobs, initializer=runner.init_oracle,
                             initargs=(args.exe, dump, args.data, args.modules, args.fast)) as pool:
        for name in args.character or CHARACTERS:
            try:
                rows = generate(name, load_table(name, dump, args.data), template, seeds)
                runner.validate(rows)
            except (ValueError, KeyError) as exc:
                print(name, "unsupported recovery setup", exc, flush=True)
                codes.append(1)
                continue
            if args.plan:
                (args.out / name).mkdir(parents=True, exist_ok=True)
                runner.save(args.out / name / "plan.jsonl", b"".join(runner.encode(c) + b"\n" for c in rows))
                print(name, len(rows), dict(Counter(r["intent"] for r in rows)), flush=True)
            else:
                codes.append(runner.run_character(args, name, rows, pool, runner.dependencies(args, dump, name)))
    return 1 if 1 in codes else max(codes, default=0)


if __name__ in ("__main__", "__mp_main__"):
    install()
if __name__ == "__main__":
    raise SystemExit(main())
