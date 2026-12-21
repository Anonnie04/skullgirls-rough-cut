"""Check the four previously divergent Parasoul projectile and helper families."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import read_report


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def audit(folder, cache):
    cases = list(map(json.loads, (folder / "parasoul/inputs.jsonl").read_bytes().splitlines()))
    report = read_report(folder, "parasoul", cases)
    expected = {}
    for foe in ("filia", "parasoul"):
        mirror = foe == "parasoul"
        # Native first and last impact, total contacts and remaining life.
        families = {
            "s-soldiercall-point.special": (111, 135, 2, 15000),
            "s-soldiercall-point.release": (197, 229, 2, 15000) if mirror else (196, 230, 2, 15000),
            "rapid-l.projectile": (176, 188, 3, 13900),
        }
        for suffix in (".super", "-min.meter"):
            families["s-silentscope" + suffix] = (86, 86, 1, 13750)
            families["s-crimsonhunting" + suffix] = (62, 139, 60, 13394) if mirror else (63, 139, 58, 13442)
        for player in (1, 2):
            for facing in ("l", "r"):
                for label, schedule in families.items():
                    expected[f"parasoul.vs-{foe}.p{player}.{label}.{facing}"] = schedule

    checked = contacts = 0
    for case, result in zip(cases, report["results"], strict=True):
        ident = case["id"]
        if ident not in expected:
            continue
        first, last, count, life = expected.pop(ident)
        errors = []
        rows = original(cache, case, result, errors)
        require(not errors and result["status"] == "matched" and not result.get("rollback")
                and result["checked"] == result["frames"] == len(rows), f"{ident} incomplete comparison {errors}")
        actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
        ticks = [i for i, row in enumerate(rows) if row[actor+"hits"] != (rows[i-1][actor+"hits"] if i else 0)]
        require(ticks and (ticks[0], ticks[-1], len(ticks), rows[-1][actor+"hits"], rows[-1][victim+"life"])
                == (first, last, count, count, life), f"{ident} incorrect impact schedule or damage")
        if "rapid-l" in ident:
            require(ticks == [176, 187, 188], f"{ident} overlapping tears did not hit on successive ticks")
        if "soldiercall" in ident:
            require(rows[first][victim+"life"] == 15300 and rows[last][victim+"life"] == 15000,
                    f"{ident} missing capture or release damage")
        if "silentscope" in ident:
            require(rows[first][victim+"stop"] == 25 and rows[-1][actor+"move"] == 20,
                    f"{ident} incorrect stop or recovery")
        checked += len(rows)
        contacts += count
    require(not expected, f"missing cases {sorted(expected)}")
    print(f"{report['simulator_sha256'][:8]} Parasoul 56 matched, {checked:,} frames, {contacts:,} contacts")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reports", type=Path, required=True)
    p.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    options = p.parse_args()
    audit(options.reports, options.cache)
