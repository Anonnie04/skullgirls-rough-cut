"""Replay Valentine's 317-tick Operation inputs and test host recovery through tick 1499.

This host regression checks the original input prefix, then appends neutral input.
Pass --originals to additionally compare every tick with the eight offline x86
traces exported by roster_operation_cinematic_test.py. Neither mode modifies
the main roster reports or adds inputs to their counts.
"""

import argparse
import importlib
from itertools import product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
runner = importlib.import_module("compare-roster")

PREFIX = 317
LENGTH = 1500
ORIGINAL_DIGEST = "2a44e2c270a32826d681f6055461f177a929d1826700904bf1811f313c4eaf0a"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def controls(reports):
    path = reports / "valentine" / "inputs.jsonl"
    inputs = {}
    for raw in path.read_bytes().splitlines():
        case = json.loads(raw)
        if ".s-operation.super." in case["id"]:
            require(case["id"] not in inputs, f"Duplicate input {case['id']}")
            inputs[case["id"]] = case

    for opponent, player, right in product(("valentine", "filia"), (1, 2), (True, False)):
        key = f"valentine.vs-{opponent}.p{player}.s-operation.super.{'r' if right else 'l'}"
        case = inputs.pop(key, None)
        require(case is not None, f"Missing input {key}")
        require((case["character"], case["opponent"], case["player"], case["facing_right"],
                 case["gap"], case["meter"], case["expected_move"]) ==
                ("valentine", opponent, player, right, 780, [500, 500], 237),
                f"{key} changed setup")
        # Facing in the trace input is P1's. Mirror the horizontal masks
        # again when the performing point occupies the other absolute slot.
        masks = (4, 5, 49) if right == (player == 1) else (4, 6, 50)
        frames = [[0, 0] for _ in range(PREFIX)]
        for index, mask in enumerate(masks, 4):
            frames[index][player - 1] = mask
        require(case["frames"] == frames, f"{key} changed command or input length")
        yield dict(case, frames=case["frames"] + [[0, 0] for _ in range(LENGTH - PREFIX)])
    require(not inputs, f"Unexpected Operation inputs {sorted(inputs)}")


def originals(folder, cases):
    traces = {}
    for case in cases:
        key = case["id"]
        rows = json.loads((folder / (key + ".cine.extended.json")).read_bytes())
        require(len(rows) == LENGTH, f"{key} truncated original")
        traces[key] = rows
    digest = runner.key(sorted((key, runner.key(rows)) for key, rows in traces.items()))
    require(digest == ORIGINAL_DIGEST, f"Operation reference digest changed to {digest}")
    return traces


def validate(case, rows, restored):
    key = case["id"]
    require(len(rows) == len(restored) == LENGTH, f"{key} truncated trace")
    owner, target = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    stun = 336 if case["opponent"] == "filia" else 395
    for tick, (row, replay) in enumerate(zip(rows, restored, strict=True)):
        if row != replay:
            diff = {k: (v, replay[k]) for k, v in row.items() if v != replay[k]}
            raise AssertionError(f"{key} rollback at {tick} {diff}")

    # Prefix milestones from the paired native measurements. In the middle
    # interval child 24 holds the victim and the attacking point is free.
    for tick, move, held, hits, stop, hp in (
        (60, 239, 1, 1, 0, 15500),
        (66, 239, 0, 1, 0, 15500),
        (118, 240, 0, 1, 0, 15500),
        (119, 241, 1, 2, 25, 15500),
        (144, 241, 1, 2, 0, 15500),
        (145, 242, 1, 2, 0, 15500),
        (279, 244, 1, 2, 0, 15500),
        (280, 245, 1, 3, 0, 14500),
        (316, 245, 1, 3, 0, 14500),
    ):
        row = rows[tick]
        actual = tuple(row[owner + field] for field in ("move", "holding", "hits", "stop"))
        require(actual == (move, held, hits, stop) and row[target + "move"] == stun and
                row[target + "life"] == hp, f"{key} capture at {tick} {actual}")
    require(rows[279][target + "y"] == -157.5 and rows[280][target + "y"] == 149.5 and
            rows[280][owner + "pose"] == 1, f"{key} floor carry or hidden sprite")

    # Host-only continuation. Check the measured timing without running the
    # original adapter here. Child 53 exhausts the rest of its 300-tick
    # hold on tick 532. Its bit 19 reaches the point's next scan on 538.
    tail = rows[PREFIX:]
    moves = [row[owner + "move"] for row in tail]
    transitions = [(i + PREFIX, m) for i, m in enumerate(moves) if not i or m != moves[i - 1]]
    require(transitions == [(317, 245), (335, 246), (571, 247), (679, 20)],
            f"{key} recovery transitions {transitions}")
    damage = [t for t in range(PREFIX, LENGTH)
              if rows[t][target + "life"] != rows[t - 1][target + "life"]]
    releases = [t for t in range(PREFIX, LENGTH)
                if rows[t][owner + "holding"] != rows[t - 1][owner + "holding"]]
    require(damage == [538] and releases == [648], f"{key} damage {damage} or release {releases}")
    impact, release = damage[0], releases[0]
    # Release has no victim stop. The target advances in the same update.
    recoil = tuple(rows[release][target + field] for field in ("move", "y", "vx", "vy", "stop"))
    vx = -25 if case["facing_right"] == (case["player"] == 1) else 25
    require(recoil == (277 if case["opponent"] == "filia" else 336, 169.5, vx, 17.5, 0),
            f"{key} release reaction {recoil}")
    for t in range(PREFIX, LENGTH):
        expected = (3, 14500) if t < impact else (4, 10500)
        require((rows[t][owner + "hits"], rows[t][target + "life"]) == expected,
                f"{key} damage or hit count at {t}")
    require(all(rows[-1][p + "move"] == 20 and not rows[-1][p + "holding"] and
                not rows[-1][p + "stop"] and rows[-1][p + "y"] == 0 for p in (owner, target)),
            f"{key} fighters did not return to standing")
    return impact, release, PREFIX + moves.index(20)


def run(args):
    binary = (args.build / ("filia-trace" + runner.EXT)).resolve()
    digest = runner.filia.digest(binary)
    cases = list(controls(args.reports))
    expected = originals(args.originals, cases) if args.originals else None
    plain = runner.host(binary, args.data.resolve(), cases, False)
    replay = runner.host(binary, args.data.resolve(), cases, True)
    require(runner.filia.digest(binary) == digest, "Simulator changed during replay")
    for case in cases:
        key = case["id"]
        if expected is not None:
            result = runner.compare(case, plain[key], replay[key], expected[key], None)
            diff = result.get("first") or result.get("rollback") or {}
            require(result["status"] == "matched" and result["checked"] == LENGTH,
                    f"{key} {result['status']} at {diff.get('tick')} {diff.get('differences')}")
        hit, release, idle = validate(case, plain[key], replay[key])
        print(f"{key} 4th hit {hit}, release {release}, stand {idle}")
    print(f"{len(cases)} host controls, {len(cases) * LENGTH} ticks, 0 rollback differences")
    if expected is None:
        print(f"Ticks {PREFIX} through {LENGTH - 1} are host-only checks.")
    else:
        print(f"All {len(cases) * LENGTH} ticks match the original traces. Reference SHA-256 {ORIGINAL_DIGEST}")
    print(f"Simulator SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w41")
    parser.add_argument("--reports", type=Path, default=ROOT / "build/roster-full40")
    parser.add_argument("--originals", type=Path, help="Directory with pinned *.cine.extended.json files")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    run(parser.parse_args())

