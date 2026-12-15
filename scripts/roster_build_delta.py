"""Separate host changes from new original evidence in two offline roster reports."""

import argparse
from collections import Counter
from pathlib import Path

from roster_inventory import CHARACTERS, ROOT
from roster_reference_delta import (CONTROL, GRADES, display, escape, load_pair, original,
                                    prefix_change, reason_group, summary, trade_timing)

TOTAL_CASES = 19544


def first_change(old, new):
    """Classify the first observed mismatch relative to the old measured interval."""
    a, b = old.get("first"), new.get("first")
    if a is None and b is None:
        return None
    if b is None:
        return "Cleared" if new["status"] == "matched" else "Cleared, still open"
    if a is None:
        return "New within prior frames" if b["tick"] < old["checked"] else "New beyond prior stop"
    if b["tick"] < a["tick"]:
        return "Earlier"
    if b["tick"] > a["tick"]:
        return "Later" if b["tick"] < old["checked"] else "Later beyond prior stop"
    if set(a["differences"]) != set(b["differences"]):
        return "Same tick, fields changed"
    if a["differences"] != b["differences"]:
        return "Same tick, values changed"
    return "Unchanged"


def gain(old, new):
    if old["status"] == "matched" or new["status"] != "matched":
        return None
    if old.get("reason") == CONTROL:
        return "Control"
    if new["checked"] > old["checked"]:
        return "Both" if old.get("first") else "Longer original"
    if old.get("first"):
        return "Host"
    return "Unclassified"


def first_text(row):
    first = row.get("first")
    if not first:
        return "—"
    fields = sorted(first["differences"])
    values = ", ".join(f"`{k}` {first['differences'][k][1]}" for k in fields)
    return f"{first['tick']} · {values}"


