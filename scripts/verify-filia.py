"""Verify isolated Filia behavior and Filia mirrors with the installed game."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
EXT = ".exe" if sys.platform == "win32" else ""
COMBAT_CASES = {"neutral": 572, "prepared_recovery": 50}


def check_misses(folder, results):
    # Unpaired reference runs do not have a simulated victim. Confirm the
    # live practice dummy was never struck or put into blockstun.
    expected = {r["id"]: r["frames"] for r in results
                if r["category"] == "whiff" or (r["category"] == "throw" and "-miss." in r["id"])}
    if not expected:
        return 0
    observed = Counter()
    with (folder / "recomp.tsv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            case = row["id"]
            if case not in expected:
                continue
            if int(row["hits"]) or int(row["blocked"]):
                raise ValueError(f"Unexpected contact for {case} at tick {row['tick']}")
            observed[case] += 1
    if observed != expected:
        raise ValueError("Missing frames for a whiff or missed throw")
    return len(expected)


def combat_summary(folder):
    report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    with (folder / "inputs.jsonl").open(encoding="utf-8") as lines:
        inputs = [json.loads(line) for line in lines if line.strip()]
    if any(row.get("opponent", "filia") != "filia" for row in inputs):
        raise ValueError("Unexpected opponent in the Filia mirror batch")
    if [row["id"] for row in inputs] != [row["id"] for row in report["results"]]:
        raise ValueError("Combat results do not cover the submitted inputs in order")
    directions = Counter("right" if row["facing_right"] else "left" for row in inputs)
    if not directions["right"] or directions["right"] != directions["left"]:
        raise ValueError("Mirrored combat inputs must cover both facings equally")
    categories = Counter(row["category"] for row in report["results"])
    groups = {}
    for name, seeded in (("neutral", False), ("prepared_recovery", True)):
        rows = [r for r in report["results"] if (r["recovery_source"] is not None) == seeded]
        if len(rows) != COMBAT_CASES[name]:
            raise ValueError(f"Unexpected {name} input count: {len(rows)}")
        groups[name] = dict(cases=len(rows), matched=sum(r["status"] == "matched" for r in rows),
                            ticks=sum(r["frames"] for r in rows), checked=sum(r["checked"] for r in rows))
    # The reference must have achieved the intended outcome. Equal traces
    # of two misses do not verify a requested strike or block.
    traces = json.loads((folder / "reference.json").read_text(encoding="utf-8"))["cases"]
    for r in report["results"]:
        case = r["id"]
        last = traces[case][0][-1]
        if r["category"] in ("close", "block"):
            must, other = ("hits", "blocked") if r["category"] == "close" else ("blocked", "hits")
            if last[must] <= 0 or last[other]:
                raise ValueError(f"Missing intended {must} for {case}")
        if r["category"] == "throw" and "-miss." not in case:
            tech = "-tech." in case or case.startswith("tech-last.")
            count = 1 if tech else 2 if case.startswith(("air-", "drift-")) else 5
            if last["hits"] != count:
                raise ValueError(f"Unexpected throw outcome for {case}")
    return dict(**groups, facings=directions, categories=categories,
                verified_misses=check_misses(folder, report["results"]),
                fields=report["compared_fields"], reversed=report["order_checked"],
                simulator=report["simulator_sha256"], reference=report["reference_key"],
                cached_cases=report["reused_cases"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--build", type=Path, default=ROOT / "build/filia-parity")
    cli.add_argument("--out", type=Path, help="Defaults to the results directory in the selected build")
    cli.add_argument("--jobs", type=int, default=1)
    cli.add_argument("--fresh", action="store_true", help="Regenerate all original combat traces")
    cli.add_argument("--cross-roster", action="store_true",
                     help="Also run the separate Fenrir checks against Robo-Fortune")
    args = cli.parse_args()
    folder = args.out or args.build / "results"
    folder.mkdir(exist_ok=True, parents=True)
    # An interrupted replay must not leave a previous successful summary in place.
    summary_path = folder / "summary.json"
    summary_path.unlink(missing_ok=True)
    common = ["--exe", args.exe, "--data", args.data]
    build = [*common, "--modules", args.modules, "--build", args.build]
    dump = args.build / ("skullgirls-foit-dump" + EXT)
    runner = args.build / ("reference-moves-test" + EXT)
    start = time.perf_counter()
    results = {}

    def run(name, script, options):
        print(f"Checking {name}", flush=True)
        rc = subprocess.run([sys.executable, "-B", ROOT / script, *options]).returncode
        results[name] = dict(exit_code=rc)
        return rc == 0

    def read(file):
        return json.loads((folder / file).read_text(encoding="utf-8"))

    run("reference", "tests/filia_original.py", [*common, "--dump", dump, "--modules", args.modules])
    options = [*build, "--out", folder, "--check-order", "--jobs", str(args.jobs)]
    if args.fresh:
        options.append("--fresh")
    if run("combat", "scripts/compare-filia.py", options):
        results["combat"].update(combat_summary(folder))
    if run("reserve_supers", "scripts/filia_sequels.py", [*build, "--report", folder / "sequels.json"]):
        data = read("sequels.json")
        results["reserve_supers"].update(cases=len(data), leap_ticks=sum(r["leap_ticks"] for r in data))
    if run("team", "scripts/filia_team.py", [*build, "--report", folder / "team.json"]):
        data = read("team.json")
        results["team"].update(cases=data["cases"], tag_frames=data["tag_frames"])
    for name, extra, expected in (("named_assists", [], 54), ("assist_throws", ["--contacts"], 12),
                                  ("assist_strikes", ["--strikes"], 48)):
        file = name.replace("_", "-") + ".json"
        if run(name, "scripts/filia_named_assists.py", [*build, *extra, "--report", folder / file]):
            data = read(file)
            results[name].update(cases=data["cases"], matched=data["matched"], ticks=data["ticks"])
            if name == "named_assists":
                for counter in ("active_ticks", "spike_ticks"):
                    results[name][counter] = sum(r[counter] for r in data["results"])
            if (data["matched"] != data["cases"] or data["cases"] != expected or
                    len({r["id"] for r in data["results"]}) != expected):
                results[name].update(exit_code=1, error="Incomplete assist coverage")
    if run("intro", "scripts/filia_intro.py",
           [*build, "--seed", "0", "--seed", "1", "--report", folder / "intro.json"]):
        data = read("intro.json")
        results["intro"].update(cases=len(data), body_ticks=sum(r["ticks"] for r in data),
                                child_ticks=sum(r["child_ticks"] for r in data))
    if args.cross_roster and run("fenrir", "scripts/original_fenrir.py",
           [*common, "--module-dir", args.modules, "--runner", runner, "--dump", dump,
            "--report", folder / "fenrir.json"]):
        data = read("fenrir.json")
        results["fenrir"].update({k: v for k, v in data.items() if k != "mismatches"})
    failed = [name for name, item in results.items() if item["exit_code"]]
    summary = dict(scope="Filia first pass", cross_roster=args.cross_roster,
                   passed=not failed, failed=failed, elapsed_s=round(time.perf_counter() - start, 3),
                   comparisons=results)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(summary_path)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
