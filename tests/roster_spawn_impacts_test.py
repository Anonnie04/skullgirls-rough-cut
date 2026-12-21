"""Verify authored pauses, re-hits and damage for eleven spawned attack families."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import read_report

# Measured first tick, last tick, contact count and final victim life.
# Each family has four mirror and four Filia runs. Big Band's two Filia
# schedules differ in the number of secondary contacts during Jazz Combo.
FAMILIES = {
    "bigband": ("s-jazzcombo.super", {(90, 246, 77, 9079): 4,
                                    (96, 245, 56, 10403): 2, (96, 245, 50, 10697): 2}),
    "double": ("j-hk.close", {(25, 55, 3, 13700): 8}),
    "fukua": ("s-superfireball.super", {(59, 77, 4, 12875): 8}),
    "annie": ("s-saganbeam.super", {(70, 136, 23, 12958): 8}),
    "valentine": ("s-dioscalpels.super", {(79, 85, 7, 12849): 4, (78, 85, 8, 12619): 4}),
    "blackdahlia": ("s-superbunnybrigade.super", {(173, 236, 3, 13963): 8}),
    "robofortune": ("s-superlaser.super", {(143, 259, 30, 12318): 8}),
    "annie/pillar": ("s-pillarofcreation.super", {(74, 119, 2, 13750): 8}),
    "fukua/chop": ("s-shadowclone-h.release", {(145, 145, 1, 14900): 8}),
    "marie": ("s-giganlaser-h.special", {(83, 96, 2, 14820): 4, (83, 98, 2, 14820): 4}),
    "squigly": ("s-flameball.super", {(153, 216, 8, 11176): 4,
                                    (155, 218, 8, 11176): 2, (155, 219, 8, 11176): 2}),
}
PERIOD = {"fukua": 6, "annie": 3, "robofortune": 4, "valentine": 1}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def verify(reports, cache, binary):
    digest = runner.filia.digest(binary)
    checked = contacts = missed = 0
    for family, (label, expected) in FAMILIES.items():
        name = family.partition("/")[0]
        cases = list(map(json.loads, (reports / name / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(reports, name, cases)
        require(report and report["simulator_sha256"] == digest, f"{name} build mismatch")
        remaining = {f"{name}.vs-{foe}.p{side}.{label}.{facing}"
                     for foe, side, facing in product((name, "filia"), (1, 2), ("r", "l"))}
        observed = Counter()
        for case, result in zip(cases, report["results"], strict=True):
            ident = case["id"]
            if ident not in remaining:
                continue
            remaining.remove(ident)
            errors = []
            rows = original(cache, case, result, errors)
            # The frozen inventory requests 181 in both directions. Facing
            # left selects 182 instead. Keep the missed action visible even
            # though the complete contact and damage schedules agree.
            left_laser = name == "robofortune" and case["facing_right"] != (case["player"] == 1)
            if left_laser:
                require(case["expected_move"] == 181 and result["outcome_error"] == "did not enter 181"
                        and result["observed_moves"] == result["reference_moves"] == [21, 24, 182, 184, 186, 188],
                        f"{ident} unexpected left-facing branch")
                missed += 1
            require(result["status"] == ("unreached" if left_laser else "matched")
                    and not errors and not result.get("rollback") and not result.get("first")
                    and len(rows) == result["checked"] == len(case["frames"]),
                    f"{ident} {result['status']} {errors}")
            owner, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
            hits = [row[owner + "hits"] for row in rows]
            ticks = [i for i, (a, b) in enumerate(zip([0] + hits, hits)) if a != b]
            require(ticks and len(ticks) == hits[-1] and not rows[-1][owner+"blocked"],
                    f"{ident} missing or simultaneous contacts")
            if family in PERIOD:
                require(ticks == list(range(ticks[0], ticks[-1]+1, PERIOD[family])),
                        f"{ident} incorrect re-hit timing {ticks}")
            if family == "annie/pillar":
                right = case["facing_right"] == (case["player"] == 1)
                for i, pause in ((74, 50), (119, 25)):
                    require(rows[i][victim+"stop"] == pause and rows[i][victim+"facing"] == int(not right),
                            f"{ident} incorrect facing or pause on tick {i}")
            observed[ticks[0], ticks[-1], len(ticks), rows[-1][victim+"life"]] += 1
            checked += len(rows)
            contacts += len(ticks)
        require(not remaining and observed == expected, f"{name} missing {remaining}, observed {observed}")
    require(missed == 4, "expected four missed left-facing move requests")
    print(f"{digest[:8]} {8*len(FAMILIES)-missed} matched, {missed} unreached, {checked:,} frames, {contacts:,} hits")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, required=True)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    args = cli.parse_args()
    verify(args.reports, args.cache, args.build / ("filia-trace" + runner.EXT))
