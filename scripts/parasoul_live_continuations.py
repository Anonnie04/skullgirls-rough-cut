"""Compare the last two valid live guard switches through visible recovery.

Both standing and crouching guards are earned by the original paired jab.
The original stage publishes reserve availability after every point tick,
so a pending counter cannot create a second buffered regular-tag command.
"""

import argparse
from collections import Counter
import json
from pathlib import Path

import parasoul_counter_deadline as deadline
import parasoul_live_stunts as audit
import team_native_stage as stage


def cases():
    for base in deadline.cases():
        if base["boundary"] not in ("late33", "late34"):
            continue
        yield dict(base, selection_only=False,
                   keys=base["keys"] + [0] * (96 - len(base["keys"])),
                   enemy=base["enemy"] + [0] * (96 - len(base["enemy"])))


def dependencies(args, dump):
    hashes = audit.dependencies(args, dump)
    for module in (__file__, deadline.__file__, stage.__file__):
        path = Path(module)
        hashes[path.name] = audit.runner.filia.digest(path)
    return hashes


def original(oracle, case):
    updates = []

    def publish(native, point, reserves, player):
        result = stage.availability(native, point, reserves, player)
        updates.append(dict(tick=len(updates), **result))

    result = audit.original(oracle, case, team_stage=publish)
    result["team_updates"] = updates
    return result


def reached(case, native):
    when, slot = case["when"], case["slot"]
    rows, updates = native["frames"], native["team_updates"]
    return (native["selected"] == [[when, slot]] and native["handoff"] == when + 15
            and native["switch_path"] == [523, 532, 532, 532, 533]
            and native["branch"][:4] == [531, 524, 504, 504]
            and len(rows) == when + 45 and rows[-1]["active"] == slot
            and rows[-1]["move"] == 209 + slot
            and any(r["guarding"] and r["blocks"] == 1 for r in rows[:when])
            and rows[when]["stop"] == 0
            and all(r["life"] == 15500 and r["blocks"] in (0, 1) for r in rows)
            and len(updates) == when + 16
            and updates[when - 1]["point"] == 1
            and updates[when - 1]["available"] == [1, 1]
            and all(u["point"] == 0 and u["available"][slot - 1] == 0
                    for u in updates[when:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.add_argument("--limit", type=int)
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    audit.roster_native.install()
    trials = list(cases())[:args.limit]
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    digest, hashes = audit.runner.filia.digest(binary), dependencies(args, dump)
    actual, bounds = audit.host(binary, args.data, trials, visible=True)
    restored, restored_bounds = audit.host(binary, args.data, list(reversed(trials)), True, visible=True)
    if bounds != restored_bounds:
        raise ValueError("restoration changed launch environment")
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
            native = original(oracle, case)
            audit.runner.save(bank, audit.runner.encode(native))
        first = audit.first_difference(native["frames"], actual[ident], True)
        if native["launch"] != bounds.get(ident, {}):
            first = first or dict(launch=[native["launch"], bounds.get(ident, {})])
        if actual[ident] != restored[ident]:
            first = dict(rollback=True, first=first)
        result = dict(id=ident, status="different" if first else "matched" if reached(case, native) else "unreached",
                      first=first, checked=min(len(native["frames"]), len(actual[ident])),
                      reference_file=bank.relative_to(args.out).as_posix(),
                      reference_sha256=audit.runner.filia.digest(bank),
                      original=native, host=actual[ident])
        results.append(result)
        print(ident, result["status"], first or "", flush=True)
    if hashes != dependencies(args, dump) or digest != audit.runner.filia.digest(binary):
        raise RuntimeError("continuation dependencies changed")
    for filename, data in (("host.json", actual), ("restored.json", restored)):
        audit.runner.save(args.out / filename, audit.runner.encode(data))
    audit.runner.save(args.out / "inputs.jsonl", b"".join(audit.runner.encode(c) + b"\n" for c in trials))
    report = dict(character="parasoul", fixture="last-valid live guard-switch continuation",
                  cases=len(trials), full_panel=len(trials) == 64,
                  inputs_sha256=audit.runner.key(trials), simulator_sha256=digest,
                  reference_hashes=hashes, reference_key=key,
                  launch_source="original camera", host_launch=bounds,
                  team_availability_source="0058CE82..0058D05A + 0058D0CB..0058D1F9",
                  protocol="live-stunts-v2", comparison_fields=list(audit.VISIBLE),
                  diagnostic_fields=["blockstun", "raw_meter"],
                  restore_checked=True, order_checked=True,
                  host_sha256=audit.runner.filia.digest(args.out / "host.json"),
                  restored_sha256=audit.runner.filia.digest(args.out / "restored.json"),
                  counts=Counter(r["status"] for r in results),
                  checked=sum(r["checked"] for r in results), results=results)
    audit.runner.save(args.out / "report.json", audit.runner.encode(report))
    print(report["counts"], report["checked"], "ticks")
    return int(any(r["status"] != "matched" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())

