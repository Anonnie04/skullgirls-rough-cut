"""Replay paired practice input streams against a pinned, offline x86 reference."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import importlib.metadata
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time

from filia_inventory import generate_scenarios
from filia_reference import FiliaReference, UnsupportedTransition

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "filia-parity"
EXT = ".exe" if sys.platform == "win32" else ""
REQUIRED = ("move", "record", "ticks_left", "pose", "x", "y", "vx", "vy", "facing", "active", "damage")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(rows):
    ids = set()
    for case in rows:
        name = case["id"]
        if not re.fullmatch(r"[a-zA-Z0-9._-]+", name) or name in ids:
            raise ValueError(f"Invalid or duplicate case ID {name!r}")
        ids.add(name)
        if (type(case["facing_right"]) is not bool or not re.fullmatch("[a-z]+", case["opponent"])
                or type(case["gap"]) is not int or not 1 <= case["gap"] <= 1400
                or not 1 <= len(case["frames"]) <= 36000):
            raise ValueError(f"Invalid setup for {name}")
        if "recovery_source" in case:
            seed = case["recovery_source"]
            if type(seed) is not int or seed not in (209, 239, 243, 246, 251, 257, 260, 265, 270, 323, 369):
                raise ValueError(f"Unknown recovery setup for {name}")
        if "x" in case:
            x = case["x"]
            if (type(x) is not int or not 0 <= x <= 3750 or
                    not 0 <= x + (case["gap"] if case["facing_right"] else -case["gap"]) <= 3750):
                raise ValueError(f"Off-stage starting position for {name}")
        for pair, limit in [(case.get("meter", [500, 500]), 500), *((p, 65535) for p in case["frames"])]:
            if len(pair) != 2 or any(type(v) is not int or not 0 <= v <= limit for v in pair):
                raise ValueError(f"Invalid input or meter for {name}")
    if not ids:
        raise ValueError("No cases selected")


def serialize(rows):
    for case in rows:
        yield " ".join(map(str, [case["id"], int(case["facing_right"]), case["gap"], case["opponent"],
                                 len(case["frames"]), *case.get("meter", [500, 500]),
                                 *(["@" + str(case["x"])] if "x" in case else []),
                                 *(["R" + str(case["recovery_source"])] if "recovery_source" in case else []),
                                 *(mask for p in case["frames"] for mask in p)])) + "\n"


def run_game(binary, data, rows):
    return subprocess.check_output([binary, data], input="".join(serialize(rows)).encode("ascii"), timeout=300)


def parse(raw, cases):
    records = csv.DictReader(io.StringIO(raw.decode("ascii")), delimiter="\t")
    traces = {}
    for case in cases:
        name = case["id"]
        traces[name] = trace = []
        for tick in range(len(case["frames"])):
            r = next(records, None)
            if not r or r.pop("id") != name or int(r["tick"]) != tick or None in r:
                raise ValueError(f"Out of sequence or truncated simulation at {name} tick {tick}")
            trace.append({k: int(v) if v.lstrip("-").isdigit() else float(v) for k, v in r.items()})
    if next(records, None) is not None:
        raise ValueError("Simulation produced extra frames")
    return traces


def reference(oracle, case):
    if case["opponent"] != "filia" or case.get("meter", [500, 500]) != [500, 500] or case.get("requires"):
        return [], "scenario setup outside the current reference"
    paired = ("recovery_source" in case or "x" in case or case["gap"] < 700 or any(p2 for _, p2 in case["frames"]) or
              case.get("category") == "super" or case.get("source") == 157)
    second = [b for _, b in case["frames"]] if paired else None
    frames = []
    right = case["facing_right"]
    try:
        for frame in oracle.run([a for a, _ in case["frames"]], right=right, gap=case["gap"],
                                x=case.get("x"), p2_inputs=second, recovery_source=case.get("recovery_source")):
            if frame["tick"] != len(frames) or not all(k in frame for k in REQUIRED):
                raise ValueError(f"Incomplete reference at {case['id']} tick {len(frames)}")
            frames.append(frame)
    except UnsupportedTransition as exc:
        return frames, str(exc)
    if len(frames) != len(case["frames"]):
        raise ValueError(f"Reference ended early for {case['id']}")
    return frames, None


def equal(a, b):
    # A C++ single printed with max_digits10 must round-trip to the same
    # IEEE value. Treat both signs of zero as the same position or velocity.
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("Non-finite comparison")
    if isinstance(a, int) and isinstance(b, int):
        return a == b
    return a == b or struct.pack("<f", a) == struct.pack("<f", b)


def compare(case, actual, expected, reason):
    target = case.get("expected_move", case.get("primary_target"))
    reached = target is None or any(r["move"] == target for r in expected)
    observed = sorted({r["move"] for r in actual if r["move"] >= 0})
    n = len(case["frames"])
    if len(actual) != n or len(expected) > n or (not reason and len(expected) != n):
        raise ValueError(f"Unequal trace lengths for {case['id']}")
    result = dict(id=case["id"], category=case.get("category", "custom"), frames=n, checked=len(expected),
                  recovery_source=case.get("recovery_source"),
                  expected_move=target, reference_reached=reached, observed_moves=observed, reason=reason)
    mismatches = Counter()
    for tick, (a, e) in enumerate(zip(actual, expected)):
        diff = {k: [v, a[k]] for k, v in e.items() if not equal(v, a[k])}
        if diff:
            mismatches.update(diff.keys())
            if "first" not in result:
                result["first"] = dict(tick=tick, original=e, recomp=a, differences=diff,
                                       inputs=case["frames"][max(0, tick - 8):tick + 1])
    result["differing_fields"] = dict(mismatches)
    result["status"] = ("different" if mismatches else "unsupported" if reason else
                        "unreached" if not reached else "matched")
    return result


def write_reference(oracle, case, item):
    data = reference(oracle, case)
    tmp = item.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(item)


def init_worker(exe, dump, data, modules):
    global worker_oracle
    worker_oracle = FiliaReference(exe, dump, data, module_dir=modules)


def run_worker(task):
    # An emulator owns mutable CPU state. Each worker gets its own image.
    case, item = task
    write_reference(worker_oracle, case, item)


def collect_references(oracle, cases, probes, bank, args, dump):
    items = [bank / (hashlib.sha256(line.encode()).hexdigest() + ".json")
             for line in probes.splitlines()]
    pending = [(c, path) for c, path in zip(cases, items, strict=True) if args.fresh or not path.exists()]
    workers = min(args.jobs, len(pending))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers, initializer=init_worker,
                                 initargs=(args.exe, dump, args.data, args.modules)) as pool:
            for _ in pool.map(run_worker, pending):
                pass
    else:
        for c, path in pending:
            write_reference(oracle, c, path)
    refs = {}
    for c, path in zip(cases, items, strict=True):
        frames, reason = json.loads(path.read_text(encoding="utf-8"))
        for i, frame in enumerate(frames):
            if frame.get("tick") != i or not all(k in frame for k in REQUIRED):
                raise ValueError(f"Invalid cached reference for {c['id']} at tick {i}. Rerun with --fresh")
        refs[c["id"]] = frames, reason
    return refs, len(cases) - len(pending), workers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--build", type=Path, default=BUILD)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--cases", type=Path, help="Custom JSONL input file in inventory format")
    parser.add_argument("--category", action="append", help="Repeat to select multiple scenario categories")
    parser.add_argument("--filter", default=".", help="Regular expression to match case IDs")
    parser.add_argument("--out", type=Path, default=BUILD / "results")
    parser.add_argument("--check-order", action="store_true", help="Replay in reverse order to catch state leakage")
    parser.add_argument("--fresh", action="store_true", help="Ignore cached reference frames")
    parser.add_argument("--jobs", type=int, default=1, help="Independent x86 workers for uncached cases")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    binary = args.build / ("filia-trace" + EXT)
    dump = args.build / ("skullgirls-foit-dump" + EXT)
    started = time.perf_counter()
    oracle = FiliaReference(args.exe, dump, args.data, module_dir=args.modules)
    cases = (generate_scenarios(oracle.fighter) if not args.cases else
             [json.loads(line) for line in args.cases.read_text(encoding="utf-8-sig").splitlines() if line.strip()])
    cases = [c for c in cases if re.search(args.filter, c["id"]) and
             (not args.category or c.get("category") in args.category)]
    validate(cases)
    args.out.mkdir(parents=True, exist_ok=True)
    probes = "".join(json.dumps(c, sort_keys=True, separators=(",", ":")) + "\n" for c in cases)
    (args.out / "inputs.jsonl").write_text(probes, encoding="utf-8")
    begin = time.perf_counter()
    simulator_hash = digest(binary)
    raw = run_game(binary, args.data, cases)
    simulated = time.perf_counter() - begin
    actual = parse(raw, cases)
    (args.out / "recomp.tsv").write_bytes(raw)
    if args.check_order:
        reverse = list(reversed(cases))
        check = parse(run_game(binary, args.data, reverse), reverse)
        for c in cases:
            if check[c["id"]] != actual[c["id"]]:
                raise ValueError(f"Order-dependent result in {c['id']}")
    if digest(binary) != simulator_hash:
        raise ValueError("Simulator changed during replay. Run the built executable again")
    sources = {p.name: digest(p) for p in (args.exe, dump, args.data / "characters-foits.gfs",
                                           Path(__file__), *sorted(ROOT.glob("scripts/filia_reference*.py")),
                                           *sorted(ROOT.glob("scripts/original_*.py")))}
    for package in ("unicorn", "pefile"):
        try:
            sources[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            sources[package] = "unversioned"
    key = hashlib.sha256((json.dumps(sources, sort_keys=True) + probes).encode()).hexdigest()
    cache = args.out / "reference.json"
    # Keep the reference independent of the simulator build. Recompiling
    # gameplay or selecting fewer cases does not require rerunning x86.
    namespace = hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest()
    bank = args.out.parent / ".filia-reference" / namespace
    bank.mkdir(parents=True, exist_ok=True)
    refs, reused, workers = collect_references(oracle, cases, probes, bank, args, dump)
    cached = reused == len(cases)
    cache.write_text(json.dumps(dict(key=key, cases=refs), separators=(",", ":"), allow_nan=False), encoding="utf-8")
    results = [compare(c, actual[c["id"]], *refs[c["id"]]) for c in cases]
    counts = Counter(r["status"] for r in results)
    total = sum(r["frames"] for r in results)
    checked = sum(r["checked"] for r in results)
    summary = dict(counts=counts, cases=len(results), frames=total, checked=checked,
                   matched_frames=sum(r["frames"] for r in results if r["status"] == "matched"),
                   categories={k: Counter(r["status"] for r in results if r["category"] == k)
                               for k in sorted({r["category"] for r in results})},
                   compared_fields=sorted({k for frames, _ in refs.values() for f in frames for k in f if k != "tick"}),
                   reference_key=key, reference_hashes=sources, simulator_sha256=simulator_hash,
                   reference_workers=workers,
                   elapsed_s=round(time.perf_counter()-started, 3), simulation_s=round(simulated, 3),
                   cached=cached, reused_cases=reused, order_checked=args.check_order, results=results)
    (args.out / "report.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"{len(results)} cases, {checked}/{total} frames compared, {dict(counts)}, "
          f"simulation {simulated:.3f}s, total {summary['elapsed_s']}s, reference cached={cached}")
    for r in [r for r in results if r.get("first")][:10]:
        d = r["first"]
        print(f"{r['id']} tick {d['tick']} original -> recomp {d['differences']}")
    for r in [r for r in results if r["status"] in ("unsupported", "unreached")][:5]:
        print(r["id"], r["reason"] or f"Original did not reach move {r['expected_move']}")
    print(args.out / "report.json")
    return 1 if counts["different"] else 2 if counts["matched"] != len(results) else 0


if __name__ == "__main__":
    sys.exit(main())
