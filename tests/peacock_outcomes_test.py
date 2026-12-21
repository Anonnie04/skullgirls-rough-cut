"""Verify the fixed Peacock supplemental inventory and cached airborne impact evidence."""
import argparse
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from peacock_outcomes import generate
from roster_reference_delta import original, runner
from roster_status import read_report

INPUTS = "a3bc707690bab220786c96f33b9caf25be30da680548ca2bccf8bdcfd3fa9127"


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def impact(case, frames):
    """Check both points at contact and through release of the defender's hitstop."""
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    entry = 252 if case["opponent"] == "peacock" else 229
    for tick, row in enumerate(frames):
        require(row[who+"hits"] == int(tick >= 48) and row[who+"blocked"] == 0 and
                row[other+"life"] == (15000 if tick >= 48 else 15500), f"contact at {tick}")
    row = frames[48]
    require(row[who+"move"] == 140 and row[who+"y"] > 0 and row[other+"y"] == 82 and
            row[other+"vy"] == 12 and abs(row[other+"vx"]) == 10, "airborne impact")
    for tick in range(48, 58):
        row = frames[tick]
        require(row[other+"move"] == entry and row[other+"record"] == 1 and
                row[other+"ticks_left"] == 0 and row[other+"stop"] == 57 - tick,
                f"hitstop frame at {tick}")
    require(frames[58][other+"move"] == entry+2 and frames[60][other+"move"] == entry+3,
            "air reaction branch")


def verify(cases, reports, cache, originals_only):
    report = read_report(reports, "peacock", cases)
    require(report and runner.key(report["reference_hashes"]) == report["reference_key"],
            "missing report or invalid bank identity")
    trials = set()
    for case, result in zip(cases, report["results"], strict=True):
        errors = []
        frames = original(cache, case, result, errors)
        ident = case["id"]
        require(not errors and not result.get("reason") and len(frames) == len(case["frames"]) and
                not runner.outcome(case, frames), f"{ident} incomplete original evidence {errors}")
        if case["expected_move"] == 140 and case["intent"] == "hit":
            try:
                impact(case, frames)
            except AssertionError as exc:
                raise AssertionError(f"{ident} {exc}") from exc
            trials.add((case["primary_target"], case["opponent"], case["player"], case["facing_right"]))
        if case["category"] == "cancel":
            side = "" if case["player"] == 1 else "p2_"
            require(all(row[side+"move"] == 124 for row in frames[4:55]) and
                    frames[55][side+"move"] == 126 and frames[75][side+"hits"] == 2,
                    f"{ident} broken cancel sequence")
    require(len(trials) == 24, "missing a direction, matchup, facing or player")
    print(f"120 originals, {report['checked']:,} frames, 24 air impacts verified. "
          f"Host {report['simulator_sha256'][:8]} {report['counts']}, "
          f"{report['rollback_differences']} rollback differences")
    if not originals_only:
        require(report["counts"] == {"matched": 120}, "host differences remain")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--originals-only", action="store_true",
                        help="Check original evidence and print the host grades without requiring parity")
    args = parser.parse_args()
    if bool(args.reports) != bool(args.cache) or args.originals_only and not args.reports:
        parser.error("Offline verification requires --reports and --cache together")
    cases = list(generate())
    runner.validate(cases)
    inputs = b"".join(runner.encode(c) + b"\n" for c in cases)
    require(len(cases) == 120 and hashlib.sha256(inputs).hexdigest() == INPUTS, "changed supplemental inputs")
    if args.reports:
        verify(cases, args.reports, args.cache, args.originals_only)
    else:
        print("Verified 120 fixed Peacock supplemental inputs")
