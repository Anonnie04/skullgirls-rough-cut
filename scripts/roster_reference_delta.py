"""Audit two roster reports using their cached originals. Never launch a new replay."""

import argparse
from collections import Counter, defaultdict
import importlib
import json
from pathlib import Path
import re

from roster_inventory import CHARACTERS, ROOT
from roster_status import read_report

runner = importlib.import_module("compare-roster")
CONTROL = "missing successful at-threshold control"
GRADES = ("matched", "different", "unsupported", "unreached", "error")


def reason_group(reason):
    value = re.sub(r"^tick \d+, ", "", reason or "")
    child = re.match(r"(\w+) child \d+ in move ", value)
    if child:
        return f"{child[1]} child"
    if value.startswith("conditional or capture descriptor"):
        return "Conditional or capture descriptor"
    if value.startswith("simultaneous strikes"):
        return "Simultaneous strikes"
    if value == CONTROL:
        return "Meter control"
    return value or "Complete original"


def prefix_change(before, after):
    """Compare every recorded field, including both absolute input sides."""
    for i, (a, b) in enumerate(zip(before, after)):
        if a != b:
            fields = [k for k in sorted(a.keys() | b.keys()) if k not in a or k not in b or a[k] != b[k]]
            return f"Original changed at tick {i} in {', '.join(fields)}"
    if len(after) < len(before):
        return f"Original truncated at tick {len(after)}"


def trade_timing(case, frames):
    impact = next((i for i, f in enumerate(frames) if f["hits"] or f["p2_hits"]), None)
    if not impact:
        raise ValueError("Missing mirror impact")
    recovery = []
    for side in ("", "p2_"):
        prior, current = frames[impact - 1], frames[impact]
        if (prior[side + "move"] != case["expected_move"] or current[side + "stop"] <= 0 or
                current[side + "life"] >= prior[side + "life"]):
            raise ValueError(f"Missing mirror attack, stop or damage at tick {impact}")
        for i, f in enumerate(frames):
            if (f[side + "hits"] != int(i >= impact) or f[side + "blocked"] or f[side + "holding"] or
                    i >= impact and f[side + "life"] != current[side + "life"]):
                raise ValueError(f"Unexpected mirror contact at tick {i}")
        idle = frames[0][side + "move"]
        tick = next((i for i in range(impact + 1, len(frames))
                     if frames[i][side + "move"] == idle and not frames[i][side + "stop"]), None)
        if tick is None:
            raise ValueError("No mirror recovery")
        recovery.append(tick)
    return impact, recovery


def original(cache, case, result, errors):
    """Recompute stop, move and outcome evidence from the bank named by this row."""
    bank = result["reference_bank"]
    if not re.fullmatch("[a-f0-9]{64}", bank):
        raise ValueError(f"Invalid bank for {case['id']}")
    frames, reason = runner.read_trace(cache / bank / (runner.key(case) + ".z"))
    if len(frames) != result["checked"] or not reason and len(frames) != len(case["frames"]):
        errors.append("Incorrect reference duration")
    tick = re.match(r"^tick (\d+), ", reason or "")
    if tick and int(tick[1]) != len(frames):
        errors.append(f"Stop at {tick[1]} after {len(frames)} frames")
    side = "" if case["player"] == 1 else "p2_"
    moves = sorted({f[side + "move"] for f in frames})
    if (moves != result["reference_moves"] or (case["expected_move"] in moves) != result["reference_reached"]
            or frames and any(frames[-1][side + k] != result[k] for k in ("hits", "blocked"))):
        errors.append("Inconsistent move or contact evidence")
    failure = None if reason else runner.outcome(case, frames)
    if failure != result.get("outcome_error"):
        errors.append("Inconsistent outcome evidence")
    first = result.get("first")
    if first:
        i = first["tick"]
        if not 0 <= i < len(frames) or frames[i] != first["original"]:
            errors.append(f"Incorrect original at divergence tick {i}")
        else:
            actual = first["recomp"]
            changes = {k: [v, actual[k]] for k, v in frames[i].items() if not runner.filia.equal(v, actual[k])}
            if not changes or changes != first["differences"]:
                errors.append(f"Incorrect divergent fields at tick {i}")
    grade = ("different" if first or result.get("rollback") else "unsupported" if reason
             else "unreached" if failure else "matched")
    if grade == "matched" and result.get("reason") == CONTROL:
        grade, reason = "unsupported", CONTROL
    if result["status"] != grade or result.get("reason") != reason:
        errors.append("Incorrect grade or reference stop")
    return frames


