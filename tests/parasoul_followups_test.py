"""Check Parasoul control inputs, native timing, outcomes and restored replays."""
import argparse
from collections import Counter
import hashlib
import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_followups as suite
import roster_combo_recovery
from roster_status import gameplay_match, read_report

runner = importlib.import_module("compare-roster")
INPUTS = "7ed729f5737b635930a77ddfe54ab4f980cc8d81e3d16c3a4e352aa01ce59fd2"
NATIVE = "51689ae724dae647205aa160be09c3a2caad374d8983f6713413fe2d7d078f94"
W49 = "28a082593a9be05055b4ee05a4f0c2a0c92b366e218e45e1e81fd9c771e20f13"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def inventory():
    cases = list(suite.generate())
    runner.validate(cases)
    require(runner.key(cases) == INPUTS and len(cases) == 192, "changed controls")
    require(sum(len(c["frames"]) for c in cases) == 38761, "changed duration")
    require("parasoul" not in roster_combo_recovery.CHARACTERS and
            "parasoul" not in roster_combo_recovery.RECOVERY, "base adapter was mutated")
    for group, size in zip(suite.GROUPS, (64, 24, 72, 16, 16), strict=True):
        rows = list(suite.generate([group]))
        require(len(rows) == size, group)
        full = [r for r in rows if ".first-bounce-t" not in r["id"]]
        sides = Counter((r["opponent"], r["player"], r["facing_right"]) for r in full)
        require(sides == {s: len(full) // 8 for s in suite.SETUPS}, group + " incomplete setup matrix")
    return cases


def evidence(case, frames):
    ident = case["id"]
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    mirror = case["opponent"] == "parasoul"
    target = case["expected_move"]
    moves = [row[actor + "move"] for row in frames]
    hits = [row[actor + "hits"] for row in frames]
    life = [row[victim + "life"] for row in frames]
    impacts = [i for i in range(1, len(hits)) if hits[i] != hits[i-1]]
    require(moves[-1] == 20, ident + " attacker recovery")
    if ".first-kara-" not in ident:
        require(frames[-1][victim + "move"] == 20, ident + " target recovery")
    if ".first-bounce-" in ident:
        press = next(i for i, row in enumerate(case["frames"]) if i > 22 and row[case["player"]-1])
        require(moves[29] == 141 and hits[29] == 1 and life[29] == 15050, ident)
        if press < 31:
            # The earlier input goes directly to j.LP. The bounce is absent.
            require(moves[30] == 132 and 142 not in moves, ident)
        else:
            first = max(41, press)
            require(moves[30:first] == [142] * (first - 30) and moves[first] == target, ident)
            require([row[actor + "stop"] for row in frames[30:41]] == list(range(10, -1, -1)), ident)
            if target == 141:
                # The generic grade only checks the first occurrence of 141.
                # Verify the actual second contact without replacing that grade.
                require(impacts == [29, 64] and moves[65] == 142, ident)
    elif ".first-cancel-" in ident:
        require(moves[23] == 122 and hits[23] == 1 and moves[35] == target, ident)
        if target == 224:
            ticks = [23, 96, 101, 107, 113, 119, 125] if mirror else [23, 96, 103, 108, 115, 120, 127]
            require(impacts == ticks and all(frames[i][victim + "move"] == 20 for i in (94, 95)), ident)
            require([life[i] for i in ticks] == [14800, 14420, 14040, 13660, 13328, 13038, 12784], ident)
        elif target == 220:
            require(impacts == [23, 115] and life[-1] == 13050, ident)
        else:
            require(moves[82] == 222 and moves[163] == 223 and
                    (hits[-1], life[-1]) == ((66, 12670) if mirror else (53, 12982)), ident)
    elif ".first-toss-" in ident:
        require(moves[14:29] == [201] * 15 and moves[29] == target and hits[28] == 0, ident)
    elif ".first-launch-" in ident:
        require(impacts == [20] and moves[20] == 130 and moves[31] == 64 and moves[35] == 83, ident)
    elif ".first-air-" in ident:
        block = next(i for i, row in enumerate(frames) if row[victim + "blocked"])
        require(moves[12] == 402 and moves[block] == 425 and frames[block][actor + "y"] > 0, ident)
        require(frames[-1][victim + "blocked"] == 1 and frames[-1][actor + "life"] == 15500, ident)
        if target == 428:
            require(block == (19 if mirror else 18) and moves.index(428) == (28 if mirror else 26), ident)
        else:
            require(block == (25 if mirror else 21) and 428 not in moves, ident)
    elif ".first-kara-" in ident:
        start, end = (16, 67) if target == 174 else (12, 70)
        first = 8 if target == 174 else 4
        require(moves[first:first+2] == [case["source"], target], ident)
        require(all(bool(row[actor + "holding"]) == (start <= i < end) for i, row in enumerate(frames)), ident)
        require((hits[-1], life[-1]) == ((3, 14550) if target == 174 else (2, 14600)), ident)
    else:
        raise AssertionError(ident)


def check(cases, reports, cache, build, baseline):
    report = read_report(reports, "parasoul", cases)
    require(report and report["frames"] == report["checked"] == 38761 and
            not report["rollback_differences"], "incomplete or nondeterministic replay")
    trace = build / "filia-trace.exe"
    require(hashlib.sha256(trace.read_bytes()).hexdigest() == report["simulator_sha256"], "stale host")
    if baseline:
        require(report["simulator_sha256"] == W49, "expected frozen W49")
    digests, failures = [], []
    for case, row in zip(cases, report["results"], strict=True):
        ident = case["id"]
        frames, reason = runner.read_trace(cache / row["reference_bank"] / (runner.key(case) + ".z"))
        require(not reason and len(frames) == len(case["frames"]), ident)
        digests.append(runner.key(frames))
        evidence(case, frames)
        if not gameplay_match(row):
            failures.append((ident, row.get("first", {}).get("tick")))
        else:
            grade = runner.outcome(case, frames)
            require(row["status"] == ("unreached" if grade else "matched") and
                    row.get("outcome_error") == grade, ident + " original outcome")
    require(runner.key(digests) == NATIVE, "native frames changed")
    if baseline:
        expected = []
        for case in cases:
            ident = case["id"]
            if ".first-bounce-" in ident:
                t = next(i for i, row in enumerate(case["frames"]) if i > 22 and row[case["player"]-1])
                if 31 <= t <= 40:
                    expected.append((ident, 41))
            if ".first-kara-air." in ident:
                expected.append((ident, 8))
        require(failures == expected and len(failures) == 65, "W49 first differences changed")
    else:
        require(not failures, str(failures[:5]))
    print(report["simulator_sha256"], report["counts"], report["checked"], "ticks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--baseline-w49", action="store_true",
                        help="Audit the known 65 W49 discrepancies separately from the passing host gate")
    args = parser.parse_args()
    cases = inventory()
    if args.reports or args.cache or args.build or args.baseline_w49:
        if not (args.reports and args.cache and args.build):
            parser.error("Supply --reports, --cache and --build together")
        check(cases, args.reports, args.cache, args.build, args.baseline_w49)
    else:
        print("Checked", len(cases), "Parasoul follow-up inputs")


if __name__ == "__main__":
    main()
