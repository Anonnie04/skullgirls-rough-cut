"""Check installed route starts and recorded keyboard paths through lessons."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run(cmd, folder, name):
    with (folder / name).open("xb") as log:
        subprocess.run(cmd, cwd=folder, stdout=log, stderr=subprocess.STDOUT, check=True)


def keyboard_results(paths, scripts):
    runs = re.findall(r"^FINISH (\S+) frames=(\d+) rows=(\d+)$", paths, re.M)
    keys = {key for key, _, _ in runs}
    saved = re.findall(r"^Saved (\d+) complete keyboard runs$", paths, re.M)
    if (not runs or len(keys) != len(runs) or not keys.issubset(scripts) or
            saved != [str(len(runs))] or
            any(int(frames) < 1 or int(rows) < 1 for _, frames, rows in runs)):
        raise ValueError("Incomplete keyboard run log")
    return ({key: int(frames) for key, frames, _ in runs},
            {key: int(rows) for key, _, rows in runs})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "data", "exe", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    args = parser.parse_args()
    suffix = ".exe" if os.name == "nt" else ""
    build = args.build.resolve(strict=True)
    data = args.data.resolve(strict=True)
    reference = args.exe.resolve(strict=True)
    compare = Path(__file__).resolve().with_name("compare-encounter-starts.py")
    tools = {"gfs": build / ("skullgirls-gfs" + suffix), "reference": reference}
    modes = {"challenge": ("challenge", "--preview", 26, 83),
             "story": ("story_roster", "--all-fights", 129, 283),
             "lessons": ("lesson", "--all-starts", 116, None)}
    for name, (test, *_) in modes.items():
        tools[name] = build / (test + "-moves-test" + suffix)
    hashes = {name: digest(path) for name, path in tools.items()}
    core = data / "core.gfs"
    hashes["core"] = digest(core)
    folder = args.out.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    results = {}
    for name, (_, option, expected, slots) in modes.items():
        print(f"{name} on {data.name}", flush=True)
        work = folder / name
        work.mkdir()
        run([tools[name], data, option], work, "starts.log")
        log = work / "starts.log"
        result = {"log_sha256": digest(log), "cases": expected}
        if slots is None:
            lines = log.read_text(encoding="utf-8", errors="replace")
            starts = re.findall(r"^START (Tutorial|Trial) (\d+) (\S+) ticks=120$", lines, re.M)
            scripts = {script for _, _, script in starts}
            expected_starts = [(kind, str(i + 1)) for kind, n in (("Tutorial", 44), ("Trial", 72))
                               for i in range(n)]
            if len(scripts) != expected or [(kind, n) for kind, n, _ in starts] != expected_starts:
                raise ValueError("Incomplete or out-of-order lesson startup log")
            run([tools[name], data, "--objectives"], work, "objectives.log")
            completed = work / "objectives.log"
            paths = completed.read_text(encoding="utf-8", errors="replace")
            frames, rows = keyboard_results(paths, scripts)
            result.update(objectives_sha256=digest(completed),
                          keyboard_completions=frames, named_objectives=rows)
        else:
            report = work / "reference.json"
            cmd = [sys.executable, "-B", compare, "--exe", reference, "--gfs", tools["gfs"],
                   "--data", data, "--log", log, "--report", report]
            if args.module_dir:
                cmd.extend(["--module-dir", args.module_dir.resolve(strict=True)])
            if name == "challenge":
                cmd.append("--challenges")
            run(cmd, work, "reference.log")
            stats = json.loads(report.read_text(encoding="utf-8"))
            if (stats["mismatch_count"] or stats["cases"] != expected or
                    stats["fighter_slots"] != slots or stats["executable_sha256"] != hashes["reference"]):
                raise ValueError(f"Unexpected {name} reference coverage or differences, see {report}")
            result.update(report_sha256=digest(report), fighter_slots=slots, differences=0)
        if digest(tools[name]) != hashes[name]:
            raise ValueError(f"{name} test changed during the run")
        results[name] = result
        print(result, flush=True)
    for name in ("gfs", "reference"):
        if digest(tools[name]) != hashes[name]:
            raise ValueError(f"{name} changed during the run")
    if digest(core) != hashes["core"]:
        raise ValueError("Core data changed during the run")
    summary = {"data": data.name, "sha256": hashes, "results": results,
               "scope": "Story and Challenge opening state, first 120 ticks of each lesson, and only the listed keyboard completions."}
    (folder / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
