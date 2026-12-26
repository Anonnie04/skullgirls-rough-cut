"""Compare legal Moai activation, firing, timed expiry and renewed control."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import double_moai_native

runner = double_moai_native.install()
ROOT = runner.ROOT
TICKS, RELEASE, JAB = 900, 750, 760


def require(ok, message):
    if not ok:
        raise ValueError(message)


def generated(source):
    selected = [c for c in source if any(token in c["id"] for token in
                                        (".s-gradiusmoai.super.", ".j-gradiusmoai.super."))]
    require(len(selected) == 16, "Expected sixteen frozen ground/air Moai controls")
    rows = []
    for original in selected:
        for variant in ("idle", "fire", "below"):
            frames = [list(pair) for pair in original["frames"]]
            frames.extend([0, 0] for _ in range(TICKS-len(frames)))
            side = original["player"]-1
            if variant == "fire":
                for tick in range(len(original["frames"]), RELEASE):
                    frames[tick][side] = 16
            frames[JAB][side] = 16
            key = original["id"].replace(".super.", ".moai-"+variant+".")
            row = dict(original, id=key, category="moai-"+variant, frames=frames)
            if variant == "below":
                meter = list(original["meter"])
                meter[side] = 499
                row.update(intent="reject", meter=meter, control_meter=500,
                           control_id=original["id"].replace(".super.", ".moai-idle."))
            rows.append(row)
    runner.validate(rows)
    require(len({c["id"] for c in rows}) == 48, "Duplicate Moai identity")
    return rows


def observations(case, frames):
    """Grade actual original outcomes without deriving them from host state."""
    side = "" if case["player"] == 1 else "p2_"
    move = lambda row: row[side+"move"]
    variant = case["category"].removeprefix("moai-")
    result = dict(variant=variant, jab=None, recovered=None, loop=None, expiry=None,
                  hits=frames[-1][side+"hits"] if frames else 0)
    if len(frames) != TICKS:
        return result, "Incomplete original timeline"
    if variant == "below":
        if any(218 <= move(row) <= 229 for row in frames):
            return result, "Original accepted Moai below five bars"
    else:
        entered = next((i for i, row in enumerate(frames) if move(row) == 219), None)
        loop = next((i for i, row in enumerate(frames) if move(row) == 222), None)
        if entered is None or loop is None:
            return result, "Original did not complete legal Moai activation"
        expiry = next((i for i in range(loop+1, JAB) if move(frames[i]) == 21), None)
        result.update(loop=loop, expiry=expiry)
        if expiry is None or expiry-loop != 480 or any(move(row) in (228, 229) for row in frames):
            return result, "Original did not complete natural 480-tick mode expiry"
        if variant == "fire" and not any(move(row) == 226 for row in frames):
            return result, "Original did not accept the held firing input"
    jab = next((i for i in range(JAB, len(frames)) if move(frames[i]) == 111), None)
    result["jab"] = jab
    if jab != JAB:
        return result, "Original did not accept the fresh post-mode jab"
    recovered = next((i for i in range(jab+1, len(frames)) if move(frames[i]) == 21), None)
    result["recovered"] = recovered
    if recovered is None or move(frames[-1]) != 21 or frames[-1][side+"holding"]:
        return result, "Original did not recover from the post-mode jab"
    return result, None


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, (json.dumps(value, indent=2, allow_nan=False)+"\n").encode())


def verify(args, cases, *, saved):
    binary = args.build/"filia-trace.exe"
    source = [json.loads(line) for line in args.source.read_bytes().splitlines()]
    require(cases == generated(source), "Changed input generation")
    raw = args.out/"raw/double"
    report = json.loads((raw/"report.json").read_bytes())
    require(report["simulator_sha256"] == runner.filia.digest(binary), "Changed host binary")
    require(report["reference_hashes"] == runner.dependencies(args, args.build/"skullgirls-foit-dump.exe", "double"),
            "Changed original dependencies")
    require(report["reference_key"] == runner.key(report["reference_hashes"]), "Changed reference identity")
    require(report["cases"] == len(cases) == len(report["results"]) == 48,
            "Incomplete Moai input matrix")
    require([json.loads(line) for line in (raw/"inputs.jsonl").read_bytes().splitlines()] == cases,
            "Changed submitted inputs")
    if saved:
        normal, restore = (json.loads((args.out/name).read_bytes()) for name in ("normal.json", "restore.json"))
    else:
        normal = runner.host(binary, args.data, cases, False)
        restore = runner.host(binary, args.data, cases, True)
        save(args.out/"normal.json", normal)
        save(args.out/"restore.json", restore)
    require(set(normal) == set(restore) == {c["id"] for c in cases}, "Missing saved host streams")
    base_cases = {c["id"]: c for c in source}
    base_report = json.loads(args.source.with_name("report.json").read_bytes())
    base_results = {r["id"]: r for r in base_report["results"]}
    recalculated, details, prefixes = [], [], 0
    for case, old in zip(cases, report["results"], strict=True):
        require(case["id"] == old["id"], "Changed result order")
        bank = args.cache/old["reference_bank"]/(runner.key(case)+".z")
        frames, reason = runner.read_trace(bank)
        row = runner.compare(case, normal[case["id"]], restore[case["id"]], frames, reason)
        row["reference_bank"] = old["reference_bank"]
        recalculated.append(row)
        outcome, error = observations(case, frames)
        record = dict(id=case["id"], status=row["status"], original_sha256=runner.filia.digest(bank),
                      **outcome)
        if error:
            record["outcome_error"] = error
            if record["status"] == "matched":
                record["status"] = "unreached"
        if case["category"] != "moai-below":
            source_id = case["id"].replace(".moai-idle.", ".super.").replace(".moai-fire.", ".super.")
            original_case, baseline = base_cases[source_id], base_results[source_id]
            prior, stop = runner.read_trace(args.cache/baseline["reference_bank"]/(runner.key(original_case)+".z"))
            require(not stop and case["frames"][:len(prior)] == original_case["frames"]
                    and frames[:len(prior)] == prior, "Changed frozen native prefix: "+case["id"])
            prefixes += len(prior)
            record.update(source=source_id, unchanged_prefix=len(prior))
        details.append(record)
    runner.check_controls(cases, recalculated)
    require(recalculated == report["results"], "Saved host/original comparisons do not reconstruct the report")
    require(report["counts"] == Counter(r["status"] for r in recalculated)
            and report["checked"] == sum(r["checked"] for r in recalculated)
            and report["frames"] == sum(len(c["frames"]) for c in cases)
            and report["rollback_differences"] == sum("rollback" in r for r in recalculated),
            "Inconsistent raw comparison totals")
    counts = Counter(r["status"] for r in details)
    result = dict(character="double", milestone="legal Moai expiry and renewed control", cases=len(cases),
                  ticks=sum(r["checked"] for r in recalculated), counts=dict(counts),
                  simulator_sha256=runner.filia.digest(binary), reference_key=report["reference_key"],
                  reference_hashes=report["reference_hashes"], input_sha256=runner.filia.digest(args.out/"inputs.jsonl"),
                  source_inputs_sha256=runner.filia.digest(args.source),
                  source_report_sha256=runner.filia.digest(args.source.with_name("report.json")),
                  fixture_sha256=runner.filia.digest(Path(__file__)),
                  normal_sha256=runner.filia.digest(args.out/"normal.json"),
                  restore_sha256=runner.filia.digest(args.out/"restore.json"),
                  preserved_prefix_ticks=prefixes,
                  rollback_differences=sum("rollback" in r for r in recalculated), results=details)
    if saved:
        require(json.loads((args.out/"report.json").read_bytes()) == result, "Changed Moai milestone report")
    else:
        save(args.out/"report.json", result)
    print(dict(counts), result["ticks"], "ticks;", prefixes, "frozen prefix ticks retained")
    return int(counts != {"matched": 48})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--source", type=Path, default=ROOT/"build/roster-full57/double/inputs.jsonl")
    cli.add_argument("--cache", type=Path, default=ROOT/"build/.roster-reference")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    cli.add_argument("--generate-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    args.out.mkdir(parents=True, exist_ok=True)
    cases = generated([json.loads(line) for line in args.source.read_bytes().splitlines()])
    inputs = args.out/"inputs.jsonl"
    if args.verify_only:
        require([json.loads(line) for line in inputs.read_bytes().splitlines()] == cases, "Changed saved inputs")
        return verify(args, cases, saved=True)
    runner.save(inputs, b"".join(runner.encode(c)+b"\n" for c in cases))
    if args.generate_only:
        return 0
    command = [sys.executable, "-B", ROOT/"scripts/double_moai_native.py", "--fast", "--jobs", "1",
               "--build", args.build, "--data", args.data, "--exe", args.exe, "--modules", args.modules,
               "--cache", args.cache, "--cases", inputs, "--out", args.out/"raw", "--batch", "8"]
    code = subprocess.call(command)
    require(code in (0, 1, 2), "Moai comparison failed to execute")
    return verify(args, cases, saved=False)


if __name__ == "__main__":
    raise SystemExit(main())
