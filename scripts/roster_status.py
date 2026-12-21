"""Refresh the per-character measurements without promoting a partial pass."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from roster_inventory import CHARACTERS, ROOT, VERIFIED_OPPONENTS


def _valid_control(case, by_id):
    """Match the same higher-meter positive control required by the comparator."""
    if case["intent"] != "reject" and "control_id" not in case:
        return True
    control, result = by_id.get(case.get("control_id"), ({}, {}))
    if result.get("status") != "matched" or control["intent"] != "move":
        return False
    meter = list(case.get("meter", ()))
    side = case["player"] - 1
    if len(meter) != 2 or side not in (0, 1):
        return False
    start = meter[side]
    meter[side] = case.get("control_meter", start + 1)
    return (meter[side] > start and control.get("meter") == meter and
            all(control.get(k) == case.get(k) for k in ("character", "opponent", "player", "gap", "x",
                                                        "facing_right", "frames", "expected_move")))


def _valid_pass(case, result):
    # This checks evidence retained in the report. Per-tick ordering and
    # contact timing still belong to the original full comparison.
    target = case["expected_move"]
    moves = result.get("reference_moves", [])
    intent = case["intent"]
    if (not moves or moves != result.get("observed_moves") or
            (target in moves) != (intent != "reject") or
            result.get("reference_reached") is not (target in moves) or
            ("source_move" in case and case["source_move"] not in moves) or
            result["checked"] != len(case["frames"]) or case.get("requires") or
            result.get("reason") or result.get("differing_fields") or
            any(k in result for k in ("first", "rollback", "error", "outcome_error"))):
        return False
    hits, blocks = result.get("hits"), result.get("blocked")
    if type(hits) is not int or type(blocks) is not int or min(hits, blocks) < 0:
        return False
    return {"hit": hits > 0 and not blocks, "block": blocks > 0 and not hits,
            "miss": not hits and not blocks, "throw": hits > 0 and not blocks,
            "tech": not blocks, "trade": hits > 0, "move": True, "reject": True}.get(intent, False)


def read_report(folder, slug, cases):
    path = folder / slug / "report.json"
    if not path.exists():
        return None
    report = json.loads(path.read_bytes())
    submitted = path.with_name("inputs.jsonl").read_bytes()
    if hashlib.sha256(submitted).hexdigest() != report["inputs_sha256"]:
        raise ValueError(f"{slug}: report has different inputs, rerun the comparison")
    rows = list(map(json.loads, submitted.splitlines()))
    if len(rows) != len(cases) or rows != cases:
        raise ValueError(f"{slug}: the report is not for the full inventory")
    results = report["results"]
    by_id = {c["id"]: (c, r) for c, r in zip(rows, results, strict=True)}
    counts = Counter()
    categories = {}
    seen = set()
    for case, result in zip(rows, results, strict=True):
        if (case["id"] in seen or result["id"] != case["id"] or case["character"] != slug or
                case["opponent"] not in (slug, *VERIFIED_OPPONENTS) or
                not case["frames"] or case["player"] not in (1, 2) or
                len(case["frames"]) != result["frames"] or not 0 <= result["checked"] <= result["frames"] or
                any(case[k] != result.get(k) for k in ("intent", "category", "player", "opponent",
                                                       "facing_right", "expected_move"))):
            raise ValueError(f"{slug}: invalid case {case['id']}")
        seen.add(case["id"])
        counts[result["status"]] += 1
        categories.setdefault(case["category"], Counter())[result["status"]] += 1
        if result["status"] == "matched" and (
                not _valid_pass(case, result) or not _valid_control(case, by_id)):
            raise ValueError(f"Invalid pass for {case['id']}")
    if (report["character"] != slug or counts != report["counts"] or len(results) != report["cases"] or
            categories != report["categories"] or sum(r["frames"] for r in results) != report["frames"] or
            sum(r["frames"] for r in results if r["status"] == "matched") != report["matched_frames"] or
            sum("rollback" in r for r in results) != report["rollback_differences"] or
            sum(r["checked"] for r in results) != report["checked"] or
            set(counts) - {"matched", "different", "unsupported", "unreached", "error"}):
        raise ValueError(f"{slug}: inconsistent summary")
    return report


def gameplay_match(row):
    """Distinguish full replay agreement from evidence of a requested action."""
    if (row["frames"] <= 0 or row["checked"] != row["frames"]
            or any(k in row for k in ("first", "rollback", "error"))
            or row.get("differing_fields") not in ({}, [])
            or not row.get("reference_moves") or row["reference_moves"] != row.get("observed_moves")):
        return False
    if row["status"] == "unsupported":
        return row.get("reason") == "missing successful at-threshold control"
    if row["status"] == "unreached":
        return not row.get("reason") and bool(row.get("outcome_error"))
    return row["status"] == "matched" and not row.get("reason")


def gameplay_report(survey):
    """Build a display copy while preserving the audited report and its grades."""
    results, notes = [], []
    counts, categories = Counter(), {}
    matched_frames = 0
    for row in survey["results"]:
        if gameplay_match(row):
            if row["status"] != "matched":
                notes.append(dict(character=survey["character"], id=row["id"], status=row["status"],
                                  reason=row.get("outcome_error") or row.get("reason"),
                                  checked=row["checked"], simulator=survey["simulator_sha256"]))
                row = dict(row, status="matched")
            matched_frames += row["checked"]
        elif row["status"] in ("unreached", "matched"):
            raise ValueError(f"Missing comparison evidence for {row['id']}")
        results.append(row)
        counts[row["status"]] += 1
        categories.setdefault(row["category"], Counter())[row["status"]] += 1
    return dict(survey, results=results, counts=counts, categories=categories,
                matched_frames=matched_frames), notes


def unsupported_group(reason):
    if " child " in reason:
        return "child requests"
    if "conditional or capture descriptor" in reason:
        return "conditional or capture descriptors"
    if "capture in " in reason:
        return "special captures"
    if "invalid throw record" in reason:
        return "throw records"
    if "missing successful at-threshold control" in reason:
        return "missing successful meter controls"
    if "simultaneous strikes" in reason:
        return "simultaneous strikes"
    if "character callback" in reason:
        return "character callbacks"
    return "other unsupported steps"


def measured_summary(reports, gameplay=False):
    total, movement, stops = Counter(), Counter(), Counter()
    truncated, early = Counter(), Counter()
    builds = set()
    for report in reports:
        builds.add(report["simulator_sha256"])
        total.update(report["counts"])
        total.update({k: report[k] for k in ("cases", "checked", "matched_frames", "rollback_differences")})
        for result in report["results"]:
            if result["category"] == "movement":
                movement[result["status"]] += 1
                movement["cases"] += 1
                movement["checked"] += result["checked"]
            if result["status"] == "unsupported":
                stops[unsupported_group(result.get("reason") or "")] += 1
            # A first difference takes precedence over a later stop. A
            # missing meter control can have a full reference timeline.
            if (result["status"] in ("different", "unsupported")
                    and result.get("checked", 0) < result.get("frames", 0)):
                group = unsupported_group(result.get("reason") or "")
                truncated[group] += 1
                early[group] += int(result["status"] == "different")
    if not reports:
        return ["No complete reports are available yet."]
    versions = f"on `{next(iter(builds))[:8]}`" if len(builds) == 1 else "on the builds listed below"
    rate = f"{total['matched'] / total['cases']:.1%}" if total['cases'] else "unmeasured"
    lines = [
        f"The {len(reports)} measured fighters have **{total['matched']:,} matches out of {total['cases']:,}** {versions}. "
        f"The pass rate across all generated combat cases in these reports is **{rate}**. "
        f"The comparison checked {total['checked']:,} frames, including {total['matched_frames']:,} in matching cases. "
        f"The rollback replay differed in {total['rollback_differences']:,} cases.",
        "",
        f"Of the {total['cases'] - total['matched']:,} open cases, {total['different']:,} differed, "
        f"{total['unsupported']:,} were unsupported, {total['unreached']:,} missed the intended outcome "
        f"and {total['error']:,} had execution errors.",
    ]
    if gameplay:
        lines[-1] = (f"Of the {total['cases'] - total['matched']:,} open cases, "
                     f"{total['different']:,} differed, {total['unsupported']:,} have incomplete originals "
                     f"and {total['error']:,} had execution errors.")
    if gameplay and total["cases"] == total["matched"]:
        lines[-1] = "Every original trace reached its final input. There were no execution errors."
    if stops:
        groups = [f"{name} ({count:,})" for name, count in stops.most_common()]
        lines[-1] += " Unsupported cases include " + ", ".join(groups) + "."
    if movement["cases"] and gameplay:
        lines += ["", f"Movement alone matched {movement['matched']:,} of {movement['cases']:,} "
                  f"inputs across {movement['checked']:,} measured frames."]
    elif movement["cases"]:
        lines += ["", f"Movement alone covered {movement['cases']:,} inputs over {movement['checked']:,} frames. "
                  f"Of these, {movement['matched']:,} matched, {movement['different']:,} differed, "
                  f"{movement['unsupported']:,} hit unsupported steps, {movement['unreached']:,} missed the requested "
                  f"action and {movement['error']:,} had execution errors."]
    if truncated:
        lines += ["", "### Where the original replay stopped", "",
                  "This table includes streams that already differed before a later stop. "
                  "Full-length inputs missing a successful meter control are excluded. "
                  "These are subsets of the counts above.", "",
                  "| Stop | Incomplete traces | Already differed | Classified unsupported |",
                  "| --- | ---: | ---: | ---: |"]
        groups = ["child requests", "conditional or capture descriptors", "simultaneous strikes"]
        for group in groups + sorted(truncated.keys() - set(groups)):
            count = truncated[group]
            lines.append(f"| {group.capitalize()} | {count:,} | {early[group]:,} | {count-early[group]:,} |")
        count, failed = sum(truncated.values()), sum(early.values())
        lines.append(f"| Total | {count:,} | {failed:,} | {count-failed:,} |")
    return lines


def update(args):
    path = args.document
    lines = path.read_text(encoding="utf-8").splitlines()
    updated = set()
    pending = []
    notes = []
    reports = []
    for i, line in enumerate(lines):
        if not line.startswith("| "):
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        slug = "".join(c for c in parts[0].lower() if c.isalpha())
        if slug not in CHARACTERS:
            continue
        cases = list(map(json.loads, (args.inventory / f"{slug}.jsonl").read_bytes().splitlines()))
        if { (c["opponent"], c["player"], c["facing_right"]) for c in cases } != {
                (opponent, side, facing) for opponent in (slug, *VERIFIED_OPPONENTS)
                for side in (1, 2) for facing in (False, True)}:
            raise ValueError(f"Incomplete orientation inventory for {slug}")
        report = None
        for folder in args.reports:
            report = read_report(folder, slug, cases)
            if report:
                break
        if report:
            report, annotations = gameplay_report(report)
            notes.extend(annotations)
            reports.append(report)
            counts = Counter(report["counts"])
            parts[1:8] = ["Partial (combat survey complete)" if counts["matched"] == len(cases) else "Partial",
                          f"{len(cases):,}", f"{counts['matched']:,}",
                          f"{counts['different'] + counts['error']:,}",
                          f"{counts['unsupported'] + counts['unreached']:,}",
                          f"{report['checked']:,}", report["simulator_sha256"][:8]]
            pending.extend(open_cases(folder, report))
        elif parts[1] == "Inventory":
            parts[2] = f"{len(cases):,}"
            pending.append(dict(character=slug, status="pending", generated=len(cases)))
        else:
            raise ValueError(f"{slug}: supply the last full comparison folder")
        updated.add(slug)
        lines[i] = "| " + " | ".join(parts) + " |"
        print(lines[i].replace("—", "-"))
    if updated != set(CHARACTERS):
        raise ValueError("Missing roster entries")
    begin, end = "<!-- roster-summary -->", "<!-- /roster-summary -->"
    if begin in lines or end in lines:
        start = lines.index(begin)
        finish = lines.index(end, start+1)
        annotated = Counter(row["status"] for row in notes)
        lines[start+1:finish] = measured_summary(reports, gameplay=True) + [
            "", "### Survey notes", "",
            f"In {annotated['unreached']:,} inputs the original missed the requested action. "
            f"Another {annotated['unsupported']:,} lacked a successful meter control. "
            "All recorded frames and restored replays agree in these cases. "
            "The gameplay totals include them as matches. Their original grades and reasons "
            "are recorded separately in `build/roster-outcomes.json`. "
            "A frame difference always remains open, even if the requested action was missed."]
    temporary = path.with_suffix(".md.tmp")
    temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temporary.replace(path)
    args.queue.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.queue.with_suffix(".tmp")
    temporary.write_text(json.dumps(pending, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(args.queue)
    notes_path = args.queue.with_name("roster-outcomes.json")
    temporary = notes_path.with_suffix(".tmp")
    temporary.write_text(json.dumps(notes, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(notes_path)


def open_cases(folder, report):
    """Group only equivalent symptoms while retaining all underlying case IDs."""
    groups = {}
    for r in report["results"]:
        if r["status"] == "matched":
            continue
        failures = [r[k] for k in ("first", "rollback") if k in r]
        first = min(failures, key=lambda d: d["tick"]) if failures else {}
        tick = first.get("tick", r["checked"] if r["reason"] and not r.get("error") else None)
        reason = r.get("reason") or ("" if failures else r.get("outcome_error")) or ""
        fields = sorted(first.get("differences", {}))
        base = re.sub(r"[.][rl]$", "", re.sub(r"[.]p[12][.]", ".", r["id"]))
        signature = (base, tick, tuple(fields), reason, r["status"])
        if signature not in groups:
            groups[signature] = dict(character=report["character"], category=r["category"],
                                     status=r["status"], tick=tick, fields=fields, reason=reason,
                                     simulator=report["simulator_sha256"], cases=[],
                                     inputs=str(folder / report["character"] / "inputs.jsonl"))
        groups[signature]["cases"].append(r["id"])
    return sorted(groups.values(), key=lambda g: (g["status"] != "different", -len(g["cases"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--document", type=Path, default=ROOT / "CHARACTER_PARITY.md")
    parser.add_argument("--inventory", type=Path, default=ROOT / "build/roster-inventory")
    parser.add_argument("--queue", type=Path, default=ROOT / "build/roster-issues.json")
    parser.add_argument("reports", nargs="+", type=Path, help="Full report folders, most recent first")
    update(parser.parse_args())
