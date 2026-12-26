"""Replay Umbrella's residual input branches with original selectors and rollback."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

import roster_native
from filia_inventory import B, F, D, U, LP, MP, HP, LK, MK, HK, mirror
from parasoul_transition_audit import host, trace
from roster_first_pass import save_json, save_rows
from roster_status import gameplay_match

runner = roster_native.runner
ROOT = runner.ROOT


def trial(name, source, target, display, keys, *, category="movement", gap=95,
          tail=120, dummy=(), require_source=True, setup=None):
    active = keys + [0] * tail
    opponent = list(dummy) + [0] * (len(active) - len(dummy))
    for other in ("umbrella", "filia"):
        for side in (1, 2):
            for right in (True, False):
                frames = []
                for a, b in zip(active, opponent, strict=True):
                    if right != (side == 1):
                        a, b = mirror(a), mirror(b)
                    frames.append([a, b] if side == 1 else [b, a])
                ident = f"umbrella.vs-{other}.p{side}.select-{name}.{category}.{'r' if right else 'l'}"
                case = dict(id=ident, character="umbrella", opponent=other, player=side,
                            facing_right=right, meter=[500, 500], gap=gap, requires="",
                            intent="move", category=category, source=source,
                            primary_target=target, expected_move=display, frames=frames)
                if require_source:
                    case["source_move"] = source
                if setup:
                    case.update(setup=setup, source_move=source)
                yield case


def generate():
    idle = [0] * 4
    jump = idle + [U] * 4
    pp = LP | MP
    yield from trial("strict", 42, 34, 37, idle + [B, 0, B] + [0] * 5 + [F, 0, F])
    for name, target, shown, direction in (("f", 35, 37, 0), ("b", 36, 42, B)):
        yield from trial("lenient-" + name, 124, target, shown, idle + [LP, MP | HP | direction])
    yield from trial("dash-legs", 38, 39, 39, idle + [F, 0, F] + [F] * 70, gap=1300)
    for suffix, target, direction in (("f", 57, U | F), ("n", 58, U), ("b", 59, U | B)):
        yield from trial("launch-" + suffix, 152, target, 82, idle + [D | HP] + [direction] * 55,
                         category="contact", tail=170)
    for duration in (1, 35):
        yield from trial("charge-release-" + str(duration), 138, 139, 139,
                         idle + [F | HP] * duration, category="contact", tail=190)
    yield from trial("air-guard", 77, 435, 435, jump + [B] * 30,
                     dummy=jump + [0] * 3 + [HP], category="contact", require_source=False)
    yield from trial("air-push", 457, 460, 461, jump + [B] * 17 + [B | pp] + [B] * 18,
                     dummy=jump + [0] * 3 + [LP], category="contact", require_source=False)
    yield from trial("kara-back", 124, 184, 186, idle + [B | LP, B | LP | LK],
                     category="contact", tail=230)
    yield from trial("kara-air", 154, 197, 196, jump + [LP, LP | LK], dummy=jump,
                     category="contact", tail=230)
    yield from trial("wk-kicks", 155, 156, 156, jump + [LK] * 55,
                     category="contact", tail=160)
    for label, target, shown, button in (("lp", 176, 154, LP), ("lk", 177, 155, LK), ("mp", 178, 161, MP)):
        yield from trial("reverse-" + label, 163, target, shown,
                         jump + [MK] * 12 + [MK | button], category="contact", tail=180)
    yield from trial("float-release", 163, 165, 165, jump + [MK] * 12, tail=170)
    for label, target, button in (("snap1", 259, MP | MK), ("snap2", 261, HP | HK)):
        yield from trial(label, 218, target, 262, idle + [B] * 47 + [D, D | F, F | (button & 0x70), F | button],
                         category="contact", tail=210)
    for name, target, buttons in (("crouch", 22, [D] * 15), ("dash", 37, [pp])):
        keys = [F | LP] + [0] * 39 + buttons
        yield from trial("postroll-" + name, 309, target, target, keys,
                         setup="OTG_Hit_Front_Land", category="recovery", gap=1300,
                         require_source=False, tail=100-len(keys))


def original(args, cache, case):
    if cache.exists():
        frames, events = json.loads(zlib.decompress(cache.read_bytes()))
    else:
        if args.cached:
            raise ValueError("Missing original for " + case["id"])
        if getattr(runner, "oracle", None) is None:
            runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
        frames, events, _ = trace(runner.oracle, case)
        runner.save(cache, zlib.compress(runner.encode([frames, events])))
    if len(frames) != len(case["frames"]):
        raise ValueError("Incomplete original for " + case["id"])
    return frames, events


def run(args):
    binary = args.build / "filia-trace.exe"
    dump = args.build / "skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump, "umbrella")
    for filename in (__file__, host.__code__.co_filename):
        path = Path(filename)
        sources[path.name] = runner.filia.digest(path)
    key = runner.key(sources)
    cache = args.cache / key
    cache.mkdir(parents=True, exist_ok=True)
    cases = [c for c in generate() if not args.family or any(c["id"].split(".")[3] == "select-" + f for f in args.family)]
    runner.validate(cases)
    save_rows(args.out / "inputs.jsonl", cases)
    results = []
    digest = runner.filia.digest(binary)
    for offset in range(0, len(cases), 8):
        batch = cases[offset:offset+8]
        direct = host(binary, args.data, batch, False)
        restored = host(binary, args.data, batch, True)
        for c in batch:
            frames, events = original(args, cache / (runner.key(c) + ".z"), c)
            row = runner.compare(c, direct[c["id"]], restored[c["id"]], frames, None)
            # The visible successor alone does not identify an immediate input branch.
            selected = any(target == c["primary_target"] for _, _, target in events)
            row.update(native=runner.key(frames), select=events, target_selected=selected)
            if row["status"] == "matched" and not selected:
                row.update(status="unreached", reason="original did not select requested input destination")
            results.append(row)
            if not gameplay_match(row):
                print(c["id"], row.get("first"), flush=True)
        print(len(results), Counter(r["status"] for r in results), flush=True)
        report = dict(simulator_sha256=digest, reference_key=key, reference_hashes=sources,
                      inputs=runner.key(cases), cases=len(cases), ticks=sum(r["checked"] for r in results),
                      counts=Counter(r["status"] for r in results), results=results)
        save_json(args.out / "progress.json", report)
    save_json(args.out / "report.json", report)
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
    cli.add_argument("--family", action="append")
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