def load_pair(before, after, slug):
    source = (before / slug / "inputs.jsonl").read_bytes()
    if source != (after / slug / "inputs.jsonl").read_bytes():
        raise ValueError(f"{slug} input streams differ")
    cases = list(map(json.loads, source.splitlines()))
    runner.validate(cases)
    reports = []
    for folder in (before, after):
        report = read_report(folder, slug, cases)
        if not report or report["reference_key"] != runner.key(report["reference_hashes"]):
            raise ValueError(f"{slug} has a missing report or incorrect reference digest in {folder}")
        controls = [dict(row) for row in report["results"]]
        for row in controls:
            if row.get("reason") == CONTROL:
                row.update(status="matched", reason=None)
        runner.check_controls(cases, controls)
        if controls != report["results"]:
            raise ValueError(f"{slug} has stale meter control grades in {folder}")
        reports.append(report)
    return cases, *reports


def summary(report):
    counts = Counter(report["counts"])
    counts.update({k: report[k] for k in ("cases", "checked", "matched_frames", "rollback_differences")})
    return counts


class Audit:
    def __init__(self):
        self.totals = [Counter(), Counter()]
        self.fighters = {}
        self.changed = Counter()
        self.transitions = Counter()
        self.groups = defaultdict(Counter)
        self.exposed = defaultdict(list)
        self.impacts, self.recovery = [], []
        self.errors = []
        self.binaries = set()

    def examine(self, case, old, new, caches):
        a, b = old["status"], new["status"]
        self.transitions[a, b] += 1
        if old == new:
            return
        errors = []
        if a == "matched" and b != "matched":
            errors.append(f"Lost match, now {b}")
        if new.get("rollback") or b == "error":
            errors.append("Rollback or execution error")
        before = original(caches[0], case, old, errors)
        after = original(caches[1], case, new, errors)
        change = prefix_change(before, after)
        if change:
            errors.append(change)
        else:
            self.changed["identical"] += 1
            self.changed["prefix"] += len(before)
        self.changed["deltas"] += 1
        self.changed["banks"] += old["reference_bank"] != new["reference_bank"]
        self.changed["longer"] += len(after) > len(before)
        self.changed["ticks"] += len(after) - len(before)
        self.changed["complete"] += len(after) == len(case["frames"]) and new.get("reason") in (None, CONTROL)
        reason = reason_group(old.get("reason"))
        group = self.groups[reason]
        group["rows"] += 1
        group["ticks"] += len(after) - len(before)
        group[b] += 1
        if old.get("first") != new.get("first"):
            first = new.get("first")
            if old.get("first") or not first or first["tick"] < len(before):
                errors.append("First discrepancy changed within existing evidence")
            else:
                self.exposed[case["character"]].append((first["tick"], case["id"], first["differences"]))
        if case["intent"] == "trade" and not new.get("reason"):
            try:
                tick, recoveries = trade_timing(case, after)
                self.impacts.append(tick)
                self.recovery.extend(recoveries)
            except ValueError as error:
                errors.append(str(error))
        if errors:
            self.errors.append((case["id"], a, b, ", ".join(dict.fromkeys(errors))))

    def fighter(self, before, after, slug, caches):
        cases, prior, current = load_pair(before, after, slug)
        for aggregate, report in zip(self.totals, (prior, current), strict=True):
            aggregate.update(summary(report))
            self.binaries.add(report["simulator_sha256"])
        if len(self.binaries) != 1:
            raise ValueError("A reference-only audit requires the same Windows trace in both runs")
        for key in ("SkullGirls.exe", "characters-foits.gfs", "skullgirls-foit-dump.exe"):
            if prior["reference_hashes"].get(key) != current["reference_hashes"].get(key):
                raise ValueError(f"{slug} changed original input {key}")
        old_count = self.changed["deltas"]
        retained_before = self.transitions["matched", "matched"]
        for c, a, b in zip(cases, prior["results"], current["results"], strict=True):
            self.examine(c, a, b, caches)
        previous, latest = summary(prior), summary(current)
        lost = previous["matched"] - (self.transitions["matched", "matched"] - retained_before)
        self.fighters[slug] = (self.changed["deltas"] - old_count, previous["matched"],
                               latest["matched"], lost, latest["checked"] - previous["checked"])

    def render(self, before, after):
        prior, latest = self.totals
        losses = prior["matched"] - self.transitions["matched", "matched"]
        gains = latest["matched"] - self.transitions["matched", "matched"]
        d = self.changed
        exposed = sum(map(len, self.exposed.values()))
        scope = f"all {len(self.fighters)} fighters" if len(self.fighters) != 1 else next(iter(self.fighters))
        exposure = (f"Longer original traces exposed {exposed:,} new differences at or beyond the prior stop. "
                    "Those cases remain open." if exposed else
                    "No new first differences appeared at or beyond the prior stop.")
        lines = [
            "# Original reference extensions", "",
            f"Compared `{display(before)}` and `{display(after)}` on Windows trace "
            f"`{next(iter(self.binaries))}`. The input logs are byte-identical for {scope}.", "",
            f"**{gains:,} additional matches and {losses:,} lost matches.** "
            f"Of the prior matches, {self.transitions['matched', 'matched']:,} stayed matched. {exposure}", "",
            "| Run | Cases | Matched | Different | Unsupported | Unreached | Errors | Checked frames | Frames in matches | Rollback differences |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for label, totals in zip(("Before", "After"), self.totals, strict=True):
            fields = ("cases", *GRADES, "checked", "matched_frames", "rollback_differences")
            lines.append(f"| {label} | " + " | ".join(f"{totals[k]:,}" for k in fields) + " |")
        lines += [
            "", "## Original observations", "",
            f"{d['deltas']:,} result records changed, including {d['banks']:,} with new reference keys. "
            "For every changed record the audit decompresses both original traces and compares every previously "
            "measured field on both players. It checks zero-based tick order, stop boundaries, the requested move "
            "and contact outcome, and the first reported difference against the recorded original.", "",
            f"{d['identical']:,} changed records preserved their entire original prefix "
            f"({d['prefix']:,} earlier frames). {d['longer']:,} reached later ticks. "
            f"The net change was {d['ticks']:+,} checked frames. "
            f"{d['complete']:,} changed records have complete original timelines. "
            "A complete timeline can still miss its intended action or differ from the Windows trace.",
        ]
        if self.impacts:
            lines += ["", f"In each of the {len(self.impacts):,} complete mirror trades, both attacks dealt "
                      f"unblocked damage on the same tick. Impacts fell between ticks {min(self.impacts)} and {max(self.impacts)}. "
                      f"The fighters returned to their starting move between ticks {min(self.recovery)} and "
                      f"{max(self.recovery)}. See [the contact-order checks](roster-simultaneous.md)."]
        lines += ["", "## Status changes", "",
                  "| Before | After | Cases |", "| --- | --- | ---: |"]
        for (a, b), count in sorted(self.transitions.items()):
            lines.append(f"| {a} | {b} | {count:,} |")
        if self.groups:
            lines += ["", "## Changed records by earlier stop", "",
                      "The last five columns give the new grades. A reference that stops again stays incomplete. "
                      "A disagreement in an observed prefix still counts as a difference.", "",
                      "| Earlier stop | Changed | Added frames | Matched | Different | Unsupported | Unreached | Errors |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
            for label, counts in sorted(self.groups.items()):
                values = (counts[k] for k in ("rows", "ticks", *GRADES))
                lines.append(f"| {escape(label)} | " + " | ".join(f"{v:,}" for v in values) + " |")
        lines += ["", "## By fighter", "",
                  "| Fighter | Changed records | Before matches | After matches | Lost matches | Added frames |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"]
        for slug, values in self.fighters.items():
            lines.append(f"| {slug} | " + " | ".join(f"{v:,}" for v in values) + " |")
        if self.exposed:
            lines += ["", "## Newly observed differences", "",
                      "Each example is the earliest new difference for that fighter. Values run from original to host.", "",
                      "| Fighter | Cases | Tick | Reproduction ID | Example fields |", "| --- | ---: | ---: | --- | --- |"]
            for slug, entries in self.exposed.items():
                tick, ident, diffs = min(entries)
                detail = ", ".join(f"`{k}` {a} → {b}" for k, (a, b) in sorted(diffs.items())[:3])
                lines.append(f"| {slug} | {len(entries):,} | {tick} | `{ident}` | {detail} |")
        lines += ["", "## Audit checks", ""]
        if self.errors:
            lines += [f"{len(self.errors):,} records failed checks.", "",
                      "| Reproduction ID | Before | After | Problem |", "| --- | --- | --- | --- |"]
            for ident, a, b, error in self.errors:
                lines.append(f"| `{ident}` | {a} | {b} | {escape(error)} |")
        else:
            lines.append("No changed record failed the prefix, timing, grade or retained-match checks.")
        lines += ["", "The audit uses the two saved reports and their local original banks. It does not replay "
                  "the host or establish equality for unobserved child states, rendering or other matchups.", ""]
        return "\n".join(lines)


def escape(text):
    return text.replace("|", " / ").replace("\n", " ")


def display(path):
    absolute = path.resolve()
    return (absolute.relative_to(ROOT) if absolute.is_relative_to(ROOT) else absolute).as_posix()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--after-cache", type=Path, help="Separate cache for the extended reports")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    args = parser.parse_args()
    audit = Audit()
    for slug in dict.fromkeys(args.character or CHARACTERS):
        audit.fighter(args.before, args.after, slug, (args.cache, args.after_cache or args.cache))
    text = audit.render(args.before, args.after)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text.splitlines()[4])
    print(dict(audit.changed), len(audit.errors), "audit failures")
    current = audit.totals[1]
    return int(bool(audit.errors or current["rollback_differences"] or current["error"]))


if __name__ == "__main__":
    raise SystemExit(main())
