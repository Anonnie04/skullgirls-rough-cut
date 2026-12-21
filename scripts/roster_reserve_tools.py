"""Common exact comparisons and local reference cache for the wider roster checks."""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import re
import subprocess

from filia_reference import UnsupportedTransition
from roster_inventory import CHARACTERS, ROOT
from roster_fast import FastRosterReference
import roster_team

runner = importlib.import_module("compare-roster")


def parser(description, output):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--character", choices=CHARACTERS, action="append")
    p.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    p.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    p.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    p.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    p.add_argument("--out", type=Path, default=ROOT / "build" / output)
    p.add_argument("--fresh", action="store_true")
    p.add_argument("--native-only", action="store_true", help="Save original traces without running the host comparison")
    p.add_argument("--filter", default=".", help="Regular expression applied to input IDs")
    p.set_defaults(fast=True)
    return p


def command(binary, data, mode, requests):
    raw = subprocess.check_output([binary, data, mode], text=True,
                                  input="\n".join(requests) + "\n", timeout=600)
    return raw.splitlines()


def first_difference(a, b):
    for tick, (original, host) in enumerate(zip(a, b)):
        if original.keys() != host.keys():
            raise ValueError("Inconsistent observation fields")
        changed = {k: [x, host[k]] for k, x in original.items()
                   if (x != host[k] if isinstance(x, str) else not runner.filia.equal(x, host[k]))}
        if changed:
            return dict(tick=tick, differences=changed, original=original, host=host)
    if len(a) != len(b):
        return dict(tick=min(len(a), len(b)), differences={"length": [len(a), len(b)]})


def compare(case, ref, actual, reverse):
    frames = ref["frames"]
    if isinstance(actual, str) or isinstance(reverse, str):
        return dict(id=case["id"], status="error", checked=0, original_ticks=len(frames),
                    reason=ref.get("reason"), host_error=actual if isinstance(actual, str) else None,
                    reverse_error=reverse if isinstance(reverse, str) else None)
    first = first_difference(frames, actual[:len(frames)] if ref.get("reason") else actual)
    result = dict(id=case["id"], checked=min(len(frames), len(actual)),
                  original_ticks=len(frames), host_ticks=len(actual),
                  **{k: v for k, v in ref.items() if k != "frames"})
    if first:
        result["first"] = first
    if actual != reverse:
        result["reverse"] = first_difference(actual, reverse) or {"reason": "inexact repeat"}
    result["status"] = ("different" if first or actual != reverse else
                        "unsupported" if ref.get("reason") else
                        "unreached" if ref.get("unreached") or not frames else "matched")
    return result


def verify(args, suite, files, cases, measure, host, *, restore=False):
    """The case and dependency digests key an original-only cache per fighter."""
    binary = args.build / ("filia-trace" + runner.EXT)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    selected = args.character or CHARACTERS
    simulator = runner.filia.digest(binary)
    totals, oracle = Counter(), None
    pattern = re.compile(args.filter)
    for name in selected:
        def dependencies():
            sources = roster_team.hashes(args, dump)
            for source in (Path(__file__), *files):
                sources[source.name] = runner.filia.digest(source)
            return sources

        inputs = [c for c in cases(binary, args.data, name) if pattern.search(c["id"])]
        if not inputs:
            continue
        names = [c["id"] for c in inputs]
        if len(names) != len(set(names)):
            raise ValueError(f"{name} has duplicate case IDs")
        hashes = dependencies()
        path = args.out / ".reference" / runner.key(hashes) / (runner.key(inputs) + ".json")
        reused = path.is_file() and not args.fresh
        if reused:
            expected = json.loads(path.read_bytes())
        else:
            if oracle is None:
                oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
                oracle.native.set_floor(64)
            expected = {}
            for c in inputs:
                result = dict(frames=[])
                try:
                    measure(oracle, c, result)
                except UnsupportedTransition as exc:
                    result["reason"] = str(exc)
                expected[c["id"]] = result
            if hashes != dependencies():
                raise RuntimeError("Original dependencies changed while measuring")
            path.parent.mkdir(exist_ok=True, parents=True)
            runner.save(path, runner.encode(expected))
        if set(names) != expected.keys():
            raise ValueError("Unexpected trace IDs")
        runner.save(args.out / (name + ".jsonl"), b"".join(runner.encode(c) + b"\n" for c in inputs))
        if args.native_only:
            counts = Counter("unsupported" if q.get("reason") else "unreached" if q.get("unreached")
                             or not q["frames"] else "measured" for q in expected.values())
            totals.update(counts)
            print(name, dict(counts), path, flush=True)
            continue
        actual = host(binary, args.data, inputs)
        reverse = host(binary, args.data, list(reversed(inputs)), restore=restore)
        if actual.keys() != expected.keys() or reverse.keys() != expected.keys():
            raise ValueError("Unexpected host trace IDs")
        if simulator != runner.filia.digest(binary) or hashes != dependencies():
            raise RuntimeError("Comparison dependencies changed during the run")
        results = [compare(c, expected[c["id"]], actual[c["id"]], reverse[c["id"]]) for c in inputs]
        counts = Counter(x["status"] for x in results)
        ticks = sum(x["checked"] for x in results)
        report = dict(character=name, fixture=suite, cases=len(inputs), counts=counts,
                      simulator_sha256=simulator, reference_hashes=hashes, reference_key=path.stem,
                      reference_file=path.relative_to(args.out).as_posix(), order_checked=True, restore_checked=restore,
                      checked=ticks, cached=reused, results=results)
        runner.save(args.out / (name + ".json"), json.dumps(report, allow_nan=False, indent=2).encode())
        totals.update(counts)
        print(name, dict(counts), ticks, "ticks", "cached" if reused else "fresh", flush=True)
    if not totals:
        raise ValueError("No cases selected")
    print(suite, dict(totals))
    return 1 if totals["different"] or totals["error"] else 2 if totals["unsupported"] or totals["unreached"] else 0
