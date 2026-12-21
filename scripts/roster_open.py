"""Produce the reproducible first-difference index for one full roster run."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from roster_inventory import CHARACTERS, ROOT
from roster_status import gameplay_report, read_report


def failure(result):
    errors = [result[key] for key in ("first", "rollback") if key in result]
    if not errors:
        return None, {}
    first = min(errors, key=lambda error: error["tick"])
    return first["tick"], first["differences"]


def relative(field, player):
    p2 = field.startswith("p2_")
    tested = p2 == (player == 2)
    return ("actor." if tested else "other.") + field.removeprefix("p2_")


def symptom(result):
    tick, fields = failure(result)
    if fields:
        # The same move can diverge at different times against different
        # opponents. Keep the opponent and the first tick in the group.
        action = re.sub(r"[.][rl]$", "", re.sub(r"[.]p[12][.]", ".", result["id"]))
        return (action, tick, tuple(sorted(relative(k, result["player"]) for k in fields)))
    return (result.get("reason") or result.get("outcome_error") or "execution error",)


def sample(result):
    tick, fields = failure(result)
    if tick is None:
        return str(symptom(result)[0]).replace("|", " / ").replace("\n", " ")[:160]
    text = []
    for key in ("move", "pose", "stop", "life", "x", "y", "vx", "vy", "record", "ticks_left",
                "facing", "active", "eligible", "damage", "hits", "blocked"):
        for field in (key, "p2_" + key):
            if field in fields:
                a, b = fields[field]
                text.append(f"`{field}` {a} → {b}")
    if not text:
        text = [f"`{k}` {a} → {b}" for k, (a, b) in sorted(fields.items())]
    return f"Tick {tick}, " + ", ".join(text[:2])


def rows(report):
    entries = report["results"]
    for status in ("different", "error", "unsupported", "unreached"):
        groups = defaultdict(list)
        for entry in entries:
            if entry["status"] == status:
                groups[symptom(entry)].append(entry)
        if not groups:
            continue
        limits = 3 if status == "different" else 1
        ranked = sorted(groups.values(), key=lambda g: (-len(g), g[0]["id"]))
        for group in ranked[:limits]:
            case = group[0]
            yield f"| {status} | {len(group)} | `{case['id']}` | {sample(case)} |"


def command_path(path):
    path = path.resolve()
    if path.is_relative_to(ROOT):
        path = path.relative_to(ROOT)
    return "'" + path.as_posix().replace("'", "''") + "'"


def render(inventory, reports, build):
    total = Counter()
    sections = []
    examples = {}
    observer = build / ("filia-trace.exe" if sys.platform == "win32" else "filia-trace")
    binary = hashlib.sha256(observer.read_bytes()).hexdigest()
    for slug in CHARACTERS:
        inputs = list(map(json.loads, (inventory / (slug + ".jsonl")).read_bytes().splitlines()))
        report = read_report(reports, slug, inputs)
        if not report:
            raise ValueError(f"Missing final report for {slug}")
        if binary != report["simulator_sha256"]:
            raise ValueError(f"Select the recorded build for {slug} or rerun the comparison")
        report, annotations = gameplay_report(report)
        total["notes"] += len(annotations)
        total.update(report["counts"])
        total.update({k: report[k] for k in ("checked", "cases", "matched_frames", "rollback_differences")})
        counts = Counter(report["counts"])
        sections += [f"## {slug}", "",
                     f"{counts['matched']:,}/{report['cases']:,} matched. "
                     f"{counts['different']:,} differed, {counts['error']:,} had errors, "
                     f"{counts['unsupported']:,} have incomplete original traces.", ""]
        if counts["matched"] != report["cases"]:
            for result in report["results"]:
                if result["status"] != "matched":
                    examples.setdefault(result["status"], result["id"])
            sections += ["| Status | Cases in group | Reproduction ID | Original → build or reason |",
                         "| --- | ---: | --- | --- |", *rows(report), ""]
    example = next((examples[status] for status in ("different", "error", "unsupported", "unreached")
                    if status in examples), None)
    header = [
        "# First differences and missing coverage", "",
        f"Windows trace SHA-256 `{binary}`. The [roster ledger](../CHARACTER_PARITY.md) records acceptance status.",
        "", f"The comparison checked {total['checked']:,} frames. "
        f"{total['matched_frames']:,} belong to the {total['matched']:,} matching streams out of {total['cases']:,}. "
        f"{total['different']:,} differed, {total['unsupported']:,} were unsupported, "
        f"{total['error']:,} had execution errors. "
        f"The rollback replay differed in {total['rollback_differences']:,} streams.",
        "", f"Excluded {total['notes']:,} survey notes from the work queue. These full traces match. "
        "See `build/roster-outcomes.json` for the original action and meter annotations."]
    if not example:
        if total["cases"] != total["matched"]:
            raise ValueError("Open cases missing from the index")
        return "\n".join([*header, "", "The combat replay queue is empty.", "", *sections])
    return "\n".join([*header,
        "", "Each section lists up to three groups of differences and one example for each other open status. "
        "Differences are grouped by action, opponent, tick and changed fields across both slots and facings. "
        "The displayed values come from the named case. Repeated symptoms can have different causes. "
        "An unsupported reason can span several actions. The full queue in `build/roster-issues.json` preserves every ID.",
        "", "To replay one example, substitute its character and ID in the command below. The input log uses zero-based ticks. "
        "An at-threshold control is included automatically when the case specifies one.",
        "", "```powershell",
        "$id = '" + example + "'",
        "$name = $id.Split('.')[0]",
        f"$cases = Join-Path {command_path(reports)} \"$name/inputs.jsonl\"",
        f"python -B scripts/roster_native.py --fast --build {command_path(build)} --cases $cases --filter ('^' + [regex]::Escape($id) + '$') --out build/roster-focus",
        "```", "", *sections])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=ROOT / "build/agent-coverage/extended")
    parser.add_argument("--reports", type=Path, default=ROOT / "build/roster-full53")
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w53")
    parser.add_argument("--out", type=Path, default=ROOT / "docs/roster-open.md")
    args = parser.parse_args()
    content = render(args.inventory, args.reports, args.build)
    args.out.write_text(content, encoding="utf-8")
    print(content.splitlines()[4])


if __name__ == "__main__":
    main()
