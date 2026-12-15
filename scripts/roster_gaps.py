"""Audit the completed roster reports without starting a new simulation."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from roster_inventory import CHARACTERS, ROOT, VERIFIED_OPPONENTS
from roster_status import read_report


def summarize(report):
    results = report["results"]
    counts = defaultdict(Counter)
    incomplete = defaultdict(list)
    failed_outcomes = defaultdict(list)
    for r in results:
        counts[r["intent"]][r["status"]] += 1
        if r.get("outcome_error"):
            failed_outcomes[r["outcome_error"]].append(r["id"])
        if r.get("reason"):
            incomplete[r["reason"]].append(r["id"])
    return dict(simulator=report["simulator_sha256"], cases=len(results), counts=report["counts"],
                intents=counts, original_outcome_errors=failed_outcomes, incomplete=incomplete)


def movement_summary(report):
    """Keep movement totals separate from the same cases in the full survey."""
    results = [r for r in report["results"] if r["category"] == "movement"]
    groups = defaultdict(list)
    for r in results:
        if r["status"] == "matched":
            continue
        first = min((r[k] for k in ("first", "rollback") if k in r),
                    key=lambda f: f["tick"], default={})
        # Retain actor-relative field names so failures from either player
        # can be compared without losing the affected scenario IDs.
        prefix = "p2_" if r["player"] == 2 else ""

        def side(key):
            actor = key.startswith("p2_") == bool(prefix)
            return ("" if actor else "other_") + key.removeprefix("p2_")

        action = r["id"].split(".")[3]
        fields = tuple(sorted(side(k) for k in first.get("differences", {})))
        tick = first.get("tick", r["checked"] if r["reason"] else None)
        reason = r.get("outcome_error") or r["reason"] or ""
        groups[action, r["status"], tick, fields, reason].append(r["id"])
    symptoms = [dict(action=action, status=status, tick=tick, fields=fields, reason=reason, cases=ids)
                for (action, status, tick, fields, reason), ids in groups.items()]
    return dict(simulator=report["simulator_sha256"], cases=len(results),
                counts=Counter(r["status"] for r in results), checked=sum(r["checked"] for r in results),
                open=symptoms)


def audit(args, slug):
    path = args.inventory / (slug + ".jsonl")
    rows = list(map(json.loads, path.read_bytes().splitlines()))
    movement = [c for c in rows if c["category"] == "movement"]
    splits = {(o, p, f) for o in (slug, *VERIFIED_OPPONENTS) for p in (1, 2) for f in (False, True)}
    for action in {r["id"].split(".")[3] for r in movement}:
        probes = [r for r in movement if r["id"].split(".")[3] == action]
        if len(probes) != len(splits) or {(r["opponent"], r["player"], r["facing_right"]) for r in probes} != splits:
            raise ValueError(f"Incomplete movement inventory for {slug} {action}")
    entry = dict(generated=len(rows), movement_generated=len(movement), survey=None, movement=None)
    # A progress file has not yet passed final control validation or the
    # end-of-run dependency check. It must not produce a measured result.
    survey = None
    for folder in args.reports:
        survey = read_report(folder, slug, rows)
        if survey:
            entry["survey"] = dict(folder=str(folder), **summarize(survey))
            break
    for folder in args.movement:
        selected = read_report(folder, slug, movement)
        if selected:
            entry["movement"] = dict(folder=str(folder), **movement_summary(selected))
            break
    if survey and not entry["movement"]:
        entry["movement"] = dict(folder=entry["survey"]["folder"], **movement_summary(survey))
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=ROOT / "build/roster-inventory")
    parser.add_argument("--reports", nargs="+", type=Path, default=[ROOT / "build/roster-updated"])
    parser.add_argument("--movement", nargs="+", type=Path, default=[])
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-gaps.json")
    args = parser.parse_args()
    result = {}
    for slug in CHARACTERS:
        row = result[slug] = audit(args, slug)
        movement = row["movement"]
        if movement:
            print(slug, movement["simulator"][:8], "movement", dict(movement["counts"]),
                  movement["checked"], "frames")
        else:
            print(slug, "awaiting", row["movement_generated"], "movement probes")
    args.out.parent.mkdir(exist_ok=True, parents=True)
    tmp = args.out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(args.out)


if __name__ == "__main__":
    main()
