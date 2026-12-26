"""Compare two late, funded Stunt Double commands through the original handoff."""

import argparse
from collections import Counter
import json
from pathlib import Path

import parasoul_live_stunts as audit
from filia_inventory import B, F, HP, HK, LP, MP, MK, mirror


def cases():
    for base in audit.cases():
        if base["meter"] != 100:
            continue
        for when in (31, 32):
            chord = MP | MK if base["slot"] == 1 else HP | HK
            keys = [B] * when + [F | chord] + [0] * (95 - when)
            enemy = [0] * 4 + [LP] + [0] * 91
            if not base["right"]:
                keys, enemy = [mirror(m) for m in keys], [mirror(m) for m in enemy]
            yield dict(base, id=base["id"].replace(".live-stunt-", f".late{when}-stunt-"),
                       keys=keys, enemy=enemy, when=when)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--visible", action="store_true")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    audit.roster_native.install()
    trials = list(cases())[:args.limit]
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    digest = audit.runner.filia.digest(binary)
    hashes = audit.dependencies(args, dump)
    hashes[Path(__file__).name] = audit.runner.filia.digest(Path(__file__))
    actual, bounds = audit.host(binary, args.data, trials, visible=args.visible)
    restored, restored_bounds = audit.host(binary, args.data, list(reversed(trials)), True, visible=args.visible)
    if bounds != restored_bounds:
        raise ValueError("restoration changed late launch bounds")
    key = audit.runner.key(dict(dependencies=hashes, inputs=trials))
    reference = args.out / ".reference" / key
    reference.mkdir(parents=True, exist_ok=True)
    oracle = audit.FastRosterReference(args.exe, dump, args.data, args.modules)
    results = []
    for case in trials:
        ident = case["id"]
        bank = reference / (audit.runner.key(case) + ".json")
        if bank.is_file():
            native = json.loads(bank.read_bytes())
        else:
            native = audit.original(oracle, case)
            audit.runner.save(bank, audit.runner.encode(native))
        first = audit.first_difference(native["frames"], actual[ident], args.visible)
        if native["launch"] != bounds.get(ident, {}):
            first = first or dict(launch=[native["launch"], bounds.get(ident, {})])
        if actual[ident] != restored[ident]:
            first = dict(rollback=True, first=first)
        when, slot = case["when"], case["slot"]
        reached = (native["selected"] == [[when, slot]] and native["handoff"] == when + 15
                   and native["switch_path"] == [523, 532, 532, 532, 533]
                   and native["branch"][:4] == [531, 524, 504, 504]
                   and native["frames"][-1]["move"] == 209 + slot
                   and native["frames"][-1]["active"] == slot
                   and any(r["blocks"] == 1 and r["guarding"] for r in native["frames"][:when])
                   and native["frames"][when]["stop"] == 0
                   and all(r["life"] == 15500 and r["blocks"] in (0, 1) for r in native["frames"]))
        result = dict(id=ident, status="different" if first else "matched" if reached else "unreached",
                      first=first, checked=min(len(native["frames"]), len(actual[ident])),
                      reference_file=bank.relative_to(args.out).as_posix(),
                      reference_sha256=audit.runner.filia.digest(bank),
                      original=native, host=actual[ident])
        results.append(result)
        print(ident, result["status"], first or "", flush=True)
    hashes_now = audit.dependencies(args, dump)
    hashes_now[Path(__file__).name] = audit.runner.filia.digest(Path(__file__))
    if hashes != hashes_now or digest != audit.runner.filia.digest(binary):
        raise RuntimeError("late guard-switch dependencies changed")
    for filename, data in (("host.json", actual), ("restored.json", restored)):
        audit.runner.save(args.out / filename, audit.runner.encode(data))
    audit.runner.save(args.out / "inputs.jsonl", b"".join(audit.runner.encode(c)+b"\n" for c in trials))
    report = dict(character="parasoul", fixture="late live guard-switch handoff", cases=len(trials),
                  full_panel=len(trials) == 32, inputs_sha256=audit.runner.key(trials),
                  simulator_sha256=digest, reference_hashes=hashes, reference_key=key,
                  launch_source="original camera", host_launch=bounds,
                  protocol="live-stunts-v2" if args.visible else "live-stunts-v1",
                  comparison_fields=list(audit.VISIBLE if args.visible else audit.OBSERVED),
                  diagnostic_fields=["blockstun", "raw_meter"], restore_checked=True, order_checked=True,
                  host_sha256=audit.runner.filia.digest(args.out / "host.json"),
                  restored_sha256=audit.runner.filia.digest(args.out / "restored.json"),
                  counts=Counter(r["status"] for r in results), checked=sum(r["checked"] for r in results),
                  results=results)
    audit.runner.save(args.out / "report.json", audit.runner.encode(report))
    print(report["counts"], report["checked"], "ticks")
    return int(any(r["status"] != "matched" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
