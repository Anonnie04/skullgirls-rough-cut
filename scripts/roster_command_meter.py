"""Add independent meter observations to the frozen 48 command-grab streams.

The ordinary original bank is read-only. Every earlier observed field must
remain identical before the new team balances can be compared or reported.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import zlib

import roster_command_reference
import roster_native
import roster_point_extensions
import roster_point_projectile
from roster_capture_meter import transitions
from roster_status import gameplay_match, read_report

runner = roster_native.runner
ROOT = runner.ROOT
INPUTS = "17d736794cb260214c0da159f9f1bb5374cc47c3f1a0d1223a43d1fa79a0d36e"
CHARACTERS = ("umbrella", "cerebella", "fukua")
PHASE = ("00589530 meter cap after each actor animation, before contact; "
         "post-contact settled balances observed by the same original cap on a private copy")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def install():
    roster_native.install()
    for module in (roster_point_projectile, roster_point_extensions, roster_command_reference):
        if module not in runner.SCENE_FIXES:
            runner.SCENE_FIXES = (module, *runner.SCENE_FIXES)


def stage_meter(native, actor, *, observe=False):
    """Execute the original stage block; observation never changes live memory."""
    from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM2
    if observe:
        scratch = 0x20a1000  # mapped scratch beyond the fixture's viewport
        native.cpu.mem_write(scratch + 0x108, bytes(native.cpu.mem_read(actor + 0x108, 4)))
        actor = scratch
    raw = native.cpu.cpu
    saved = raw.context_save()
    try:
        native.cpu.reg_write(UC_X86_REG_ESI, actor)
        native.cpu.reg_write(UC_X86_REG_XMM2, 0)
        # This block loads the installed 500 constant at 008081A0 itself.
        native.run(0x589975, 0x5899a6)
        return struct.unpack("<f", native.cpu.mem_read(actor + 0x108, 4))[0]
    finally:
        raw.context_restore(saved)


def configure(oracle):
    fields, tick_stun = oracle.collision.extra_fields, oracle.collision.tick_stun
    oracle.command_raw_meters = []

    def stage(point):
        tick_stun(point)
        # 00589530 settles the actor before 005899F0 handles new contacts.
        stage_meter(point.native, point.actor)

    def observe(first, second):
        oracle.command_raw_meters.append([first.slot(0x42), second.slot(0x42)])
        return dict(fields(first, second), meter=stage_meter(first.native, first.actor, observe=True),
                    p2_meter=stage_meter(second.native, second.actor, observe=True))

    oracle.collision.tick_stun, oracle.collision.extra_fields = stage, observe


def read_playback(folder, name):
    return json.loads(zlib.decompress((folder / (name + ".z")).read_bytes()))


def retain_previous(previous, augmented, ident):
    check(len(previous) == len(augmented), ident + " changed original length")
    for tick, (old, fresh) in enumerate(zip(previous, augmented, strict=True)):
        check("meter" in fresh and "p2_meter" in fresh, ident + " missing original meter")
        check({key: fresh.get(key) for key in old} == old, f"{ident} changed earlier original tick {tick}")
        check(fresh.keys() == old.keys() | {"meter", "p2_meter"}, ident + " unexpected new observation")


def run(args):
    check(runner.filia.digest(args.cases) == INPUTS, "Changed frozen command inputs")
    cases = list(map(json.loads, args.cases.read_bytes().splitlines()))
    runner.validate(cases)
    check(len(cases) == 48 and sum(len(c["frames"]) for c in cases) == 19128, "Changed command scope")
    args.out.mkdir(parents=True, exist_ok=True)
    binary, dump = (args.build / name for name in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    simulator = runner.filia.digest(binary)
    check(args.originals.resolve() != (args.out / ".reference").resolve(), "Preserve ordinary originals")
    totals = Counter()
    reports = {}
    for slug in CHARACTERS:
        batch = [c for c in cases if c["character"] == slug]
        before = read_report(args.baseline, slug, batch)
        check(before is not None, "Missing previous command comparison for " + slug)
        sources = runner.dependencies(args, dump, slug)
        check(sources == before["reference_hashes"] and runner.key(sources) == before["reference_key"],
              slug + " changed original dependencies")
        sources = {**sources, Path(__file__).name: runner.filia.digest(Path(__file__)),
                   "roster_capture_meter.py": runner.filia.digest(Path(transitions.__code__.co_filename))}
        bank_key = runner.key(sources)
        bank = args.out / ".reference" / bank_key
        if not args.verify_only:
            bank.mkdir(parents=True, exist_ok=True)
        folder = args.out / slug
        if args.verify_only:
            direct, restored = read_playback(folder, "normal"), read_playback(folder, "restored")
        else:
            folder.mkdir(parents=True, exist_ok=True)
            direct, restored = (runner.host(binary, args.data, batch, restore) for restore in (False, True))
            for name, rows in (("normal", direct), ("restored", restored)):
                runner.save(folder / (name + ".z"), zlib.compress(runner.encode(rows)))
        results = []
        cached = 0
        for case, prior in zip(batch, before["results"], strict=True):
            ident = case["id"]
            check(prior["id"] == ident, "Previous command order changed")
            filename = runner.key(case) + ".z"
            original_file = args.originals / prior["reference_bank"] / filename
            earlier, stopped = runner.read_trace(original_file)
            check(not stopped and len(earlier) == len(case["frames"]), ident + " incomplete prior reference")
            fresh_file = bank / filename
            raw_file = bank / (filename + ".raw.z")
            if fresh_file.is_file() and raw_file.is_file():
                cached += 1
            else:
                check(not args.verify_only, "Missing supplemental original " + ident)
                if getattr(runner, "oracle", None) is None:
                    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                    configure(runner.oracle)
                runner.oracle.command_raw_meters = []
                runner.write_trace(runner.oracle, case, fresh_file)
                runner.save(raw_file, zlib.compress(runner.encode(runner.oracle.command_raw_meters)))
            native, reason = runner.read_trace(fresh_file)
            check(not reason, ident + " incomplete supplemental reference")
            retain_previous(earlier, native, ident)
            raw_meter = json.loads(zlib.decompress(raw_file.read_bytes()))
            check(len(raw_meter) == len(native), ident + " incomplete raw meter diagnostics")
            raw_changes = [[i, *pair] for i, pair in enumerate(raw_meter) if i == 0 or pair != raw_meter[i-1]]
            row = runner.compare(case, direct[ident], restored[ident], native, None)
            check(row.get("outcome_error") == prior.get("outcome_error"), ident + " changed original action grade")
            row.update(original_meter=transitions(native), host_meter=transitions(direct[ident]),
                       original_file=fresh_file.name, original_sha256=runner.filia.digest(fresh_file),
                       raw_original_meter=raw_changes, raw_sha256=runner.filia.digest(raw_file),
                       baseline_sha256=runner.filia.digest(original_file), original_status=prior["status"])
            results.append(row)
        counts = Counter(r["status"] for r in results)
        report = dict(character=slug, simulator_sha256=simulator, inputs_sha256=INPUTS,
                      observation_phase=PHASE,
                      baseline_report_sha256=runner.filia.digest(args.baseline / slug / "report.json"),
                      reference_key=bank_key, reference_hashes=sources, cases=len(batch),
                      frames=sum(len(c["frames"]) for c in batch),
                      checked=sum(r["checked"] for r in results), counts=counts,
                      rollback_differences=sum("rollback" in r for r in results), results=results)
        path = folder / "report.json"
        if args.verify_only:
            check(json.loads(path.read_bytes()) == report, "Changed saved meter comparison for " + slug)
        else:
            runner.save(path, runner.encode(report))
        reports[slug] = report
        totals.update(counts)
        print(slug, dict(counts), report["checked"], "ticks,", cached, "cached", flush=True)
    check(runner.filia.digest(binary) == simulator, "Host changed during comparison")
    summary = dict(simulator_sha256=simulator, inputs_sha256=INPUTS, cases=48, frames=19128,
                   observation_phase=PHASE,
                   counts=totals, checked=sum(r["checked"] for r in reports.values()),
                   rollback_differences=sum(r["rollback_differences"] for r in reports.values()),
                   reference_keys={slug: r["reference_key"] for slug, r in reports.items()})
    if args.verify_only:
        check(json.loads((args.out / "summary.json").read_bytes()) == summary, "Changed meter summary")
    else:
        runner.save(args.out / "summary.json", runner.encode(summary))
    print(dict(totals), summary["checked"], "meter-augmented ticks", flush=True)
    return int(not all(gameplay_match(row) for report in reports.values() for row in report["results"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cases", type=Path, default=ROOT / "build/agent-coverage/p16/commands/commands.jsonl")
    parser.add_argument("--baseline", type=Path, default=ROOT / "build/roster-first48/commands")
    parser.add_argument("--originals", type=Path, default=ROOT / "build/agent-coverage/p16/reference")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    args.fast = True
    install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
