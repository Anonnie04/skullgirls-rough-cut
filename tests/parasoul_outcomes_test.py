"""Check the supplemental Parasoul streams and optionally their offline replay evidence."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from parasoul_outcomes import generate
from roster_reference_delta import original, runner
from roster_status import read_report

# Zero-based impact ticks and remaining defender life in the original.
AIR = {
    136: ((26,), (14950,)),
    141: ((19,), (15050,)),
    134: ((34, 42, 50), (15350, 15200, 15050)),
    159: ((26, 51), (14900, 14100)),
    160: ((26, 52, 59, 69, 76), (14950, 14650, 14350, 14088, 13859)),
}
BRIGADE = {"parasoul": (70, 76, 82, 88, 94, 100), "filia": (71, 78, 83, 90, 95, 102)}
W31 = "3e85308cb30e5470881a312fd98f3b7947cf09ffa9651327c393259489d9090d"


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def physical(case):
    return runner.key([case.get(k) for k in ("opponent", "player", "facing_right", "gap", "x", "meter", "frames")])


def inventory(cases, baseline=None):
    runner.validate(cases)
    expected = {(foe, side, facing): 15 for foe in BRIGADE for side in (1, 2) for facing in (True, False)}
    require(Counter((c["opponent"], c["player"], c["facing_right"]) for c in cases) == expected,
            "incomplete setups")
    ids = {c["id"] for c in cases}
    keys = {physical(c) for c in cases}
    require(len(ids) == len(keys) == 120, "duplicate ID or physical replay")
    if baseline:
        raw = baseline.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == W31, "unexpected baseline inventory")
        for old in map(json.loads, raw.splitlines()):
            require(old["id"] not in ids and physical(old) not in keys, old["id"] + " reused from W31")
    by_id = {c["id"]: c for c in cases}
    for c in cases:
        who = c["player"] - 1
        if c["category"] == "contact" and c["intent"] == "hit":
            whiff = by_id[c["id"].replace("-hit.", "-miss.")]
            block = by_id[c["id"].replace("-hit.", "-block.")]
            require(whiff["gap"] > c["gap"] == block["gap"] and whiff["frames"] == c["frames"] and
                    all(a[who] == b[who] for a, b in zip(block["frames"], c["frames"], strict=True)),
                    c["id"] + " inconsistent guard or distance controls")
        if "control_id" in c:
            at = by_id[c["control_id"]]
            require(at["meter"][who] == c["control_meter"] == 100 and
                    c["meter"][who] == (98 if c["intent"] == "reject" else 99) and
                    all(at[k] == c[k] for k in ("opponent", "player", "facing_right", "gap", "frames", "expected_move")),
                    c["id"] + " inconsistent meter control")


def check_case(c, rows):
    actor, victim = ("", "p2_") if c["player"] == 1 else ("p2_", "")
    move = c["expected_move"]
    require(rows[-1]["move"] == rows[-1]["p2_move"] == 20, "missing recovery")
    require(not runner.outcome(c, rows), "unreached original intent")
    ticks, life = (), ()
    if move in AIR:
        if c["intent"] != "miss":
            ticks, life = AIR[move]
            require(rows[ticks[0]]["y"] > 0 and rows[ticks[0]]["p2_y"] > 0, "first impact must be airborne")
            if c["intent"] == "block":
                life = (15500,) * len(ticks)
            for j, tick in enumerate(ticks):
                target = c["source_move"] if not j and c["category"] == "cancel" else move
                require(rows[tick][actor+"move"] == target, f"incorrect attack at tick {tick}")
    elif move == 25:
        require(rows[30][actor+"move"] == 21 and rows[31][actor+"move"] == 25 and
                rows[30][actor+"facing"] != rows[31][actor+"facing"], "incorrect crouch turn")
    elif move == 224:
        if c["intent"] == "reject":
            require(rows[6][actor+"move"] == 115, "missing fallback kick")
        else:
            require(rows[6][actor+"move"] == 224, "missing Phalanx at tick 6")
            ticks = BRIGADE[c["opponent"]]
            life = (15120, 14740, 14360, 14028, 13738, 13484)
    else:
        raise AssertionError(f"unexpected move {move}")

    count = 0
    for i, frame in enumerate(rows):
        count += int(i in ticks)
        hit, blocked = (0, count) if c["intent"] == "block" else (count, 0)
        require((frame[actor+"hits"], frame[actor+"blocked"], frame[victim+"life"]) ==
                (hit, blocked, life[count-1] if count else 15500), f"incorrect contact at tick {i}")
    return count


def verify(cases, reports, cache, originals_only=False):
    summary = read_report(reports, "parasoul", cases)
    require(summary and runner.key(summary["reference_hashes"]) == summary["reference_key"], "invalid report")
    measured, contacts = {}, 0
    for case, result in zip(cases, summary["results"], strict=True):
        ident = case["id"]
        errors = []
        rows = original(cache, case, result, errors)
        require(not errors and len(rows) == len(case["frames"]) and not result.get("reason"),
                f"{ident} original evidence {errors} {result.get('reason')}")
        try:
            contacts += check_case(case, rows)
        except AssertionError as exc:
            raise AssertionError(ident + " " + str(exc)) from exc
        if case["category"] == "meter":
            measured[ident] = rows
    for case in cases:
        if "control_id" in case and case["intent"] == "move":
            require(measured[case["id"]] == measured[case["control_id"]], case["id"] + " differs from 100")
    print(f"Verified {len(cases)} supplemental originals, {summary['checked']:,} frames, {contacts} contacts. "
          f"Host {summary['simulator_sha256'][:8]} {summary['counts']}, "
          f"{summary['rollback_differences']} rollback differences")
    if not originals_only:
        require(summary["counts"] == {"matched": len(cases)}, "host comparison has non-passing cases")
        require(not summary["rollback_differences"], "host rollback differences")
    return summary


def survey_links(survey, supplemental, cases):
    """Associate missed survey actions with independent controls without changing grades."""
    data = (survey / "parasoul" / "inputs.jsonl").read_bytes()
    require(hashlib.sha256(data).hexdigest() == W31, "changed Parasoul survey")
    requested = list(map(json.loads, data.splitlines()))
    main = read_report(survey, "parasoul", requested)
    require(main and main["counts"] == {"matched": 1300, "unreached": 60}
            and not main["rollback_differences"], "unexpected Parasoul survey grades")
    for key in ("simulator_sha256", "reference_key"):
        require(main[key] == supplemental[key], f"survey and supplemental {key} differ")

    def identity(case):
        return tuple(case[k] for k in ("opponent", "player", "facing_right", "expected_move", "intent"))

    controls = {}
    for case in cases:
        key = identity(case)
        if case["category"] == "meter":
            key += (case["meter"][case["player"]-1],)
        require(key not in controls, "ambiguous supplemental action")
        controls[key] = case
    counts = Counter()
    links = []
    for case, result in zip(requested, main["results"], strict=True):
        if result["status"] == "matched":
            continue
        ident = case["id"]
        require(result["outcome_error"] and not result.get("first") and
                result["checked"] == len(case["frames"]), ident)
        key = identity(case)
        if case["category"] == "meter":
            require(key[-2:] == (224, "reject") and case["meter"][case["player"]-1] == 99
                    and 224 in result["observed_moves"], ident)
            evidence = [controls[key[:-1] + ("move", meter)] for meter in (100, 99)]
            evidence.append(controls[key + (98,)])
            kind = "meter boundary"
        else:
            probe = controls[key]
            if case["category"] == "cancel":
                require(probe["source_move"] == case["source_move"], ident)
            evidence = [probe]
            kind = case["intent"] if case["category"] in ("close", "block") else case["category"]
        counts[kind] += 1
        links.append(dict(id=ident, status=result["status"], reason=result["outcome_error"],
                          kind=kind, independent_controls=[c["id"] for c in evidence]))
    require(counts == {"hit": 16, "block": 24, "cancel": 8, "movement": 4, "meter boundary": 8},
            str(counts))
    print(f"Mapped {len(links)} unchanged survey misses to separate controls {dict(counts)}")
    return links


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Original W31 Parasoul inputs.jsonl")
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--survey", type=Path, help="Check the unmet actions in the main survey")
    parser.add_argument("--links", type=Path, help="Write the independent control IDs for each survey miss")
    parser.add_argument("--originals-only", action="store_true",
                        help="Check native outcomes, printing host differences without requiring parity")
    options = parser.parse_args()
    if bool(options.reports) != bool(options.cache):
        parser.error("Pass --reports and --cache together")
    if options.originals_only and not options.reports:
        parser.error("--originals-only requires --reports and --cache")
    if options.survey and (not options.reports or options.originals_only):
        parser.error("--survey requires a strict supplemental replay")
    if options.links and not options.survey:
        parser.error("--links requires --survey")
    cases = list(generate())
    inventory(cases, options.baseline)
    if options.reports:
        summary = verify(cases, options.reports, options.cache, options.originals_only)
        if options.survey:
            links = survey_links(options.survey, summary, cases)
            if options.links:
                options.links.parent.mkdir(parents=True, exist_ok=True)
                options.links.write_text(json.dumps(links, indent=2) + "\n", encoding="utf-8")
    else:
        print("Verified 120 supplemental inputs and controls")
