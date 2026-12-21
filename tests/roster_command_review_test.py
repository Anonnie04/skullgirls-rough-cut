"""Check the classification, direct command streams and measured native controls offline."""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_command_reference as adapter
import roster_command_review as review
from roster_status import gameplay_match, read_report

runner = importlib.import_module("compare-roster")
# Freeze all command inputs independently from the report's regenerated hash.
INPUTS = "17d736794cb260214c0da159f9f1bb5374cc47c3f1a0d1223a43d1fa79a0d36e"
PRIOR_FLOOR = "393551296b40517d53c4fb50801c0fb1ecb2ff66b68ed9706c927ab0beb4874d"
DISABLED_FLOOR = {152: (37, 103, 109), 155: (59, 125, 131), 168: (93, 96, 127)}
PRIOR_STOPS = {
    152: (14, "s.CmdThrow"), 155: (36, "s.ArmoredCmdThrow_ForReal"),
    168: (17, "s.CmdThrow"), 218: (13, "JazzHands_ForReal"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def generated(folder, source):
    commands = folder / "commands.jsonl"
    require(runner.filia.digest(commands) == INPUTS, "command cases changed")
    cases = list(map(json.loads, commands.read_bytes().splitlines()))
    runner.validate(cases)
    summary = json.loads((folder / "summary.json").read_bytes())
    actual = list(map(json.loads, (folder / "classified.jsonl").read_bytes().splitlines()))
    require(len(cases) == summary["probes"] == 48 and
            sum(len(c["frames"]) for c in cases) == summary["frames"] == 19128, "wrong command counts")
    require(len(actual) == summary["destinations"] == 1368 and
            sum(r["immediate"] for r in actual) == summary["immediate"] == 800 and
            Counter(r["route"] for r in actual) == summary["routes"] and
            Counter(r["observation"] for r in actual) == summary["observations"], "bad destination summary")
    pairs = {(r["character"], r["target"]) for r in actual if r["route"] == "direct"}
    require(len(pairs) == 6 and
            Counter((c["character"], c["primary_target"]) for c in cases) == {p: 8 for p in pairs},
            "expected eight trials per uncovered direct command")
    if source:
        baseline = json.loads((source / "summary.json").read_bytes())
        require(summary["review_host"] == baseline["simulator_sha256"], "review host changed")
        rows = [r for slug in review.CHARACTERS for r in review.classify(source, slug)]
        require(rows == actual, "stale classification")
    return cases


def control(case, old, reason, new):
    move, ident = case["expected_move"], case["id"]
    who = "" if case["player"] == 1 else "p2_"
    if move in PRIOR_STOPS:
        tick, name = PRIOR_STOPS[move]
        require(len(old) == tick and reason == f"tick {tick}, capture in {name}", ident + " old stop")
    else:
        require(not reason and len(old) == len(new), ident + " missing prior control")
    if move in (168, 218):
        # The history-only fixture omits the rotation counter. Its earlier
        # mistaken command remains visible in the prior reference bank.
        require(all(f[who + "move"] == (173 if move == 218 else 152) for f in old[9:]) and
                new[9][who + "move"] == move, ident + " missing rotation correction")
        old = old[:9]
    require(old == new[:len(old)], ident + " changed prefix")
    return len(old)


def check_timing(case, rows):
    move, ident = case["expected_move"], case["id"]
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    right = case["facing_right"] == (case["player"] == 1)
    start = 9 if move in (218, 168) else 6
    require(rows[start][who + "move"] == (205 if move == 254 else move), ident + " entry")
    if move == 254:
        hits, life, held = [24], [15150], (0, 0)
        require(all(r[who + "move"] != move for r in rows), ident + " changed taunt outcome")
    elif move == 166:
        hits, life, held = [], [], (0, 0)
    elif move == 218:
        delay = 0 if right else 4
        hits = [54, *(t + delay for t in (85, 110, 132, 157, 350, 386))]
        life, held = [15500, 15200, 14900, 14600, 14300, 14200, 10700], (54, 442 + delay)
    elif move == 168:
        hits, life, held = [70, 172, 176], [15500, 15500, 12500], (70, 95)
    else:
        delay = 22 if move == 155 else 0
        hits = [t + delay for t in (14, 49, 79, 102)]
        life, held = [15500, 15200, 14900, 13800], (14 + delay, 102 + delay)
    for tick, row in enumerate(rows):
        total = sum(tick >= hit for hit in hits)
        if move in DISABLED_FLOOR:
            begin, _, end = DISABLED_FLOOR[move]
            require(row[who + "y"] == (-38 if begin <= tick < end else 0), ident + " floor timing")
        require(row["tick"] == tick and row[who + "hits"] == total and not row[who + "blocked"] and
                row[who + "holding"] == (held[0] <= tick < held[1]) and not row[other + "holding"] and
                not row[other + "hits"] and row[other + "life"] == (life[total - 1] if total else 15500),
                f"{ident} changed command contact at {tick}")
    return move not in (166, 254)


def check_old_floor(case, source, frames):
    # The archived pilot forced ground collision throughout. Its only
    # observable difference is the specific interval after each unlink.
    y = "y" if case["player"] == 1 else "p2_y"
    _, first, end = DISABLED_FLOOR.get(case["expected_move"], (0, 0, 0))
    for tick, (old, current) in enumerate(zip(source, frames, strict=True)):
        expected = dict(current, **{y: 0}) if first <= tick < end else current
        require(old == expected, f"{case['id']} changed floor control at {tick}")
    return end - first


def check_reaction(case, frames):
    """Check the linked commands' native post-release contact states."""
    move = case["expected_move"]
    if move not in DISABLED_FLOOR:
        return
    side = "p2_" if case["player"] == 1 else ""
    sign = 1 if case["facing_right"] == (case["player"] == 1) else -1
    filia = case["opponent"] == "filia"

    def require_state(tick, victim, pose, stop, vx, vy):
        actual = tuple(frames[tick][side + field] for field in ("move", "pose", "stop", "vx", "vy"))
        expected = victim - 4 * filia, pose + 94 * filia, stop, vx * sign, vy
        require(actual == expected, f"{case['id']} changed native victim at {tick}")

    if move in (152, 155):
        start, vx, vy = (104, -25, 16.5) if move == 152 else (126, -6, 22.5)
        for i in range(5):
            require_state(start + i, 310, 648, 4 - i, vx, vy)
    else:
        require_state(171, 263, 658, 0, 0, 0)
        require_state(172, 245, 645, 2, 9, 15)
        require_state(175, 245, 645, 0, 9, 13.5)
        require_state(176, 276, 663, 45, 2, 32)


def audit(cases, before, after, cache, require_match, floor_control):
    totals, hosts = Counter(), set()
    for slug in review.COMMANDS:
        batch = [c for c in cases if c["character"] == slug]
        previous, report = [read_report(root, slug, batch) for root in (before, after)]
        require(previous and report, "missing reports for " + slug)
        hashes = dict(report["reference_hashes"])
        adapter_file = Path(adapter.__file__)
        require(hashes.pop(adapter_file.name, None) == runner.filia.digest(adapter_file) and
                hashes == previous["reference_hashes"], "unexpected native reference dependencies for " + slug)
        hosts.add(report["simulator_sha256"])
        require(not report["rollback_differences"], "restoration failure for " + slug)
        floor = read_report(floor_control, slug, batch) if floor_control else None
        if floor_control:
            require(floor and floor["reference_hashes"] == {**hashes, adapter_file.name: PRIOR_FLOOR} and
                    runner.key(floor["reference_hashes"]) == floor["reference_key"], "wrong floor control")
        for index, (case, prior, row) in enumerate(zip(batch, previous["results"], report["results"], strict=True)):
            ident = case["id"]
            key = runner.key(case) + ".z"
            for h, item in ((previous, prior), (report, row)):
                require(item["reference_bank"] == h["reference_key"] == runner.key(h["reference_hashes"]),
                        ident + " inconsistent bank")
            old, reason = runner.read_trace(cache / prior["reference_bank"] / key)
            frames, stop = runner.read_trace(cache / row["reference_bank"] / key)
            require(len(old) == prior["checked"] and reason == prior.get("reason"), ident + " stale prefix")
            require(not stop and not row.get("reason") and len(frames) == row["checked"] == len(case["frames"]),
                    ident + " incomplete command replay")
            totals["preserved"] += control(case, old, reason, frames)
            if floor:
                ref = floor["results"][index]
                require(ref["reference_bank"] == floor["reference_key"] and ref["checked"] == len(frames),
                        ident + " bad floor control")
                prior_floor, stopped = runner.read_trace(cache / ref["reference_bank"] / key)
                require(not stopped, ident + " stopped floor control")
                totals["floor_rows_changed"] += check_old_floor(case, prior_floor, frames)
            positive = check_timing(case, frames)
            check_reaction(case, frames)
            error = runner.outcome(case, frames)
            require((error is None) == positive and error == row.get("outcome_error"), ident + " outcome mismatch")
            if row["status"] == "different":
                first = row["first"]
                require(first["original"] == frames[first["tick"]] and not row.get("rollback") and
                        first["differences"], ident + " unsupported comparison difference")
            else:
                require(gameplay_match(row) and row["status"] == ("matched" if positive else "unreached"),
                        ident + " invalid equal grade")
            if require_match:
                require(gameplay_match(row), ident + " unresolved frame difference")
            totals.update({row["status"]: 1, "checked": len(frames)})
    require(len(hosts) == 1, "mixed host builds")
    print("Command comparison", hosts.pop(), dict(totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generated", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--floor-control", type=Path, help="Optional historical fixture with forced floor collision")
    for arg in ("before", "after", "cache"):
        parser.add_argument("--" + arg, type=Path)
    parser.add_argument("--require-match", action="store_true")
    args = parser.parse_args()
    inputs = generated(args.generated, args.review)
    print("Checked 1,368 destinations and 48 command probes")
    if args.before or args.after or args.cache or args.require_match or args.floor_control:
        if not (args.before and args.after and args.cache):
            parser.error("comparison requires --before, --after and --cache")
        audit(inputs, args.before, args.after, args.cache, args.require_match, args.floor_control)
