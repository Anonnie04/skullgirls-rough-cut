"""Collect comparison input from a fresh, complete Release CTest run."""

from pathlib import Path
import json
import subprocess
from xml.etree import ElementTree


def run_release(directory, output, traces, data, jobs):
    command = ["ctest", "--test-dir", directory.resolve(), "-C", "Release"]
    listing = json.loads(subprocess.check_output([*command, "--show-only=json-v1"]))
    tests = {test["name"]: test for test in listing["tests"]}
    if not tests or len(tests) != len(listing["tests"]):
        raise ValueError("Expected unique registered Release tests")

    # Only a direct invocation of the same binary on the same data can
    # supply a trace. Any other input is collected by the normal runner.
    requested = {(binary.resolve(), data.resolve(), option): name for name, (binary, option) in traces.items()}
    matched = {}
    for name, test in tests.items():
        args = test.get("command", ())
        if len(args) != 3 or not all(Path(arg).is_absolute() for arg in args[:2]):
            continue
        key = (Path(args[0]).resolve(), Path(args[1]).resolve(), args[2])
        if key in requested and all(p["name"] in ("WORKING_DIRECTORY", "TIMEOUT", "LABELS")
                                    for p in test.get("properties", ())):
            matched[name] = requested[key]

    # The output directory is new for this invocation. Never read a report
    # from an earlier build, even when a command appears unchanged.
    report = output / "ctest.xml"
    log = output / "ctest.log"
    if report.exists():
        raise FileExistsError(report)
    print(f"Running {len(tests)} Release tests. Log at {log}", flush=True)
    with log.open("xb") as out:
        status = subprocess.run([*command, "--parallel", str(jobs), "--output-on-failure",
                                 "--test-output-size-passed", "16777216", "--output-junit", report],
                                stdout=out, stderr=subprocess.STDOUT)
    if not report.is_file():
        raise RuntimeError(f"CTest did not write its report. See {log}")
    passed, used = set(), {}
    for result in ElementTree.parse(report).iter("testcase"):
        name = result.get("name")
        if result.get("status") != "run" or any(result.find(node) is not None
                                                 for node in ("failure", "error", "skipped")):
            continue
        if name not in tests or name in passed:
            raise ValueError(f"Unexpected or duplicate test result {name}")
        passed.add(name)
        if name not in matched:
            continue
        body = result.findtext("system-out")
        if not body:
            continue
        payload = body.encode("utf-8")
        if len(payload) >= 16777216 or "truncated" in body.lower():
            continue
        trace = matched[name]
        if trace in used:
            continue
        with (output / (trace + ".trace")).open("xb") as stream:
            stream.write(payload)
        used[trace] = name
    missing = sorted(set(tests) - passed)
    print(f"Passed {len(passed)}/{len(tests)} Release tests. Collected {len(used)} matching traces.", flush=True)
    return dict(registered=len(tests), passed=len(passed), missing=missing, exit_code=status.returncode,
                trace_tests=used)
