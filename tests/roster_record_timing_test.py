"""Check original action timing, including hits that miss the survey's requested intent."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import gameplay_match, read_report

# Original point move, record and defender move at a zero-based tick.
# The last two entries in each row cover the mirror and Filia respectively.
MARKERS = {
    "umbrella": {
        "j-hp.block": (64, 174, 1, 427, 361),
        "s-hk.block": (28, 142, 2, 27, 29),
        "j-mk-to-j-hk.cancel": (70, 175, 15, 295, 229),
    },
    "cerebella": {"j-hp.block": (13, 126, 1, 411, 369)},
    "eliza": {"c-hk.block": (103, 22, 1, 489, 367)},
    "beowulf": {"s-heavenlybuster.super": (97, 239, 2, 25, 24)},
    "annie": {"c-hk.block": (24, 140, 1, 438, 385), "c-hp.block": (16, 137, 14, 299, 245)},
    "double": {"s-mp.close": (26, 114, 16, 248, 209), "s-snapout-a1.special": (84, 235, 48, 21, 20)},
    "blackdahlia": {"s-hp.close": (24, 111, 13, 283, 229)},
    "valentine": {"s-mk.close": (33, 130, 11, 272, 213), "s-mk.block": (33, 130, 11, 436, 377)},
    "msfortune": {"j-mk.close": (30, 130, 7, 253, 231), "j-taildive.super": (61, 203, 1, 21, 20)},
}

# The original can gain meter during an intermediate move and accept the
# super in the same tick. Keep the failed rejection label in the survey.
METER = {
    "msfortune": ("j-taildive-below.meter", 14, 201),
    "beowulf": ("s-organicarm-below.meter", 6, 234),
    "painwheel": ("j-gaebolga-below.meter", 14, 225),
    "eliza": ("j-birddive-below.meter", 14, 195),
    "fukua": ("s-superdrillkick-below.meter", 6, 181),
}


def require(ok, ident):
    if not ok:
        raise AssertionError(ident)


def checks(name):
    yield from MARKERS.get(name, {})
    if name in METER:
        yield METER[name][0]
    if name == "squigly":
        for strength, mode in product("lmh", ("special", "release")):
            yield f"dragonstance-dp-{strength}.{mode}"
    if name == "fukua":
        yield "s-superdrillkick.super"


def check_tick(case, label, rows, result):
    ident, name = case["id"], case["character"]
    actor, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    if label in MARKERS.get(name, {}):
        tick, move, record, mirror, filia = MARKERS[name][label]
        now = rows[tick]
        require((now[actor+"move"], now[actor+"record"], now[other+"move"]) ==
                (move, record, mirror if case["opponent"] == name else filia), ident)
        if name == "valentine":
            require([rows[i][actor+"ticks_left"] for i in (33, 36, 37, 41)] == [1, -1, 0, -1], ident)
        elif name == "annie" and label == "c-hp.block":
            require(now[other+"vx"] == now[other+"vy"] == 0, ident)
        elif name == "umbrella" and label == "j-mk-to-j-hk.cancel":
            require(now[other+"vy"] == -8, ident)
    elif name in METER and label == METER[name][0]:
        _, tick, move = METER[name]
        require(case["intent"] == "reject" and result["status"] == "unreached"
                and rows[tick][actor+"move"] == move and case["expected_move"] == move, ident)
    elif name == "squigly":
        tick = 129 if label.endswith(".release") else 39
        require([rows[i][actor+"move"] for i in (tick-1, tick)] == [242, 243], ident)
    elif name == "fukua":
        require([rows[i][actor+"damage"] for i in (71, 72)] == [350, 400], ident)
    else:
        raise AssertionError(ident)


def audit(reports, build, cache):
    digest = runner.filia.digest(build / ("filia-trace" + runner.EXT))
    count = Counter()
    for name in sorted(set(MARKERS) | set(METER) | {"squigly"}):
        cases = list(map(json.loads, (reports / name / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(reports, name, cases)
        require(report and report["simulator_sha256"] == digest, name)
        by_id = {c["id"]: (c, r) for c, r in zip(cases, report["results"], strict=True)}
        for foe, side, facing, label in product((name, "filia"), (1, 2), ("r", "l"), checks(name)):
            ident = f"{name}.vs-{foe}.p{side}.{label}.{facing}"
            case, result = by_id[ident]
            errors = []
            rows = original(cache, case, result, errors)
            require(not errors and not result.get("first") and not result.get("rollback") and
                    not result["differing_fields"], (ident, errors))
            capture = name == "umbrella" and label == "s-hk.block"
            if capture and "roster_special_capture.py" not in report["reference_hashes"]:
                require(result["status"] == "unsupported" and len(rows) == 36 and
                        result["reason"] == "tick 36, capture in s.HK_Loop", ident)
                count["incomplete"] += 1
            else:
                require(gameplay_match(result) and len(rows) == len(case["frames"]), ident)
                if capture:
                    owner, target = ("", "p2_") if side == 1 else ("p2_", "")
                    require([r["tick"] for r in rows if r[owner+"holding"]] == list(range(36, 62)), ident)
                    speed = 1.5 if foe == name else 4.5
                    require(rows[36][owner+"move"] == 144 and abs(rows[36][target+"vx"]) == speed, ident)
                    require(rows[62][target+"move"] == (370 if foe == name else 304), ident)
                    require(rows[-1][owner+"hits"] == 2 and not rows[-1][owner+"blocked"], ident)
                count["complete"] += 1
            check_tick(case, label, rows, result)
            count["checked"] += len(rows)
    print(digest[:8], dict(count))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    args = parser.parse_args()
    audit(args.reports, args.build, args.cache)
