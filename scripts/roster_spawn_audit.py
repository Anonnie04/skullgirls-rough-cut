"""Audit W24's interrupted child requests from saved reports and compressed originals only."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from roster_inventory import CHARACTERS, ROOT
from roster_reference_delta import CONTROL, display, escape, original, prefix_change, runner
from roster_status import read_report


HOST = "643de77a7434cc7a0b10fe5b7f7e2f809969811d8359403f343947974d14fc70"
SOURCES = {
    "SkullGirls.exe": "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509",
    "skullgirls-foit-dump.exe": "f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d",
    "characters-foits.gfs": "2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20",
}
# Digest of sorted (ID, input digest, stop reason, status, checked ticks).
# This pins the baseline cohort, never a required result for the new run.
BASELINE = "829c4fe7c030fb6f2bdb8c41e55953b187ffaf46189ec1d54cab34018b0a1771"
FLOW = ("Complete", "Later child", "Later other", "Same stop", "Changed stop", "Invalid")


def request(slug, reason):
    """The original has distinct entry points for ordinary, contact and nested requests."""
    text = re.sub(r"^tick \d+, ", "", reason or "")
    match = re.fullmatch(r"(\w+) (post-contact )?child (\d+) in move \d+", text)
    if match:
        if match[1] != slug:
            raise ValueError(f"{slug} has a foreign child request {text}")
        return int(match[3]), "post-contact" if match[2] else "direct"
    if text == "live tear contact requires child 66" and slug == "parasoul":
        return 66, "tear contact"
    if text == "nested item child 39" and slug == "peacock":
        return 39, "nested item"
    # A later manager can expose a different child's request. A reason
    # such as "child allocation bound" has no independently identified child.
    other = re.search(r"\bchild (\d+)\b", text)
    if other:
        return int(other[1]), "other child"
    return None


def check_pin(report, host):
    if report["simulator_sha256"] != host:
        raise ValueError("Expected the pinned Windows trace")
    source = report["reference_hashes"]
    if any(source.get(k) != v for k, v in SOURCES.items()) or runner.key(source) != report["reference_key"]:
        raise ValueError("Unexpected original input hashes or inconsistent reference key")
    if not re.fullmatch("[0-9a-f]{64}", report["comparator_sha256"]):
        raise ValueError("Invalid comparator digest")


def load(folder, slug, host=None):
    cases = list(map(json.loads, (folder / slug / "inputs.jsonl").read_bytes().splitlines()))
    runner.validate(cases)
    report = read_report(folder, slug, cases)
    if not report:
        raise ValueError(f"Missing report for {slug} in {folder}")
    check_pin(report, host or report["simulator_sha256"])
    controls = [dict(row) for row in report["results"]]
    for result in controls:
        if result.get("reason") == CONTROL:
            result.update(status="matched", reason=None)
    runner.check_controls(cases, controls)
    if controls != report["results"]:
        raise ValueError(f"Inconsistent meter controls for {slug} in {folder}")
    return report, {c["id"]: (c, r) for c, r in zip(cases, report["results"], strict=True)}


def progress(slug, old, new, earlier, later):
    """A second stop on the same tick is not an additional observed frame."""
    if prefix_change(earlier, later):
        return "Invalid"
    if not new.get("reason") or new["reason"] == CONTROL:
        return "Complete" if len(later) == new["frames"] else "Invalid"
    if len(later) == len(earlier):
        return "Same stop" if new["reason"] == old["reason"] else "Changed stop"
    return "Later child" if request(slug, new["reason"]) else "Later other"


def compare(slug, old, new, earlier, later, problems):
    problem = prefix_change(earlier, later)
    if problem:
        problems.append(problem)
    if new["status"] == "error" or old.get("rollback") or new.get("rollback"):
        problems.append("Execution or rollback error")
    if old.get("first") and old["first"] != new.get("first"):
        problems.append("First discrepancy changed on the frozen host")
    if new.get("first") and not old.get("first") and new["first"]["tick"] < len(earlier):
        problems.append("New mismatch inside the previously matching prefix")
    if old["status"] == "different" and new["status"] != "different":
        problems.append("Previously observed mismatch disappeared")
    flow = progress(slug, old, new, earlier, later)
    if flow == "Invalid" and not problem:
        problems.append("Truncated original marked complete")
    if flow != "Complete" and new["status"] in ("matched", "unreached"):
        problems.append("Incomplete reference graded as a full timeline")
    return "Invalid" if problems else flow


def label(key):
    return f"{key[0]} ({key[1]})"


def cohort(case, row):
    return case["id"], runner.key(case), row["reason"], row["status"], row["checked"]


def describe(folder):
    rows, hosts = [], set()
    for slug in CHARACTERS:
        report, source = load(folder, slug)
        hosts.add(report["simulator_sha256"])
        rows.extend(cohort(c, r) for c, r in source.values() if request(slug, r.get("reason")))
    if len(hosts) != 1 or not rows:
        raise ValueError("Expected one host and nonempty child coverage")
    print(f"{len(rows):,} child stops")
    print(f"--host-sha256 {hosts.pop()} --baseline-sha256 {runner.key(sorted(rows))}")


def comparator():
    paths = (Path(runner.__file__), Path(runner.filia.__file__), ROOT / "scripts/filia_inventory.py")
    return runner.key({path.name: runner.filia.digest(path) for path in paths})


def freshness(report, sources, checker):
    issues = []
    if report["comparator_sha256"] != checker:
        issues.append("Stale comparator digest")
    before = report["reference_hashes"]
    changed = sorted(k for k in before.keys() | sources.keys() if before.get(k) != sources.get(k))
    if changed:
        issues.append("Stale native dependencies " + ", ".join(changed))
    return issues


def selected_bank(case, report, cache):
    return runner.trace_path(case, report["reference_hashes"], cache, False).parent.name


class SpawnAudit:
    def __init__(self, host=HOST, baseline=BASELINE):
        self.host, self.baseline = host, baseline
        self.stats = Counter()
        self.fighters = defaultdict(Counter)
        self.groups = defaultdict(Counter)
        self.next_stops = Counter()
        self.transitions = Counter()
        self.errors = []
        self.inputs = []
        self.comparators = (set(), set())
        self.bank_pairs = set()

    def add(self, before, after, slug, caches, build):
        previous, old_cases = load(before, slug, self.host)
        if not any(request(slug, r.get("reason")) for _, r in old_cases.values()):
            return
        current, new_cases = load(after, slug, self.host)
        args = argparse.Namespace(exe=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe",
                                  data=ROOT / "runtime/data02", modules=ROOT / "output/native-compare-deps",
                                  fast=current["fast"])
        sources = runner.dependencies(args, build / ("skullgirls-foit-dump" + runner.EXT), slug)
        stale = freshness(current, sources, comparator())
        self.errors.extend((slug, issue) for issue in stale)
        for fingerprints, report in zip(self.comparators, (previous, current), strict=True):
            fingerprints.add(report["comparator_sha256"])
        for ident, (case, old) in old_cases.items():
            stop = request(slug, old.get("reason"))
            if not stop:
                continue
            if old["status"] not in ("unsupported", "different"):
                raise ValueError(f"Unexpected baseline status for {ident}")
            if ident not in new_cases or new_cases[ident][0] != case:
                raise ValueError(f"Missing or changed input {ident}")
            self.inputs.append(cohort(case, old))
            new = new_cases[ident][1]
            self.bank_pairs.add((old["reference_bank"], new["reference_bank"]))
            problems = []
            if not stale and selected_bank(case, current, caches[1]) != new["reference_bank"]:
                problems.append("Stale original bank selection")
            earlier = original(caches[0], case, old, problems)
            later = original(caches[1], case, new, problems)
            flow = compare(slug, old, new, earlier, later, problems)
            if problems:
                self.errors.append((ident, ", ".join(dict.fromkeys(problems))))
            grade = new["status"]
            new_stop = request(slug, new.get("reason"))
            extra = len(later) - len(earlier)
            self.transitions[old["status"], grade] += 1
            if flow in ("Later child", "Later other", "Changed stop"):
                boundary = label(new_stop) if new_stop else re.sub(r"^tick \d+, ", "", new["reason"])
                self.next_stops[slug, label(stop), flow, boundary] += 1
            sample = Counter(cases=1, before=len(earlier), after=len(later), extra=extra,
                             verified=int(not prefix_change(earlier, later)), measured=int(extra > 0),
                             new_bank=int(old["reference_bank"] != new["reference_bank"]),
                             earlier_mismatch=int(old["status"] == "different"),
                             exposed=int(old["status"] != "different" and grade == "different"),
                             still_child=int(bool(new_stop)),
                             matched_frames=len(later) if grade == "matched" else 0)
            sample[flow] += 1
            sample[grade] += 1
            self.stats.update(sample)
            self.fighters[slug].update(sample)
            self.groups[slug, stop].update(sample)

    def validate(self):
        if any(len(digests) != 1 for digests in self.comparators):
            raise ValueError("The reports in one run used different comparison scripts")
        if not self.inputs or runner.key(sorted(self.inputs)) != self.baseline:
            raise ValueError("The original child cohort differs from the baseline pin")
        stats = self.stats
        if sum(stats[k] for k in FLOW) != stats["cases"] or stats["cases"] != len(self.inputs):
            raise ValueError("Inconsistent case accounting")

    def render(self, before, after):
        self.validate()
        s = self.stats
        lines = [
            "# Child requests in the paired original replay", "",
            f"Compared `{display(before)}` with `{display(after)}` on Windows trace `{self.host}`. "
            f"The earlier run stopped at a child request on **{s['cases']:,} inputs**. "
            f"Of those, {s['earlier_mismatch']:,} already differed on a measured frame. "
            "The tables below track those same inputs in the new run.", "",
        ]
        if self.errors:
            lines += [f"**Audit failed with {len(self.errors):,} findings.** Treat the counts as diagnostic only.", ""]
        lines += [
            f"The original supplied additional frames for **{s['measured']:,} inputs**. "
            f"It reached the end of {s['Complete']:,} and stopped again at another child request on "
            f"{s['Later child']:,} longer timelines. "
            f"The host matched {s['matched']:,} complete cases covering {s['matched_frames']:,} frames. "
            f"The longer comparisons exposed {s['exposed']:,} first differences.", "",
            f"The audit compared every prior frame in both compressed originals. "
            f"{s['verified']:,} of {s['cases']:,} inputs preserved their full earlier prefix. "
            f"Checked frames changed from {s['before']:,} to {s['after']:,} ({s['extra']:+,}). "
            f"{s['new_bank']:,} inputs changed reference banks.", "",
            "## How far the original progressed", "",
            "| Result | Inputs | Interpretation |", "| --- | ---: | --- |",
            f"| Complete | {s['Complete']:,} | Every input tick has an original observation |",
            f"| Later child | {s['Later child']:,} | More frames, followed by a numbered child request |",
            f"| Later other | {s['Later other']:,} | More frames, followed by a different reference limit |",
            f"| Same stop | {s['Same stop']:,} | Same reason and tick |",
            f"| Changed stop | {s['Changed stop']:,} | New reason on the same tick, no extra observed frame |",
            f"| Invalid | {s['Invalid']:,} | Failed an evidence check |", "",
            f"In total, {s['still_child']:,} inputs still ended on a numbered child request, including unchanged "
            "stops. A later stop can involve the same child again. Complete describes original coverage alone. "
            "Only matching streams with the requested action and any required control earn a pass. These inputs "
            "belong to the combat inventory, so the totals overlap the full roster report.", "",
            "## Comparison grades", "", "| Earlier grade | New grade | Cases |", "| --- | --- | ---: |",
        ]
        for (a, b), n in sorted(self.transitions.items()):
            lines.append(f"| {a} | {b} | {n:,} |")
        lines += ["", "## By fighter", "",
                  "| Fighter | Cases | Already different | Longer | Complete | Later child | Added frames | Matched | Different | Unsupported | Unreached |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        names = ("cases", "earlier_mismatch", "measured", "Complete", "Later child", "extra",
                 "matched", "different", "unsupported", "unreached")
        for name, counts in self.fighters.items():
            lines.append(table_row(name, counts, names))
        lines += [table_row("Total", s, names), "", "## By original object", "",
                  "Object numbers are local to each fighter. A post-contact child is requested by the hit dispatcher. "
                  "Tear contact and nested item requests originate in an existing projectile.", "",
                  "| Fighter | Original object | Cases | Longer | Complete | Later child | Later other | Same stop | Changed stop | Added frames | Matched | Different |",
                  "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        names = ("cases", "measured", *FLOW[:-1], "extra", "matched", "different")
        for (slug, obj), counts in sorted(self.groups.items(), key=lambda x: (-x[1]["cases"], x[0])):
            lines.append(table_row(f"{slug} | {label(obj)}", counts, names))
        if self.next_stops:
            lines += ["", "## Changed stopping points", "",
                      "| Fighter | Previous object | Progress | New object or reason | Cases |",
                      "| --- | --- | --- | --- | ---: |"]
            for (slug, obj, flow, reason), n in self.next_stops.most_common():
                lines.append(f"| {slug} | {obj} | {flow} | {escape(reason)} | {n:,} |")
        lines += ["", "## Evidence checks", "",
                  f"The baseline cohort SHA-256 is `{self.baseline}`. It covers the case IDs, input digests, "
                  "earlier stop descriptions, grades and measured lengths. Both reports use the same recorded "
                  "original executable, character archive and exporter hashes. "
                  f"The earlier comparator digest is `{next(iter(self.comparators[0]))}` and the later one is "
                  f"`{next(iter(self.comparators[1]))}`.", ""]
        if self.errors:
            lines += ["| Case or fighter | Finding |", "| --- | --- |"]
            lines += [f"| `{ident}` | {escape(problem)} |" for ident, problem in self.errors]
        else:
            lines += ["The current comparator and original dependencies agree with the new reports. "
                      "No stale bank, changed original prefix, earlier discrepancy, rollback difference or "
                      "unsubstantiated grade was found in this cohort."]
        lines += ["", "This is an offline check of point observations and saved first differences. "
                  "It cannot establish child trajectory, render or attachment equality outside those fields.", ""]
        return "\n".join(lines)


def table_row(label, counts, fields):
    return f"| {label} | " + " | ".join(f"{counts[k]:,}" for k in fields) + " |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--after-cache", type=Path)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w24")
    parser.add_argument("--host-sha256", default=HOST, help="Full host hash required for both runs")
    parser.add_argument("--baseline-sha256", default=BASELINE, help="Independently pinned cohort hash")
    parser.add_argument("--describe-baseline", action="store_true",
                        help="Print an earlier run's host and cohort pins without accepting an after report")
    args = parser.parse_args()
    if args.describe_baseline:
        describe(args.before)
        return 0
    if not args.after or not args.out:
        parser.error("An audit requires --after and --out")
    if runner.filia.digest(args.build / ("filia-trace" + runner.EXT)) != args.host_sha256:
        raise ValueError("Selected Windows trace does not match the pinned build")
    audit = SpawnAudit(args.host_sha256, args.baseline_sha256)
    for slug in CHARACTERS:
        audit.add(args.before, args.after, slug, (args.cache, args.after_cache or args.cache), args.build)
    text = audit.render(args.before, args.after)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    args.out.write_text(text, encoding="utf-8")
    print(dict(audit.stats))
    print(dict(audit.transitions), len(audit.errors), "audit findings")
    return int(bool(audit.errors))


if __name__ == "__main__":
    raise SystemExit(main())
