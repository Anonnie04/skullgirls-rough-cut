"""Check point hit direction, scripted pauses and the last airborne update."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import read_report


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def verify(case, rows, family, tick, detail):
    key = case["id"]
    attacker, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    direction = 1 if case["facing_right"] == (case["player"] == 1) else -1
    now = rows[tick]
    if family == "cross":
        # The point has moved past the target. The impact faces away
        # from the attacking sprite's orientation, regardless of X order.
        require((now[attacker+"x"] - now[victim+"x"]) * direction > 0, key)
        require(now[attacker+"facing"] == int(direction > 0) and
                now[victim+"facing"] == int(direction < 0) and
                now[victim+"vx"] == 10 * direction, key)
        hits = [i for i, row in enumerate(rows)
                if row[attacker+"hits"] > (rows[i-1][attacker+"hits"] if i else 0)]
        require(hits == [tick, tick + 8, tick + 16], key)
    elif family == "guard":
        move, pose, speed = detail
        require(rows[-1][attacker+"blocked"] == 1, key)
        for age in (0, 1):
            row = rows[tick+age]
            require((row[victim+"move"], row[victim+"pose"], row[victim+"record"],
                     row[victim+"ticks_left"], row[victim+"vx"]) ==
                    (move, pose, 1, 1-age, speed*direction), key)
    elif family == "pause":
        move, duration = detail
        require(now[attacker+"move"] == move, key)
        require(rows[tick-1][attacker+"stop"] == 0, key)
        require([row[attacker+"stop"] for row in rows[tick:tick+duration+1]]
                == list(range(duration, -1, -1)), key)
        if case["character"] == "parasoul":
            require(now[attacker+"y"] - rows[tick-1][attacker+"y"] == 20 and
                    now[victim+"stop"] == 9, key)
            require(all(row[attacker+"y"] == now[attacker+"y"]
                        for row in rows[tick:tick+duration+1]), key)
    elif family == "landing":
        fall, land = detail
        require(now[attacker+"move"] == fall and now[attacker+"record"] >= 0 and
                now[attacker+"vy"] < 0 and rows[tick+1][attacker+"move"] == land, key)
        if case["character"] == "squigly":
            require(rows[tick-6][attacker+"y"] == 125.5, key)
        if land == 182:
            require(rows[tick+2][attacker+"vy"] < rows[tick+1][attacker+"vy"] < now[attacker+"vy"], key)
    elif family == "guard_exit":
        # The attack's final immediate record advertises a threat. Its
        # visible successor is Stand when the guard checks that signal.
        require(rows[tick-1][attacker+"move"] == 21 and now[attacker+"move"] == 21, key)
        require(tuple(row[victim+"move"] for row in rows[tick-1:tick+2]) == detail, key)
    elif family == "distance":
        # The original stays in guard at exactly 275 after blockstun.
        # Rounding on the other two orientations yields a 274 control.
        expected = 274 if direction > 0 else 275
        for row in rows[tick-1:tick+2]:
            require(abs(row["x"]-row["p2_x"]) == expected and row[victim+"move"] == 362, key)
    elif family == "rearm":
        # The same 300-damage variant can be selected again on record 10.
        # It stays spent until that selection, even while the record is held.
        require(all(not row[attacker+"eligible"] for row in rows[tick-3:tick]), key)
        for count, contact in enumerate((116, 120, 126, 132, 138), start=1):
            row = rows[contact]
            require((row[attacker+"move"], row[attacker+"record"], row[attacker+"eligible"],
                     row[attacker+"hits"], row[attacker+"damage"], row[victim+"life"]) ==
                    (150, 10, 1, count, 600 if count == 5 else 300, detail[count-1]), key)
    elif family == "reaction":
        move, response, vx, vy = detail
        require(now[attacker+"move"] == move, key)
        for age in (0, 1):
            row = rows[tick+age]
            require((row[victim+"move"], row[victim+"stop"], row[victim+"vx"], row[victim+"vy"])
                    == (response, 12-age, direction*vx, vy), key)
    elif family == "sweep":
        move, record, before, after = detail
        for row, speed in zip(rows[tick-1:tick+1], (before, after), strict=True):
            require((row[attacker+"move"], row[attacker+"record"], row[attacker+"vx"])
                    == (move, record, speed*direction), key)
    elif family == "drill":
        move, record, damage = detail
        for row, value in zip(rows[tick-1:tick+1], (300, damage), strict=True):
            require((row[attacker+"move"], row[attacker+"record"], row[attacker+"damage"])
                    == (move, record, value), key)
        require(now[attacker+"eligible"] == 1, key)
    elif family == "tech":
        capture, victim_move, escape = detail
        require((now[attacker+"move"], now[attacker+"hits"], now[victim+"move"]) ==
                (capture, 1, victim_move), key)
        require(rows[tick+3][attacker+"move"] == escape, key)
    elif family == "marker":
        fields = ("move", "record", "damage", "ticks_left")
        require(tuple(now[attacker+field] for field in fields) == detail, key)
    elif family == "height":
        move, record, y = detail
        require((now[attacker+"move"], now[attacker+"record"], now[attacker+"y"]) ==
                (move, record, y), key)
    else:
        raise AssertionError(f"Unknown check {family}")


def probes(name, foe):
    if name == "parasoul":
        mirror = foe == name
        yield "j-mp.block", "guard", 56, (29, 95, 2.625) if mirror else (372, 887, 7)
        yield "j-b-wk-descent-hit.contact", "cross", 38 if mirror else 39, None
        yield "j-d-mk-descent-hit.contact", "pause", 30, (142, 10)
        yield "j-d-mk-descent-block.contact", "pause", 30 if mirror else 41, (142, 10)
        if mirror:
            yield "j-d-mk.close", "pause", 36, (142, 10)
    elif name == "eliza":
        yield "c-hk.close", "sweep", 23, (143, 10, 4, 8)
        for mode in ("close", "block"):
            yield f"s-mk.{mode}", "pause", 20, (125, 3)
    elif name == "fukua":
        yield "c-hk.close", "sweep", 15, (106, 7, 0.5, 0.5)
        yield "s-drillrush-m.special", "drill", 35, (149, 9, 500)
        yield "s-drillrush-m.release", "drill", 125, (149, 9, 500)
        yield "s-drillrush-h.special", "drill", 45, (150, 10, 600)
        yield "s-drillrush-h.release", "rearm", 120, (15200, 14900, 14600, 14338, 13879)
        for mode, move in (("close", 114), ("block", 115)):
            yield f"j-hk.{mode}", "pause", 22, (move, 10)
        yield "j-superdrillkick.super", "landing", 73, (188, 189)
    elif name == "beowulf":
        yield "j-mk.whiff", "landing", 48, (153, 154)
        yield "j-mk.close", "landing", 57, (153, 154)
        victim_move = 482 if foe == name else 336
        for side in ("forward", "back"):
            yield f"{side}-tech.throw", "tech", 11, (170, victim_move, 171)
        yield "air-tech.throw", "tech", 19, (178, victim_move, 179)
    elif name == "msfortune" and foe == "filia":
        yield "s-hp.block", "distance", 50, None
    elif name == "bigband":
        yield "s-brassknuckles-m.special", "marker", 58, (183, 1, 0, 1)
        yield "s-brassknuckles-m.release", "marker", 28, (115, 1, 0, 2)
        yield "s-taketheatrain-m.special", "marker", 55, (194, 2, 0, 1)
        yield "s-lp.block", "guard_exit", 36, (424, 410, 411) if foe == name else (376, 362, 363)
    elif name == "robofortune":
        yield "s-mp.close", "marker", 26, (111, 19, 0, 6)
        yield "j-hk.block", "marker", 12, (139, 1, 100, 2)
        yield "s-spinny-l.special", "marker", 23, (176, 18, 400, 2)
    elif name == "umbrella":
        yield "s-f-hp.close", "reaction", 46, (139, 383 if foe == name else 317, 8, 0)
        yield "j-hp.close", "reaction", 67, (174, 372 if foe == name else 306, 4, 20)
    elif name == "annie":
        for strength, tick in zip("lmh", (37, 39, 42)):
            yield f"j-reentry-{strength}.special", "landing", tick, (181, 182)
        for strength, tick in zip("lmh", (54, 61, 69)):
            for mode, delay in (("special", 0), ("release", 90)):
                yield f"s-destructionpillar-{strength}.{mode}", "landing", tick + delay, (194, 195)
    elif name == "squigly":
        for strength, tick, landing in zip("lmh", (28, 30, 32), (273, 274, 276)):
            yield f"j-divekick-{strength}.special", "landing", tick, (272, landing)
    elif name == "valentine":
        for strength, tick in (("l", 74), ("m", 83)):
            yield f"j-alphablade-{strength}.special", "landing", tick, (217, 218)
    elif name == "painwheel":
        yield "j-gaebolga.super", "height", 85, (225, 28, 170.5)


def audit(reports, build, cache):
    digest = runner.filia.digest(build / ("filia-trace" + runner.EXT))
    checked = 0
    counts = Counter()
    for name in ("parasoul", "eliza", "fukua", "annie", "squigly", "valentine", "painwheel",
                 "bigband", "beowulf", "umbrella", "msfortune", "robofortune"):
        cases = list(map(json.loads, (reports / name / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(reports, name, cases)
        require(report and report["simulator_sha256"] == digest, f"{name} build mismatch")
        expected = {}
        for foe, player, facing in product((name, "filia"), (1, 2), ("r", "l")):
            for label, *probe in probes(name, foe):
                expected[f"{name}.vs-{foe}.p{player}.{label}.{facing}"] = probe
        for case, result in zip(cases, report["results"], strict=True):
            ident = case["id"]
            if ident not in expected:
                continue
            probe = expected.pop(ident)
            errors = []
            rows = original(cache, case, result, errors)
            require(not errors and result["status"] == "matched" and
                    not result.get("rollback") and not result.get("first") and
                    len(rows) == result["checked"] == len(case["frames"]) and
                    not runner.outcome(case, rows), f"{ident} {result['status']} {errors}")
            verify(case, rows, *probe)
            counts[probe[0]] += 1
            checked += len(rows)
        require(not expected, f"missing {sorted(expected)}")
    print(f"{digest[:8]} {sum(counts.values())} matched over {checked:,} frames {dict(counts)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    args = parser.parse_args()
    audit(args.reports, args.build, args.cache)
