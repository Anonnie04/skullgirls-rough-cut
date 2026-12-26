"""Compare the actual offscreen counter decision at thaw and guard recovery."""

import argparse
from collections import Counter
import json
from pathlib import Path

import parasoul_live_stunts as audit
from filia_inventory import B, D, F, HP, HK, LP, MP, MK, mirror


def cases():
    for base in audit.cases():
        if base["meter"] != 100:
            continue
        for stance, guard in (("standing", B), ("crouching", B | D)):
            for label, when in (("last-stop", 18 if base["opponent"] == "parasoul" else 16),
                                ("late33", 33), ("late34", 34), ("recovered35", 35)):
                chord = MP | MK if base["slot"] == 1 else HP | HK
                keys = [guard] * when + [F | chord]
                enemy = [0] * 4 + [LP] + [0] * (when - 4)
                if not base["right"]:
                    keys, enemy = [mirror(m) for m in keys], [mirror(m) for m in enemy]
                yield dict(base, id=base["id"].replace(".live-stunt-", f".{stance}-{label}-stunt-"),
                           keys=keys, enemy=enemy, when=when, stance=stance, selection_only=True,
                           boundary=label)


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
    key = audit.runner.key(dict(dependencies=hashes, inputs=trials))
    reference = args.out / ".reference" / key
    reference.mkdir(parents=True, exist_ok=True)
    actual, bounds = audit.host(binary, args.data, trials, visible=True, regular=True)
    restored, restored_bounds = audit.host(binary, args.data, list(reversed(trials)), True, visible=True, regular=True)
    if bounds or restored_bounds:
        raise ValueError("counter decision fixture unexpectedly reached an entrance")
    oracle = audit.FastRosterReference(args.exe, dump, args.data, args.modules)
    results = []
    for case in trials:
        ident, when = case["id"], case["when"]
        bank = reference / (audit.runner.key(case) + ".json")
        if bank.is_file():
            native = json.loads(bank.read_bytes())
        else:
            native = audit.original(oracle, case)
            audit.runner.save(bank, audit.runner.encode(native))
        expected = native["decision"]
        selected = [[int(r["tick"]), int(r["slot"])] for r in actual[ident] if r["team_action"] == 1][:1]
        row = actual[ident][when]
        differences = {}
        if selected != expected["selected"]:
            differences["selection"] = [expected["selected"], selected]
        if not audit.runner.filia.equal(expected["meter"], row["meter"]):
            differences["meter"] = [expected["meter"], row["meter"]]
        if actual[ident] != restored[ident]:
            differences["rollback"] = True
        native_target = [] if case["boundary"] == "recovered35" else [[when, case["slot"]]]
        reached = (expected["selected"] == native_target and len(native["frames"]) == when
                   and any(r["blocks"] == 1 and r["guarding"] for r in native["frames"])
                   and expected["stop"] == (1 if case["boundary"] == "last-stop" else 0)
                   and ((expected["stun"] == 0) == (case["boundary"] == "recovered35")))
        result = dict(id=ident, status="different" if differences else "matched" if reached else "unreached",
                      differences=differences, native=native, host_selected=selected, host=actual[ident],
                      reference_file=bank.relative_to(args.out).as_posix(),
                      reference_sha256=audit.runner.filia.digest(bank))
        results.append(result)
        print(ident, result["status"], differences or "", flush=True)
    now = audit.dependencies(args, dump)
    now[Path(__file__).name] = audit.runner.filia.digest(Path(__file__))
    if hashes != now or digest != audit.runner.filia.digest(binary):
        raise RuntimeError("counter deadline dependencies changed")
    for filename, data in (("host.json", actual), ("restored.json", restored)):
        audit.runner.save(args.out / filename, audit.runner.encode(data))
    audit.runner.save(args.out / "inputs.jsonl", b"".join(audit.runner.encode(c)+b"\n" for c in trials))
    report = dict(character="parasoul", fixture="live counter selector deadline", cases=len(trials),
                  full_panel=len(trials) == 128, inputs_sha256=audit.runner.key(trials),
                  simulator_sha256=digest, reference_hashes=hashes, reference_key=key,
                  protocol="live-team-visible-v2", selection_field="team_action == 1 (pending guard)",
                  restore_checked=True, order_checked=True,
                  host_sha256=audit.runner.filia.digest(args.out / "host.json"),
                  restored_sha256=audit.runner.filia.digest(args.out / "restored.json"),
                  counts=Counter(r["status"] for r in results),
                  prefix_ticks=sum(len(r["native"]["frames"]) for r in results),
                  decisions=len(results), results=results)
    audit.runner.save(args.out / "report.json", audit.runner.encode(report))
    print(report["counts"], report["prefix_ticks"], "native prefix ticks,", len(results), "counter decisions")
    return int(any(r["status"] != "matched" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
