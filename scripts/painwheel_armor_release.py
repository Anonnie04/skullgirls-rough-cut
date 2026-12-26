"""Check held-release and blocked-charge controls around the Painwheel armor correction."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import zlib

import painwheel_armor as armor
from filia_inventory import B, F, HP

runner = armor.runner


def cases():
    for source in armor.cases():
        if source["family"] not in ("guard-0", "unopposed"):
            continue
        c = deepcopy(source)
        actor, enemy = c["player"]-1, 2-c["player"]
        kind = "release-held42" if source["family"] == "guard-0" else "charged-block"
        c["control"] = kind
        c["id"] = c["id"].replace("armor-"+source["family"], "armor-"+kind)
        if kind == "release-held42":
            c["frames"][42][actor] = c["frames"][43][actor] = 0
        else:
            backward = F if c["facing_right"] == (c["player"] == 1) else B
            for tick in range(39, 120):
                c["frames"][tick][enemy] = backward
        yield c


def witness(c, ref):
    if c["control"] == "release-held42":
        return armor.outcome(c, ref)
    rows = ref["frames"]
    if ref["reason"] or len(rows) != len(c["frames"]):
        return dict(positive=False, reason="incomplete original")
    pre, other = ("", "p2_") if c["player"] == 1 else ("p2_", "")
    end = rows[-1]
    entered = any(r[pre+"move"] == 117 for r in rows)
    recovered = (end[pre+"move"] == 21 and end[other+"move"] == (21 if c["opponent"] == "painwheel" else 20)
                 and not any(end[p+k] for p in (pre, other) for k in ("stop", "y", "vy", "holding")))
    positive = (entered and recovered and end[pre+"blocked"] == 1 and not end[pre+"hits"]
                and not end[other+"hits"] and not end[other+"blocked"])
    return dict(positive=bool(positive), entered=entered, recovered=bool(recovered),
                blocks=end[pre+"blocked"], hits=end[pre+"hits"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--baseline", type=Path, required=True)
    cli.add_argument("--previous", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=armor.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=armor.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=armor.ROOT / "output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    armor.roster_native.install()
    trials = list(cases())
    runner.validate(trials)
    sources = armor.sources(args)
    sources[Path(__file__).name] = runner.filia.digest(Path(__file__))
    cache = armor.ROOT / "build/agent-painwheel/release-original" / runner.key(sources)
    cache.mkdir(parents=True, exist_ok=True)
    originals, files, oracle, pair = {}, {}, None, None
    for c in trials:
        path = cache / (runner.key(c)+".z")
        if not path.exists():
            if args.verify_only:
                raise ValueError("Missing original " + c["id"])
            if oracle is None:
                runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
                oracle = runner.oracle
                pair = armor.armor.configure(oracle)
                fields = oracle.collision.extra_fields
                oracle.collision.extra_fields = lambda first, second: {
                    **fields(first, second), "meter": first.slot(0x42), "p2_meter": second.slot(0x42)}
            original = armor.measure(oracle, pair, c)
            runner.save(path, zlib.compress(runner.encode(dict(case=c, original=original))))
        bank = json.loads(zlib.decompress(path.read_bytes()))
        if bank["case"] != c:
            raise ValueError("Unrelated original " + c["id"])
        originals[c["id"]] = bank["original"]
        files[c["id"]] = dict(path=path.as_posix(), sha256=runner.filia.digest(path))
    doc = dict(inputs=runner.key(trials), sources=sources, reference_key=cache.name, original_files=files, builds={})
    for label, build in (("candidate", args.build), ("baseline", args.baseline), ("previous", args.previous)):
        binary = build / "filia-trace.exe"
        host_file = args.out / (label+"-host.json")
        if args.verify_only:
            playback = json.loads(host_file.read_bytes())
        else:
            playback = dict(ordinary=runner.host(binary, args.data, trials, False),
                            restored=runner.host(binary, args.data, trials, True),
                            reverse=runner.host(binary, args.data, list(reversed(trials)), False))
            armor.save(host_file, playback)
        expected = {c["id"] for c in trials}
        if any(set(p) != expected for p in playback.values()):
            raise ValueError("Incomplete control playback " + label)
        results = []
        for c in trials:
            key = c["id"]
            ref = originals[key]
            row = runner.compare(c, playback["ordinary"][key], playback["restored"][key], ref["frames"], ref["reason"])
            row["witness"] = witness(c, ref)
            if playback["ordinary"][key] != playback["reverse"][key]:
                row["order_difference"] = True
                row["status"] = "different"
            if row["status"] == "matched" and not row["witness"]["positive"]:
                row["status"] = "unreached"
            results.append(row)
        doc["builds"][label] = dict(binary_sha256=runner.filia.digest(binary), host_sha256=runner.filia.digest(host_file),
                                    cases=len(trials), checked=sum(r["checked"] for r in results),
                                    counts=dict(armor.Counter(r["status"] for r in results)), results=results)
    path = args.out / "report.json"
    if args.verify_only:
        if json.loads(path.read_bytes()) != doc:
            raise ValueError("Changed release-control report")
    else:
        armor.save(path, doc)
    for key, row in doc["builds"].items():
        print(key, row["counts"], row["checked"], "ticks")
        for result in row["results"]:
            if result["status"] != "matched":
                first = result.get("first") or {}
                print(result["id"], result["status"], first.get("tick"), first.get("differences"), result["witness"])
    return int(doc["builds"]["candidate"]["counts"] != {"matched": len(trials)})


if __name__ == "__main__":
    raise SystemExit(main())
