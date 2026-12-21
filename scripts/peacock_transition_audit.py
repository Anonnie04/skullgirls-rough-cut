"""Peacock command transition probes with raw native traces and rollback."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

import roster_native
import roster_point_projectile
from filia_inventory import B, F, D, U, LP, MP, HP, LK, MK, HK, mirror
from parasoul_transition_audit import host, trace
from roster_first_pass import save_json, save_rows
from roster_status import gameplay_match, read_report

runner = roster_native.runner
ROOT = runner.ROOT


def trial(name, source, target, display, keys, *, category="movement", gap=80, tail=118, dummy=(),
          require_source=True, setup=None):
    active = keys + [0] * tail
    opponent = list(dummy) + [0] * (len(active) - len(dummy))
    for other in ("peacock", "filia"):
        for side in (1, 2):
            for right in (True, False):
                frames = []
                for a, b in zip(active, opponent, strict=True):
                    if right != (side == 1):
                        a, b = mirror(a), mirror(b)
                    frames.append([a, b] if side == 1 else [b, a])
                ident = f"peacock.vs-{other}.p{side}.select-{name}.{category}.{'r' if right else 'l'}"
                c = dict(id=ident, character="peacock", opponent=other, player=side, facing_right=right,
                         meter=[500, 500], gap=gap, requires="", intent="move", category=category,
                         source=source, primary_target=target, expected_move=display, frames=frames)
                if require_source:
                    c["source_move"] = source
                if setup:
                    c.update(setup=setup, source_move=447)
                yield c


def generate():
    idle = [0] * 4
    jump = idle + [U] * 4
    pp = LP | MP
    # Distinguish both lenient branches from the strict pre-block scan.
    for name, branch, target, direction in (("f", 114, 106, 0), ("b", 115, 112, B)):
        for t in (8, 9):
            yield from trial(f"air-{name}-{t}", 70, branch, target,
                             jump + [0] * (t - 8) + [direction | pp], gap=800, require_source=False)
    yield from trial("air-b-middle", 70, 115, 112, jump + [0, B | pp], gap=500)
    for t in (13, 18):
        yield from trial(f"guard-dash-{t}", 392, 107, 108, jump + [B] * (t - 8) + [F | pp],
                         dummy=jump + [0] * 3 + [HP], category="contact")
    yield from trial("air-push", 415, 417, 418, jump + [B] * 17 + [B | pp] + [B] * 18,
                     dummy=jump + [0] * 3 + [LP], category="contact")
    yield from trial("air-guard", 70, 392, 392, jump + [B] * 18, dummy=jump + [0] * 3 + [HP], category="contact")
    yield from trial("land-c", 372, 389, 389, jump + [B] * 26 + [D | B] * 46,
                     dummy=[0] * 41 + [LP], category="contact", require_source=False)
    yield from trial("kara-air", 134, 158, 157, jump + [LP, LP | LK], dummy=jump, category="contact", tail=185)
    yield from trial("kara-back", 120, 145, 147, idle + [B | LP, B | LP | LK], category="contact", tail=225)
    for name, source, link, button in (("snap1", 166, 216, MP | MK), ("snap2", 167, 218, HP | HK)):
        yield from trial(name, source, link, 219, idle + [D, D | F, F | (button & 0x70), F | button],
                         category="contact", tail=200)
    for number, direction in enumerate((U | F, U, U | B)):
        yield from trial("launch-" + str(number), 124, 54 + number, 65, idle + [MK] + [direction] * 35,
                         category="cancel")
    yield from trial("strict", 39, 33, 36, idle + [B, 0, B] + [0] * 5 + [F, 0, F])
    for name, branch, target, direction in (("f", 34, 36, 0), ("b", 35, 39, B)):
        yield from trial("lenient-" + name, 120, branch, target, idle + [LP, MP | HP | direction])
    for t in (16, 20):
        yield from trial(f"teleport-{t}", 194, 183, 186,
                         idle + [D, D | F, F | MK] + [0] * (t - 8) + [D, D | B, B | LK],
                         gap=600, category="projectile", tail=155)
    for name, target, buttons in (("crouch", 21, [D] * 15), ("dash", 36, [pp])):
        keys = [F | LP] + [0] * 38 + buttons
        yield from trial("postroll-" + name, 266, target, target, keys, gap=1300, tail=100 - len(keys),
                         setup="OTG_Hit_Front_Land", category="recovery")


def select_existing(group, cases):
    for c in cases:
        if c["player"] != 1 or c["opponent"] != "filia" or not c["facing_right"]:
            continue
        label = c["id"].split(".")[3]
        if (group == "base" and label in {"walk-forward", "walk-back", "crouch", "dash-forward-tap",
                                          "dash-back-tap", "jump-forward", "jump-back", "bang-triple",
                                          "airdash-forward-tap", "airdash-back-tap"}
                or group == "point" and label in {"first-pushblock-c", "first-pushblock-s", "first-dash-jump"}
                or group == "recovery" and (label.startswith("roll-") or label.startswith("burst-")
                                            and label.endswith("-punch"))):
            yield c


def read_original(args, path, case):
    if path.exists():
        frames, events = json.loads(zlib.decompress(path.read_bytes()))
    else:
        if args.cached:
            raise ValueError("Missing original for " + case["id"])
        if getattr(runner, "oracle", None) is None:
            runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
            roster_point_projectile.configure(runner.oracle)
        frames, events, _ = trace(runner.oracle, case)
        runner.save(path, zlib.compress(runner.encode([frames, events])))
    if len(frames) != len(case["frames"]) or any(x["tick"] != n for n, x in enumerate(frames)):
        raise ValueError(case["id"] + " incomplete trace")
    return frames, events


def run(args):
    binary = args.build / "filia-trace.exe"
    dump = args.build / "skullgirls-foit-dump.exe"
    digest = runner.filia.digest(binary)
    sources = runner.dependencies(args, dump, "peacock")
    for name in ("roster_point_projectile", "parasoul_transition_audit", "roster_recovery"):
        script = Path(__file__).with_name(name + ".py")
        sources[script.name] = runner.filia.digest(script)
    sources["observer"] = runner.filia.digest(Path(__file__))
    key = runner.key(sources)
    cache = args.cache / key
    cache.mkdir(parents=True, exist_ok=True)
    cases = list(generate())
    runner.validate(cases)
    saved = {}
    for group, folder, bank in (("base", args.base, args.previous), ("point", args.point, args.point_cache),
                                ("recovery", args.recovery, args.previous)):
        if folder is None:
            continue
        rows = list(map(json.loads, (folder / "peacock/inputs.jsonl").read_bytes().splitlines()))
        report = read_report(folder, "peacock", rows)
        if not all(map(gameplay_match, report["results"])):
            raise ValueError("Previous controls had gameplay differences")
        lookup = {row["id"]: row for row in report["results"]}
        for c in select_existing(group, rows):
            cases.append(c)
            saved[c["id"]] = bank / lookup[c["id"]]["reference_bank"] / (runner.key(c) + ".z")
    runner.validate(cases)
    save_rows(args.out / "inputs.jsonl", cases)
    results = []
    print(len(cases), "cases,", len(saved), "historical. Original key", key, flush=True)
    for offset in range(0, len(cases), 16):
        batch = cases[offset:offset + 16]
        direct = host(binary, args.data, batch, False)
        replay = host(binary, args.data, batch, True)
        for c in batch:
            name = c["id"]
            rows, events = read_original(args, cache / (runner.key(c) + ".z"), c)
            if name in saved and runner.read_trace(saved[name]) != (rows, None):
                raise ValueError("Modified historical original " + name)
            result = runner.compare(c, direct[name], replay[name], rows, None)
            result.update(native=runner.key(rows), select=events, historical=name in saved)
            if not gameplay_match(result):
                print(name, result.get("first", {}).get("tick"),
                      result.get("first", {}).get("differences"), flush=True)
            results.append(result)
        print(len(results), Counter(r["status"] for r in results), flush=True)
        save_json(args.out / "progress.json", dict(simulator_sha256=digest, reference_key=key, results=results))
    save_json(args.out / "report.json", dict(simulator_sha256=digest, reference_key=key,
              reference_hashes=sources, inputs=runner.key(cases), cases=len(cases), ticks=sum(r["checked"] for r in results),
              counts=Counter(r["status"] for r in results), results=results))
    return int(not all(map(gameplay_match, results)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--cached", action="store_true")
    cli.add_argument("--base", type=Path)
    cli.add_argument("--recovery", type=Path)
    cli.add_argument("--point", type=Path)
    cli.add_argument("--point-cache", type=Path)
    cli.add_argument("--previous", type=Path, default=ROOT / "build/.roster-reference")
    args = cli.parse_args()
    if args.point and not args.point_cache:
        cli.error("Provide --point-cache for the historical point sample")
    args.fast = True
    roster_native.install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
