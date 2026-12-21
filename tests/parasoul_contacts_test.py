"""Audit the extra Parasoul contact cases against raw paired originals."""
import argparse
from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_contacts as suite
from roster_status import gameplay_match, read_report

runner = importlib.import_module("compare-roster")
INPUTS = "d31aef782cc1675a85779c85bec70a648fd1146a6ef886f6c78d111ea28b1bc6"
NATIVE = "b3e170bdd74332e68e0b97add45ac870f034d10200c84f2c23e61b750d2d0d06"
W50 = "c60ba5370d38a1770909ba70318b6412857155765b9d1b07023dc60ee250fa24"


def check(test, message):
    if not test:
        raise AssertionError(message)


def label(case):
    return case["id"].split(".first-")[1].split(".")[0]


def inventory():
    cases = list(suite.generate())
    runner.validate(cases)
    check(len(cases) == 384 and runner.key(cases) == INPUTS, "changed Parasoul inputs")
    check(sum(len(c["frames"]) for c in cases) == 62368, "changed durations")
    setups = Counter((label(c), c["opponent"], c["player"], c["facing_right"]) for c in cases)
    check(len(setups) == len(cases) and len({label(c) for c in cases}) == 48, "missing orientation")
    return cases


def geometry(build, data, report):
    dump = build / "skullgirls-foit-dump.exe"
    hashes = report["reference_hashes"]
    for path in (dump, data / "characters-foits.gfs"):
        check(hashes[path.name] == hashlib.sha256(path.read_bytes()).hexdigest(), path.name)
    boxes = {name: json.loads(subprocess.check_output([dump, data, name, "--boxes"], timeout=120))
             for name in ("parasoul", "filia")}
    # Sprites are one based. The turn mirrors the defender's right edge.
    # Use every vertically intersecting pair, including a point-sized tie.
    for target, limit in (("parasoul", 532), ("filia", 528)):
        pairs = [(r, rr) for top, bottom, _, r in boxes["parasoul"][221 - 1][0]
                 for t, b, _, rr in boxes[target][4 - 1][1] if top <= b and t <= bottom]
        check(max(r + rr for r, rr in pairs) == limit and (426, limit - 426) in pairs,
              target + " jab contact geometry")


def evidence(c, frames):
    name = label(c)
    p, v = ("", "p2_") if c["player"] == 1 else ("p2_", "")
    mirror = c["opponent"] == "parasoul"
    move = [x[p + "move"] for x in frames]
    target = [x[v + "move"] for x in frames]
    lives = [x[v + "life"] for x in frames]
    impacts = [t for t in range(1, len(frames)) if frames[t][p+"hits"] != frames[t-1][p+"hits"]]
    check(move[-1] == 20, c["id"])
    if c["category"] != "release":
        check(target[-1] == 20, c["id"])
    if name.startswith("takeoff-"):
        key = next(i for i, row in enumerate(c["frames"]) if row[c["player"]-1] & 0x3f0)
        check(move[max(key, 8)] == c["expected_move"], name)
        if "forward-" in name or "back-" in name:
            check((98 if "forward-" in name else 100) in move, name)
    elif name.startswith("jab-edge"):
        # P1 and P2 idle from staggered clocks. The miss control keeps
        # the defender's unmodified pose on the collision tick.
        before = 3 if mirror and c["player"] == 2 else 4
        check(move[11] == 112 and frames[11][p+"pose"] == 221 and frames[10][v+"pose"] == before, name)
        check(abs(frames[11][p+"x"] - frames[11][v+"x"]) == c["gap"], name)
        miss = name == "jab-edge1"
        check(not miss or frames[11][v+"pose"] == 4, name)
        check(impacts == ([] if miss else [11]) and lives[-1] == (15500 if miss else 15200), name)
    elif name == "jab-neutral" or name.startswith("counter"):
        interrupted = name != "jab-neutral"
        check(target[10] == ((122 if mirror else 102) if interrupted else 20), name)
        check(impacts == [11] and lives[11] == (15050 if interrupted else 15200), name)
        check(target[35] == 20 and frames[35][v+"pose"] == 2, name)
    elif name.startswith(("sweep-c", "sweep-alone")):
        check(move[22] == 131 and lives[22] == 14450, name)
        if name == "sweep-alone":
            check(impacts == [22], name)
        else:
            tick = 85 if name == "sweep-cmk72" else 80
            check(impacts == [22, tick] and move[tick] == c["expected_move"], name)
            check(target[tick] == (274 if mirror else 241), name)
            check(lives[-1] == (14250 if name == "sweep-clk72" else 13875), name)
    elif name.startswith("sweep-"):
        tick = int(name.split("-")[1])
        check(move[22 if mirror else 16] == 305 and frames[-1][v+"hits"] == 1, name)
        if tick == 84:
            check(457 not in move and 461 not in move and move[96 if mirror else 90] == 447, name)
        else:
            roll = (57 if tick == 54 else 80) if mirror else 74
            check(move.index(c["expected_move"]) == roll and 453 in move[roll:], name)
    elif name.startswith("block-"):
        button = 11 + int(name.split("-")[1])
        if mirror and button == 11:
            check(413 not in move and frames[-1][v+"hits"] == 1, name)
        else:
            check(move.index(413) == max(button, 17) and frames[-1][v+"blocked"] == 1, name)
    elif name.startswith("charge-"):
        check(move[88] == 30, name)
        if name == "charge-36":
            check(move.index(210) == 100, name)
        else:
            check(210 not in move, name)
    elif name.startswith("toss-"):
        check(move[68] == 69 and (move.index(201) == 74 if "release-" in name else 201 not in move), name)
    else:
        raise AssertionError(name)


def audit(cases, args):
    report = read_report(args.reports, "parasoul", cases)
    check(report and report["checked"] == report["frames"] and not report["rollback_differences"],
          "incomplete comparison")
    host = hashlib.sha256((args.build / "filia-trace.exe").read_bytes()).hexdigest()
    check(host == report["simulator_sha256"], "stale host")
    if args.baseline_w50:
        check(host == W50, "expected W50")
    geometry(args.build, args.data, report)
    raw, failures = [], []
    for case, row in zip(cases, report["results"], strict=True):
        path = args.cache / row["reference_bank"] / (runner.key(case) + ".z")
        frames, reason = runner.read_trace(path)
        check(not reason and len(case["frames"]) == len(frames), case["id"])
        raw.append(runner.key(frames))
        evidence(case, frames)
        if not gameplay_match(row):
            failures.append((case["id"], row.get("first", {}).get("tick")))
        else:
            error = runner.outcome(case, frames)
            check(row["status"] == ("unreached" if error else "matched") and
                  row.get("outcome_error") == error, case["id"])
    check(runner.key(raw) == NATIVE, "changed original controls")
    if args.baseline_w50:
        check(runner.key(failures) == "bb224adb60812e4a2219e244d2f67c787e5c78d7ad9cf854894761bc93a39080", "different W50 first failures")
    else:
        check(not failures, str(failures[:5]))
    print(host, report["counts"], report["checked"], "ticks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--data", type=Path, default=Path("runtime/data02"))
    parser.add_argument("--baseline-w50", action="store_true", help="Recheck the frozen W50 discrepancies")
    args = parser.parse_args()
    cases = inventory()
    if args.reports or args.cache or args.build or args.baseline_w50:
        if not (args.reports and args.cache and args.build):
            parser.error("Supply --reports, --cache and --build together")
        audit(cases, args)
    else:
        print("Checked", len(cases), "Parasoul contact controls")


if __name__ == "__main__":
    main()