class BuildDelta:
    def __init__(self):
        self.totals = [Counter(), Counter()]
        self.hosts = [set(), set()]
        self.comparators = [set(), set()]
        self.fighters = {}
        self.changes = Counter()
        self.first = Counter()
        self.transitions = Counter()
        self.stops = Counter()
        self.details = []
        self.issues = []

    def examine(self, case, old, new, caches, stats):
        a, b = old["status"], new["status"]
        self.transitions[a, b] += 1
        if a == b == "matched":
            stats["retained"] += 1
        change = first_change(old, new)
        if change:
            self.first[change] += 1
        if old == new and b != "error" and not new.get("rollback"):
            return

        issues = []
        before = original(caches[0], case, old, issues)
        after = original(caches[1], case, new, issues)
        changed_bank = old["reference_bank"] != new["reference_bank"]
        issue = prefix_change(before, after)
        if changed_bank:
            stats["banks"] += 1
            stats["old_prefix"] += len(before)
            if not issue:
                stats["verified"] += 1
                stats["verified_frames"] += len(before)
            if new["intent"] == "trade" and not new.get("reason"):
                for frames in (before, after):
                    if len(frames) == len(case["frames"]):
                        try:
                            trade_timing(case, frames)
                        except ValueError as exc:
                            issues.append(str(exc))
        if issue:
            issues.append(issue)
        if len(after) > len(before):
            stats["longer"] += 1
            stats["extra"] += len(after) - len(before)
            self.stops[reason_group(old.get("reason")), a, b] += 1
        if old.get("rollback") or new.get("rollback"):
            issues.append("Rollback difference")
        if "error" in (a, b):
            issues.append("Execution error")
        if a == "matched" and b != "matched":
            stats["lost"] += 1
            issues.append("Lost match")
        credit = gain(old, new)
        if credit:
            stats[credit] += 1
            if credit == "Unclassified":
                issues.append("Gain without an earlier host difference, longer trace or meter control")
        if change in ("Earlier", "New within prior frames"):
            issues.append("Earlier host mismatch" if change == "Earlier" else "Mismatch on previously equal frames")
        if change in ("New within prior frames", "New beyond prior stop"):
            stats[change] += 1
        if change and change != "Unchanged":
            self.details.append((case["id"], a, b, change, first_text(old), first_text(new)))
        if issues:
            self.issues.append((case["id"], a, b, ", ".join(dict.fromkeys(issues))))

    def add(self, before, after, slug, caches):
        cases, prior, current = load_pair(before, after, slug)
        for index, report in enumerate((prior, current)):
            self.totals[index].update(summary(report))
            self.hosts[index].add(report["simulator_sha256"])
            self.comparators[index].add(report["comparator_sha256"])
        for key in ("SkullGirls.exe", "characters-foits.gfs", "skullgirls-foit-dump.exe"):
            if key not in prior["reference_hashes"] or prior["reference_hashes"][key] != current["reference_hashes"].get(key):
                raise ValueError(f"{slug} original or exporter changed for {key}")
        stats = self.fighters[slug] = Counter()
        for case, old, new in zip(cases, prior["results"], current["results"], strict=True):
            self.examine(case, old, new, caches, stats)
        stats["before"] = prior["counts"].get("matched", 0)
        stats["after"] = current["counts"].get("matched", 0)
        self.changes.update(stats)

    def validate(self):
        for hashes in (*self.hosts, *self.comparators):
            if len(hashes) != 1:
                raise ValueError("Each report set must have a single host and comparator hash")
        a, b = self.totals
        if len(self.fighters) == len(CHARACTERS) and a["cases"] != TOTAL_CASES:
            raise ValueError(f"Expected the full {TOTAL_CASES:,} case inventory")
        d = self.changes
        gains = sum(d[k] for k in ("Host", "Longer original", "Both", "Control", "Unclassified"))
        if (a["cases"] != b["cases"] or a["cases"] != sum(self.transitions.values()) or
                a["matched"] != d["retained"] + d["lost"] or b["matched"] != d["retained"] + gains):
            raise ValueError("Inconsistent status accounting")

    def render(self, before, after):
        self.validate()
        a, b = self.totals
        d = self.changes
        scope = (f"all {len(CHARACTERS)} fighters" if len(self.fighters) == len(CHARACTERS)
                 else "a subset of fighters (" + ", ".join(self.fighters) + ")")
        lines = [
            "# Windows gameplay and reference changes", "",
            f"The two reports use byte-identical input logs for {scope}, covering {a['cases']:,} cases. "
            f"**{d['retained']:,} matches were retained, {b['matched'] - d['retained']:,} were gained "
            f"and {d['lost']:,} were lost.**", "",
            "| Run | Cases | Matched | Different | Unsupported | Unreached | Errors | Checked frames | Frames in matches | Rollback differences |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for label, totals in (("Before", a), ("After", b)):
            keys = ("cases", *GRADES, "checked", "matched_frames", "rollback_differences")
            lines.append(f"| {label} | " + " | ".join(f"{totals[k]:,}" for k in keys) + " |")
        lines += ["", "## Sources", ""]
        for i, folder in enumerate((before, after)):
            lines.append(f"- `{display(folder)}` used Windows trace `{next(iter(self.hosts[i]))}` "
                         f"and comparator `{next(iter(self.comparators[i]))}`.")
        lines += [
            "", "## Where the gains came from", "",
            "| Evidence for a newly matching case | Cases |", "| --- | ---: |",
            f"| Host now matches an already complete original | {d['Host']:,} |",
            f"| Original continued past a previously matching prefix | {d['Longer original']:,} |",
            f"| Host fixed a prior difference and the original continued | {d['Both']:,} |",
            f"| Previously missing meter control now passes | {d['Control']:,} |",
            f"| Unclassified gain | {d['Unclassified']:,} |",
            "",
            "Each newly matching input appears in one row. Multiple inputs can exercise the same fix. "
            "A host change is credited only when the older report already showed a discrepancy. "
            "On previously unmeasured ticks the two reports cannot tell whether the older host would have matched.",
            "", "## Original replay checks", "",
            f"{d['banks']:,} cases changed reference banks. The audit read both cached original traces for each "
            f"of those inputs. {d['verified']:,} preserved all earlier observations, covering "
            f"{d['verified_frames']:,} of {d['old_prefix']:,} prior frames. "
            f"{d['longer']:,} original traces continued past the old stop and added {d['extra']:,} observations.",
            "",
            "The audit checks the recorded fields on both fighters, the original stop tick, the requested move and "
            "contact outcome, and the first reported mismatch on changed rows. It also checks the paired meter controls. "
            "Counts describe the saved comparisons. This audit runs neither the original nor the Windows host.",
        ]
        if self.stops:
            lines += ["", "### Longer original traces", "",
                      "| Earlier stop | Before | After | Cases |", "| --- | --- | --- | ---: |"]
            for (reason, old, new), n in sorted(self.stops.items()):
                lines.append(f"| {escape(reason)} | {old} | {new} | {n:,} |")
        lines += [
            "", "## Changes by fighter", "",
            "| Fighter | Before matches | After matches | Host gains | Longer original | Both | Control | Lost | New within prior frames | New beyond prior stop |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for slug, counts in self.fighters.items():
            keys = ("before", "after", "Host", "Longer original", "Both", "Control", "lost",
                    "New within prior frames", "New beyond prior stop")
            lines.append(f"| {slug} | " + " | ".join(f"{counts[k]:,}" for k in keys) + " |")
        lines += ["", "## Status transitions", "",
                  "| Before | After | Cases |", "| --- | --- | ---: |"]
        for (old, new), n in sorted(self.transitions.items()):
            lines.append(f"| {old} | {new} | {n:,} |")
        lines += [
            "", "## First differences", "",
            f"{d['New within prior frames']:,} cases first diverged on previously matching frames. "
            f"{d['New beyond prior stop']:,} first diverged only where the new reference could continue. "
            "The latter are newly visible problems. Earlier and later refer to cases that differed in both runs. "
            "A cleared difference can still leave an unsupported or unreached case open.", "",
            "| Change to first difference | Cases |", "| --- | ---: |",
        ]
        for label, count in sorted(self.first.items()):
            lines.append(f"| {label} | {count:,} |")
        lines += ["", "## Regression and evidence checks", ""]
        if self.issues:
            lines += [f"{len(self.issues):,} cases need review.", "",
                      "| Reproduction ID | Before | After | Finding |", "| --- | --- | --- | --- |"]
            for ident, prev, now, issue in self.issues:
                lines.append(f"| `{ident}` | {prev} | {now} | {escape(issue)} |")
        else:
            lines.append("No lost match, earlier divergence, new mismatch on previously matching frames, "
                         "rollback error or inconsistent original evidence was found.")
        if self.details:
            lines += [
                "", "<details>", f"<summary>Changed first differences by input ({len(self.details):,})</summary>", "",
                "Ticks are zero-based. Each cell lists the first tick and the differing Windows values. "
                "A dash means no frame discrepancy was recorded in that run. The final status still determines credit.",
                "", "| Reproduction ID | Change | Status | Earlier host | Later host |",
                "| --- | --- | --- | --- | --- |",
            ]
            for ident, old, new, label, left, right in self.details:
                lines.append(f"| `{ident}` | {label} | {old} → {new} | {left} | {right} |")
            lines += ["", "</details>"]
        return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--after-cache", type=Path)
    parser.add_argument("--character", choices=CHARACTERS, action="append", help="Limit an offline smoke check")
    args = parser.parse_args()
    audit = BuildDelta()
    for slug in dict.fromkeys(args.character or CHARACTERS):
        audit.add(args.before, args.after, slug, (args.cache, args.after_cache or args.cache))
        print(slug, dict(audit.fighters[slug]), flush=True)
    text = audit.render(args.before, args.after)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text.splitlines()[2])
    print("First differences", dict(audit.first), "issues", len(audit.issues))
    return int(bool(audit.issues))


if __name__ == "__main__":
    raise SystemExit(main())
