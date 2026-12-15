"""Check Motor Brigade's six impacts, knockdown and idle clocks from saved comparison evidence."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import read_report

# Zero-based schedules observed on the original. The positions are the
# unmirrored attacker's start, not the absolute P1 coordinate in the input.
GROUPS = {
    "s-phalanx.super": ("move", 500, None),
    "brigade-1600.corner": ("hit", 500, 1600),
    "brigade-3100.corner": ("hit", 500, 3100),
    "s-phalanx-min.meter": ("move", 100, None),
    "s-phalanx-below.meter": ("reject", 99, None),
}
LIFE = (15500, 15120, 14740, 14360, 14028, 13738, 13484)
IMPACT = {"parasoul": (305, 779), "filia": (272, 757)}
HITS = {
    ("parasoul", False): (71, 76, 83, 88, 95, 100),
    ("parasoul", True): (67, 73, 79, 85, 91, 97),
    ("filia", False): (71, 78, 83, 90, 95, 102),
    ("filia", True): (67, 75, 80, 87, 92, 99),
}
# Offsets from the final impact to each successive visible reaction move.
RECOVERY = {
    "parasoul": ((18, 307), (40, 292), (47, 294), (55, 295), (63, 299), (67, 300), (79, 447), (122, 20)),
    "filia": ((18, 274), (41, 259), (48, 261), (56, 262), (64, 266), (68, 267), (80, 414), (117, 20)),
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_idle(rows, start, side, fighter, mirror):
    # Only absolute P1 in a Parasoul mirror spends a tick on the two
    # stagger markers. Neither marker advances the visible sprite.
    duration = 5 if fighter == "parasoul" else 4
    skip = (3, 15) if fighter == "parasoul" else (3, 14)
    period = []
    pose = 1
    for record in range(1, 27 if fighter == "parasoul" else 23):
        if record in skip:
            if mirror and not side:
                period.append((20, pose, record, 0))
            continue
        pose += 1
        period.extend((20, pose, record, left) for left in reversed(range(duration)))
    for tick in range(start, len(rows)):
        actual = tuple(rows[tick][side + k] for k in ("move", "pose", "record", "ticks_left"))
        expected = period[(tick - start) % len(period)]
        require(actual == expected, f"{side}Stand at {tick} expected {expected}, found {actual}")


def check_case(case, result, cache):
    label = ".".join(case["id"].split(".")[3:-1])
    intent, meter, start = GROUPS[label]
    who = case["player"] - 1
    right = case["facing_right"] != bool(who)
    opponent = case["opponent"]
    mirror = opponent == "parasoul"
    actor, victim = ("p2_", "") if who else ("", "p2_")
    horizontal = 2 if right else 1
    commands = [0] * 4 + [4, 4 | horizontal, 384 | horizontal] + [0] * 310
    require([f[who] for f in case["frames"]] == commands and not any(f[1-who] for f in case["frames"]),
            "unexpected command or non-neutral defender")
    require(case["intent"] == intent and case["meter"][who] == meter and case["meter"][1-who] == 500,
            "incorrect intent or starting meter")
    require(case["gap"] == (400 if start else 780), "unexpected opening gap")
    p1_x = start + 400 * who if start else None
    if start and not right:
        p1_x = 3750 - p1_x
    require(case.get("x") == p1_x, "unexpected corner setup")
    require(case["expected_move"] == case["primary_target"] == 224 and not case["requires"],
            "invalid Phalanx setup")
    expected_status = "unreached" if intent == "reject" else "matched"
    require(result["status"] == expected_status and result["checked"] == result["frames"] == 317,
            f"expected {expected_status} with 317 checked frames, found {result['status']}")
    require(not any(result.get(k) for k in ("reason", "error", "first", "rollback", "differing_fields")),
            "incomplete or differing comparison")
    require(result["reference_reached"] and result["observed_moves"] == result["reference_moves"] == [20, 22, 224],
            "Phalanx did not execute on both sides of the comparison")
    if intent == "reject":
        require(result.get("outcome_error") == "accepted below the meter threshold",
                "99-meter negative request must remain a missed rejection")
    errors = []
    rows = original(cache, case, result, errors)
    require(not errors, ", ".join(errors))
    attacker_moves = tuple((i, f[actor + "move"]) for i, f in enumerate(rows)
                           if i == 0 or f[actor + "move"] != rows[i-1][actor + "move"])
    require(attacker_moves == ((0, 20), (4, 22), (6, 224), (129, 20)), "incorrect owner timing")
    hits = HITS[opponent, start == 1600]
    for i, f in enumerate(rows):
        count = sum(t <= i for t in hits)
        require(f[actor + "hits"] == count and f[victim + "life"] == LIFE[count],
                f"incorrect damage or contact count at {i}")
        require(not any(f[k] for k in (actor + "stop", victim + "hits", "blocked", "p2_blocked",
                                       "holding", "p2_holding")), f"unexpected return hit, stop, guard or hold at {i}")
        if hits[0] <= i <= hits[-1] + 12:
            expected = (*IMPACT[opponent], 1, 2, (9 if count == 1 else 12) - (i - hits[count-1]))
            actual = tuple(f[victim + k] for k in ("move", "pose", "record", "ticks_left", "stop"))
            require(actual == expected, f"impact clock at {i} expected {expected}, found {actual}")
        if i in hits:
            require(f[victim + "vx"] == (5 if right else -5) and f[victim + "vy"] == 20,
                    f"incorrect recoil at {i}")
    require(all(f[victim + "x"] == rows[0][victim + "x"] and f[victim + "y"] == 0
                for f in rows[:hits[-1]+15]), "defender moved before the last hit released")
    require(rows[hits[-1] + 15][victim + "y"] == 20, "missing post-stop launch")
    path = tuple((i - hits[-1], rows[i][victim + "move"]) for i in range(hits[-1]+1, len(rows))
                 if rows[i][victim + "move"] != rows[i-1][victim + "move"])
    require(path == RECOVERY[opponent], f"incorrect knockdown or wake-up path {path}")
    if start == 3100:
        edge = 143 if mirror else 139
        require(rows[-1][victim + "x"] == (3750 - edge if right else edge), "incorrect stage boundary")
    check_idle(rows, 129, actor, "parasoul", mirror)
    check_idle(rows, hits[-1] + path[-1][0], victim, opponent, mirror)
    return rows


def audit(folder, cache):
    cases = list(map(json.loads, (folder / "parasoul/inputs.jsonl").read_bytes().splitlines()))
    report = read_report(folder, "parasoul", cases)
    require(report and runner.key(report["reference_hashes"]) == report["reference_key"],
            "missing report or inconsistent reference key")
    expected = {f"parasoul.vs-{foe}.p{side}.{label}.{direction}" for foe in IMPACT
                for label in GROUPS for side in (1, 2) for direction in ("r", "l")}
    selected = {c["id"]: (c, r) for c, r in zip(cases, report["results"], strict=True) if c["id"] in expected}
    require(set(selected) == expected, f"missing inputs {sorted(expected - set(selected))}")
    runner.validate([c for c, _ in selected.values()])
    counts = Counter()
    checked = {}
    for ident, (case, result) in selected.items():
        expected_prefix = f"parasoul.vs-{case['opponent']}.p{case['player']}."
        require(ident.startswith(expected_prefix) and ident.endswith(".r" if case["facing_right"] else ".l"),
                f"incorrect side or facing for {ident}")
        try:
            checked[ident] = check_case(case, result, cache)
        except AssertionError as error:
            raise AssertionError(f"{ident} {error}") from error
        counts[result["status"]] += 1
    for ident, (case, result) in selected.items():
        if case["intent"] == "reject":
            control = ident.replace("s-phalanx-below", "s-phalanx-min")
            require(case["control_id"] == control and checked[ident] == checked[control],
                    f"{ident} differs from the measured 100-meter control")
    require(counts == {"matched": 32, "unreached": 8}, f"incorrect grade totals {counts}")
    print(f"{report['simulator_sha256'][:8]} Motor Brigade 32 matched, 8 unreached rejections, "
          f"{sum(map(len, checked.values())):,} checked frames, 240 damaging contacts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=runner.ROOT / "build/roster-full24")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    options = parser.parse_args()
    audit(options.reports, options.cache)
