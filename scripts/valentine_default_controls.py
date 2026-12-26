"""Independent original controls for Valentine's default-suite starting context."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, D, LP, LK, MP, mirror
import roster_native
from roster_status import gameplay_match
from filia_reference import UnsupportedTransition

runner = roster_native.runner


def mixed_case(self, case):
    """Bind the explicitly measured default-suite opponent on this process only."""
    if case.get("requires") or "recovery_source" in case:
        raise UnsupportedTransition("default jab controls have no prepared state")
    if (case["character"], case["opponent"]) != ("valentine", "parasoul") or case["player"] not in (1, 2):
        raise ValueError("Expected the declared Valentine/Parasoul control")
    names = ("valentine", "parasoul") if case["player"] == 1 else ("parasoul", "valentine")
    self.collision.sides = tuple(self.table(name) for name in names)
    self.collision.meter = case.get("meter", (500, 500))
    self.native.put(0xc5efe4, "I", 0)
    p1, p2 = zip(*case["frames"], strict=True)
    yield from self.run(p1, p2_inputs=p2, right=case["facing_right"], gap=case["gap"], x=case.get("x"))


def cases():
    for gap in (120, 1300):
        for player in (1, 2):
            for right in (True, False):
                keys = [0] * 4 + [LP] + [0] * 125
                frames = [[key, 0] if player == 1 else [0, key] for key in keys]
                if right != (player == 1):
                    frames = [[mirror(a), mirror(b)] for a, b in frames]
                yield dict(id=f"valentine.vs-parasoul.p{player}.default-jab-{gap}.contact.{'r' if right else 'l'}",
                           character="valentine", opponent="parasoul", player=player,
                           facing_right=right, gap=gap, meter=[500, 500], category="contact",
                           intent="hit" if gap == 120 else "miss", requires="", expected_move=119,
                           frames=frames)
    for target, buttons in ((187, LP | LK), (237, LP | MP)):
        for player in (1, 2):
            for right in (True, False):
                keys = [0] * 4 + [D, D | B, B | buttons] + [0] * 1600
                frames = [[key, 0] if player == 1 else [0, key] for key in keys]
                if right != (player == 1):
                    frames = [[mirror(a), mirror(b)] for a, b in frames]
                yield dict(id=f"valentine.vs-parasoul.p{player}.default-surgery-{target}.capture.{'r' if right else 'l'}",
                           character="valentine", opponent="parasoul", player=player,
                           facing_right=right, gap=100, meter=[500, 500], category="capture",
                           intent="throw", requires="", expected_move=target, frames=frames)


def observations(case, rows):
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    return dict(entry=next((r["tick"] for r in rows if r[who + "move"] == case["expected_move"]), None),
                hits=rows[-1][who + "hits"], damage=15500-rows[-1][other + "life"],
                final_moves=[rows[-1][prefix + "move"] for prefix in (who, other)],
                captured=any(r[who+"holding"] for r in rows),
                released=not rows[-1][who+"holding"],
                first_damage=next((r["tick"] for r in rows if r[other+"life"] < 15500), None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    args.fast = True
    roster_native.install()
    runner.RosterReference.run_case = mixed_case
    # This explicit original-backed fixture concerns the default suite's
    # Parasoul opponent. It does not broaden the historical survey policy.
    runner.VERIFIED_OPPONENTS = (*runner.VERIFIED_OPPONENTS, "parasoul")
    batch = list(cases())
    runner.validate(batch)
    binary, dump = (args.build / name for name in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    host_hash = runner.filia.digest(binary)
    sources = runner.dependencies(args, dump, "valentine")
    sources[Path(__file__).name] = runner.filia.digest(Path(__file__))
    bank = args.cache / runner.key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.verify_only:
        saved = json.loads(zlib.decompress((args.out / "inputs.z").read_bytes()))
        if saved != batch:
            raise ValueError("Changed jab controls")
        normal, restored = (json.loads(zlib.decompress((args.out / (name + ".z")).read_bytes()))
                            for name in ("normal", "restored"))
    else:
        normal, restored = (runner.host(binary, args.data, batch, restore) for restore in (False, True))
        for name, value in (("inputs", batch), ("normal", normal), ("restored", restored)):
            runner.save(args.out / (name + ".z"), zlib.compress(runner.encode(value)))
    results = []
    for case in batch:
        path = bank / (runner.key(case) + ".z")
        if not path.exists():
            if args.verify_only:
                raise ValueError("Missing original " + case["id"])
            if getattr(runner, "oracle", None) is None:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
            runner.write_trace(runner.oracle, case, path)
        frames, reason = runner.read_trace(path)
        row = runner.compare(case, normal[case["id"]], restored[case["id"]], frames, reason)
        row.update(original=observations(case, frames) if frames else None,
                   original_file=path.as_posix(), original_sha256=runner.filia.digest(path))
        results.append(row)
        print(case["id"], row["status"], row["original"], flush=True)
    if host_hash != runner.filia.digest(binary):
        raise ValueError("Host changed during jab comparison")
    report = dict(scope="Valentine legal jab controls at the unchanged default-suite gap",
                  simulator_sha256=host_hash, reference_hashes=sources, reference_key=runner.key(sources),
                  inputs_key=runner.key(batch), cases=len(batch), counts=Counter(r["status"] for r in results),
                  checked=sum(r["checked"] for r in results), frames=sum(len(c["frames"]) for c in batch),
                  rollback_differences=sum("rollback" in r for r in results), results=results)
    target = args.out / "report.json"
    if args.verify_only:
        if json.loads(target.read_bytes()) != report:
            raise ValueError("Saved default-control report changed")
    else:
        runner.save(target, runner.encode(report))
    return int(not all(gameplay_match(r) for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
