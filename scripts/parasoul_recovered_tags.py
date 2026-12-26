"""Measure ordinary tag selection on the first recovered guard tick.

This panel ends after the point record, before the original stage dispatch
rotates active roles. It certifies the command and visible first record,
not the later two-actor tag entrance/departure.
"""

import argparse
from collections import Counter
import json
from pathlib import Path

import parasoul_counter_deadline as deadline
import parasoul_live_continuations as continuation
import parasoul_live_stunts as audit
import team_native_stage as stage

FIELDS = ("tick", "meter", "guarding", "stop", "life", "blocks", "point_move", "point_pose")


def cases():
    for base in deadline.cases():
        if base["boundary"] == "recovered35":
            yield dict(base, selection_only=False, regular_expected=True)
        if base["boundary"] in ("last-stop", "late34", "recovered35"):
            yield dict(base, id=base["id"].replace(".100.", ".99."), meter=99,
                       selection_only=False, regular_expected=base["boundary"] == "recovered35")


def dependencies(args, dump):
    hashes = continuation.dependencies(args, dump)
    hashes[Path(__file__).name] = audit.runner.filia.digest(Path(__file__))
    return hashes


def original(oracle, case):
    table = oracle.table(case["character"])
    table.supported = set(table.supported) | {m["index"] for m in table.moves if m["name"].startswith("TagOut")}
    scene = oracle.collision
    create = scene.participants
    events, updates = [], []

    def participants(*args):
        pair = create(*args)
        point = pair[case["player"] - 1]
        select = point.select

        def measured():
            before, stun, stop = point.current, point.slot(0x35), point.slot(0x34)
            record = select()
            if point.current != before:
                events.append(dict(tick=len(updates), source=before, target=point.current,
                                   stun=stun, stop=stop))
            return record

        point.select = measured
        return pair

    def publish(native, point, reserves, player):
        values = stage.availability(native, point, reserves, player)
        updates.append(dict(tick=len(updates), request=point.slot(0x93), **values))

    scene.participants = participants
    try:
        result = audit.original(oracle, case, team_stage=publish)
    finally:
        scene.participants = create
    result.update(team_updates=updates, point_selections=events)
    return result


def reached(case, native):
    when, slot = case["when"], case["slot"]
    rows, updates = native["frames"], native["team_updates"]
    tag = case["regular_expected"]
    targets = [e["target"] for e in native["point_selections"] if e["tick"] == when]
    return (not native["selected"] and native["handoff"] is None
            and len(rows) == len(updates) == when + 1
            and any(r["guarding"] and r["blocks"] == 1 for r in rows[:when])
            and all(r["life"] == 15500 for r in rows)
            and rows[when]["meter"] == rows[when - 1]["meter"]
            and (updates[-1]["request"] == slot if tag else updates[-1]["request"] == 0)
            and (505 + slot - 1 in targets and 469 + slot in targets if tag else
                 all(t not in (470, 471, 505, 506) for t in targets))
            and (rows[-1]["point_move"] == 469 + slot if tag else rows[-1]["guarding"] == 1))


def difference(native, host):
    return audit.observed_difference([{k: r[k] for k in FIELDS} for r in native["frames"]],
                                     [{k: r[k] for k in FIELDS} for r in host])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.add_argument("--native-only", action="store_true")
    parser.add_argument("--limit", type=int)
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    audit.roster_native.install()
    trials = list(cases())[:args.limit]
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    hashes = dependencies(args, dump)
    key = audit.runner.key(dict(dependencies=hashes, inputs=trials))
    reference = args.out / ".reference" / key
    reference.mkdir(parents=True, exist_ok=True)
    digest = audit.runner.filia.digest(binary) if not args.native_only else None
    actual = restored = None
    if not args.native_only:
        actual, bounds = audit.host(binary, args.data, trials, visible=True, regular=True)
        restored, restored_bounds = audit.host(binary, args.data, list(reversed(trials)), True, visible=True, regular=True)
        if bounds or restored_bounds:
            raise ValueError("point-selection prefix unexpectedly reached an incoming entrance")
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
        first = None
        if actual is not None:
            first = difference(native, actual[ident])
            requested = native["team_updates"][-1]["request"]
            kind = 2 if case["regular_expected"] else 0
            if actual[ident][-1]["team_action"] != kind:
                first = first or dict(team_action=[kind, actual[ident][-1]["team_action"]])
            if actual[ident][-1]["slot"] != requested:
                first = first or dict(request=[requested, actual[ident][-1]["slot"]])
            if actual[ident] != restored[ident]:
                first = dict(rollback=True, first=first)
        status = "different" if first else "unreached" if not reached(case, native) else (
            "native-measured" if args.native_only else "matched")
        result = dict(id=ident, status=status, first=first, checked=len(native["frames"]),
                      reference_file=bank.relative_to(args.out).as_posix(),
                      reference_sha256=audit.runner.filia.digest(bank), original=native)
        if actual is not None:
            result["host"] = actual[ident]
        results.append(result)
        print(ident, status, first or "", flush=True)
    if hashes != dependencies(args, dump) or (digest is not None and digest != audit.runner.filia.digest(binary)):
        raise RuntimeError("recovered-tag dependencies changed")
    if actual is not None:
        for filename, data in (("host.json", actual), ("restored.json", restored)):
            audit.runner.save(args.out / filename, audit.runner.encode(data))
    audit.runner.save(args.out / "inputs.jsonl", b"".join(audit.runner.encode(c) + b"\n" for c in trials))
    report = dict(character="parasoul", fixture="recovered guard ordinary-tag point selection",
                  cases=len(trials), full_panel=len(trials) == 128,
                  inputs_sha256=audit.runner.key(trials), simulator_sha256=digest,
                  reference_hashes=hashes, reference_key=key,
                  phase="after point update, before active-role dispatch",
                  protocol="live-team-visible-v2", comparison_fields=list(FIELDS),
                  native_only=args.native_only, restore_checked=not args.native_only,
                  counts=Counter(r["status"] for r in results),
                  checked=sum(r["checked"] for r in results), results=results)
    if actual is not None:
        report.update(host_sha256=audit.runner.filia.digest(args.out / "host.json"),
                      restored_sha256=audit.runner.filia.digest(args.out / "restored.json"))
    audit.runner.save(args.out / "report.json", audit.runner.encode(report))
    print(report["counts"], report["checked"], "point-prefix ticks")
    return int(any(r["status"] not in ("matched", "native-measured") for r in results))


if __name__ == "__main__":
    raise SystemExit(main())

