"""Collect fresh combat traces and compare them with the installed x86 executable.

Run after building the asset-backed tests. Reports and raw traces go to a new
directory on each run. The original program is read as data and never launched.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


SCRIPTS = Path(__file__).resolve().parent
VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "bin", "data", "module-dir", "output"):
        parser.add_argument("--" + option, type=Path, required=option != "module-dir")
    parser.add_argument("--jobs", type=int, default=2, help="Maximum number of concurrent checks")
    parser.add_argument("--ctest-release", type=Path, metavar="BUILD",
                        help="Run the full Release CTest suite and collect matching traces from that run")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if digest(args.exe) != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    archive = args.data / "characters-foits.gfs"
    if not archive.is_file():
        parser.error("--data must name the local data02 directory")
    archive_hash = digest(archive)
    binaries = {}

    def runner(name):
        if name not in binaries:
            path = (args.bin / name).resolve()
            if not path.is_file():
                path = path.with_suffix(".exe")
            if not path.is_file():
                parser.error(f"Missing build target {name} in {args.bin}")
            binaries[name] = path
        return binaries[name]

    movement = runner("movement-moves-test")
    damage = runner("damage-moves-test")
    peacock = runner("peacock-moves-test")
    bella = runner("cerebella-moves-test")
    dump = runner("skullgirls-foit-dump")
    capture = runner("foit-capture-test")
    runner("skullgirls-main-menu")
    args.output.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="combat-", dir=str(args.output.resolve())))
    print(f"Report directory {output}", flush=True)

    # Keep each trace tied to the exact runner used by its comparison.
    traces = {
        "assist": (movement, "--assist-projectiles"),
        "strike": (movement, "--assist-strikes"),
        "attacker": (movement, "--assist-attacks"),
        "filia-assist": (movement, "--filia-assists"),
        "filia-clash": (peacock, "--filia-clashes"),
        "interception": (peacock, "--interceptions"),
        "life": (damage, "--life-records"),
        "beam": (movement, "--beams"),
        "armor": (damage, "--armor"),
        "trades": (movement, "--trades"),
        "ringlet": (movement, "--ringlets"),
        "parry": (runner("bigband-moves-test"), "--parry-contacts"),
        "air-guard": (movement, "--air-guard"),
        "strings": (movement, "--guard-strings"),
        "pushblock": (movement, "--pushblock"),
        "recoil": (movement, "--recoil"),
        "chains": (movement, "--chains"),
        "priority": (movement, "--special-priority"),
        "air-priority": (movement, "--air-priority"),
        "bubble-return": (movement, "--bubble-return"),
        "return-commands": (movement, "--return-commands"),
        "barrel": (movement, "--barrel"),
        "lenny": (peacock, "--lenny"),
        "bubble": (runner("umbrella-moves-test"), "--bubbles"),
        "wish": (movement, "--wish"),
        "charges": (movement, "--charges"),
        "sequels": (movement, "--sequels"),
        "landings": (movement, "--landings"),
        "floor": (movement, "--floor"),
        "toss": (movement, "--toss"),
        "kick": (movement, "--kick-window"),
        "flights": (movement, "--flights"),
        "camera": (movement, "--camera"),
        "followups": (movement, "--followups"),
        "rotations": (movement, "--rotations"),
        "fukua-throw": (movement, "--fukua-throw"),
        "revivals": (movement, "--revivals"),
        "legion": (movement, "--legion"),
        "attacker-motion": (movement, "--attacker-motion"),
        "moai": (runner("double-moves-test"), "--moai"),
        "level-five": (runner("bigband-moves-test"), "--level-five"),
        "ignition": (runner("parasoul-moves-test"), "--ignition"),
        "owners": (peacock, "--owners"),
        "team-counters": (peacock, "--team-counters"),
        "rebound": (runner("reference-moves-test"), "--rebound"),
        "bunny-actions": (runner("marie-moves-test"), "--bunny-actions"),
        "dust-bunny": (runner("marie-moves-test"), "--dust-bunny"),
        "air-shots": (peacock, "--air-shots"),
    }
    data = ["--data", args.data.resolve()]
    # Each entry specifies its comparison script, binary, options and input traces.
    cases = {
        "projectiles": ("projectile-clashes", peacock, data,
                        ("assist", "strike", "attacker", "filia-assist", "filia-clash", "life", "interception", "lenny", "bubble", "wish", "kick")),
        "reactions": ("projectile-reactions", peacock,
                      data + ["--roster-runner", movement, "--deflector-runner", bella],
                      ("ringlet", "parry", "air-guard", "air-shots", "strings", "pushblock", "recoil", "lenny")),
        "damage": ("foit-damage", runner("foit-damage-test"), data + ["--combo", "--dump", dump], ("beam", "armor", "trades", "owners", "team-counters", "bubble-return", "return-commands", "barrel")),
        "cancels": ("cancel-windows", movement, data, ("chains", "charges", "sequels", "landings", "followups", "rotations", "priority", "air-priority")),
        "movement": ("movement", runner("movement-data-test"), data + ["--dump", dump], ("floor", "toss", "flights", "camera", "fukua-throw", "legion", "moai", "attacker-motion", "level-five", "dust-bunny", "bunny-actions", "ignition", "rebound")),
        "boxes": ("combat-boxes", damage, data + ["--dump", dump], ("revivals",)),
        "boundaries": ("projectile-bounds", damage, data, ()),
        "push": ("body-push", damage, data, ()),
        "capture": ("foit-capture", capture, ["--relation", "capture"], ()),
        "contact": ("foit-capture", capture, ["--relation", "contact"], ()),
        "position": ("capture-position", capture, [], ()),
        "meter": ("foit-meter", runner("foit-meter-test"), [], ()),
    }
    hashes = {name: digest(path) for name, path in binaries.items()}
    modules = ["--module-dir", args.module_dir.resolve()] if args.module_dir else []

    def run(name, command, path):
        log = output / (name + ".log")
        try:
            with path.open("wb") as stdout, log.open("wb") as stderr:
                subprocess.run(command, stdout=stdout, stderr=stderr, check=True, timeout=600)
        except (OSError, subprocess.SubprocessError) as error:
            print(f"Failed {name}. See {log}", file=sys.stderr, flush=True)
            return str(error)
        print(f"Passed {name}", flush=True)
        return None

    release = None
    if args.ctest_release:
        from combat_ctest import run_release
        release = run_release(args.ctest_release, output, traces, args.data, args.jobs)

    def collect(name):
        if release and name in release["trace_tests"]:
            return None
        binary, option = traces[name]
        return run(name, [binary, args.data.resolve(), option], output / (name + ".trace"))

    def compare(name):
        script, binary, options, inputs = cases[name]
        missing = [trace for trace in inputs if trace_errors[trace]]
        if missing:
            return "Failed inputs " + ", ".join(missing)
        command = [sys.executable, "-B", SCRIPTS / f"compare-{script}.py",
                   "--exe", args.exe.resolve(), "--runner", binary, *options, *modules]
        for trace in inputs:
            command.extend(["--" + trace + "-trace", output / (trace + ".trace")])
        command.extend(["--report", output / (name + ".json")])
        return run(name, command, output / (name + ".stdout"))

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        trace_errors = dict(zip(traces, pool.map(collect, traces)))
        errors = dict(zip(cases, pool.map(compare, cases)))
    failures = {key: value for key, value in {**trace_errors, **errors}.items() if value}
    if release and (release["exit_code"] or release["missing"]):
        failures["ctest"] = f"Release tests failed or were skipped. See {output / 'ctest.log'}"
    reports = {}
    for name in cases:
        path = output / (name + ".json")
        if path.is_file():
            reports[name] = json.loads(path.read_text(encoding="utf-8"))
        elif not errors[name]:
            failures[name] = "Missing report"
    for name, path in binaries.items():
        if not path.is_file() or digest(path) != hashes[name]:
            failures[name] = "Build changed during comparison"
    if not archive.is_file() or digest(archive) != archive_hash:
        failures["characters-foits.gfs"] = "Character data changed during comparison"
    if not args.exe.is_file() or digest(args.exe) != VERIFIED:
        failures["original"] = "Reference executable changed during comparison"
    summary = dict(original_sha256=VERIFIED, foits_sha256=archive_hash, binary_sha256=hashes,
                   data=str(args.data.resolve()),
                   failures=failures, reports=reports)
    if release:
        summary["ctest"] = release
    path = output / "summary.json"
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"{len(failures)} failures. Summary at {path}")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
