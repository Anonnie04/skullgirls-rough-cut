"""Check the transition from a missed jab into held walk on both sides."""
import argparse
from collections import Counter
import json
from pathlib import Path

from filia_inventory import B, F, LP, D, mirror
from roster_first_pass import save_rows
from roster_inventory import CHARACTERS
from roster_reference_delta import original, runner
from roster_status import gameplay_match


def generate(slug, inputs):
    """Use the jab and walking actions from the installed survey as both controls."""
    lookup = {(c["opponent"], c["player"], c["facing_right"], c["id"].split(".p" + str(c["player"]) + ".")[-1][:-2]): c
              for c in inputs if c["character"] == slug}
    for opponent in (slug, "filia"):
        for player in (1, 2):
            for right in (True, False):
                for posture in ("s", "c"):
                    jab = lookup[opponent, player, right, posture + "-lp.whiff"]
                    for label, button in (("forward", F), ("back", B)):
                        walk = lookup[opponent, player, right, "walk-" + label + ".movement"]
                        hold = button if right == (player == 1) else mirror(button)
                        seq = [0] * 4 + [LP if posture == "s" else LP | D] + [hold] * 91
                        frames = [[k, 0] if player == 1 else [0, k] for k in seq]
                        ident = f"{slug}.vs-{opponent}.p{player}.{posture}-lp-to-{label}.movement.{'r' if right else 'l'}"
                        yield dict(walk, id=ident, frames=frames, gap=1300, category="movement", intent="miss",
                                   source_move=jab["expected_move"])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(args, slug, cases):
    folder = args.reports / slug
    raw = (folder / "inputs.jsonl").read_bytes()
    report = json.loads((folder / "report.json").read_bytes())
    require(report["simulator_sha256"] == runner.filia.digest(args.build / ("filia-trace" + runner.EXT)), slug)
    require(report["character"] == slug and report["cases"] == len(cases) == 32, slug)
    require(report["inputs_sha256"] == runner.filia.digest(folder / "inputs.jsonl"), slug)
    require(list(map(json.loads, raw.splitlines())) == cases, f"{slug}: different test inputs")
    before = {}
    if args.before:
        prior = args.before / slug
        require((prior / "inputs.jsonl").read_bytes() == raw, slug)
        baseline = json.loads((prior / "report.json").read_bytes())
        for key in ("reference_key", "comparator_sha256", "inputs_sha256", "cases"):
            require(report[key] == baseline[key], f"{slug}: changed {key}")
        before = {r["id"]: r for r in baseline["results"]}
    counts = Counter()
    for case, result in zip(cases, report["results"], strict=True):
        ident = case["id"]
        errors = []
        require(ident == result["id"], ident)
        frames = original(args.cache, case, result, errors)
        require(not errors and not result.get("rollback"), (ident, errors))
        if before:
            earlier = before[ident]
            require(earlier["reference_bank"] == result["reference_bank"], ident)
            if gameplay_match(earlier):
                require(gameplay_match(result) and result["status"] == earlier["status"], f"{ident}: regression")
        confirmed = result["status"] == "matched"
        if confirmed:
            field = "move" if case["player"] == 1 else "p2_move"
            moves = [f[field] for f in frames]
            require(moves.index(case["source_move"]) < moves.index(case["expected_move"]), ident)
            require(not result["hits"] and not result["blocked"] and len(frames) == 96, ident)
        if args.require_match:
            require(gameplay_match(result), (ident, result["status"]))
        counts[result["status"]] += 1
    require(counts == report["counts"], slug)
    return counts, report["checked"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--emit", type=Path)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--before", type=Path)
    parser.add_argument("--require-match", action="store_true")
    args = parser.parse_args()
    if not args.emit and not args.reports:
        parser.error("Use --emit for planning, --reports for a measured check, or both")
    if (args.reports and not args.build) or ((args.before or args.require_match) and not args.reports):
        parser.error("A measured check requires --reports and --build")
    inputs = list(map(json.loads, args.survey.read_bytes().splitlines()))
    totals, ticks, plan = Counter(), 0, []
    for slug in args.character or CHARACTERS:
        cases = list(generate(slug, inputs))
        plan.extend(cases)
        if args.reports:
            counts, checked = verify(args, slug, cases)
            totals.update(counts)
            ticks += checked
    runner.validate(plan)
    if args.emit:
        save_rows(args.emit, plan)
    print(f"{len(plan)} held directions, {dict(totals)}, {ticks} compared ticks")


if __name__ == "__main__":
    main()
