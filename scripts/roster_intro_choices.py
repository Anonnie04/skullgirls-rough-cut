"""Compare the six held loading buttons through the first authored entrance marker."""

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import zlib

from roster_intro_merge import check
from roster_intro_points import PointEntrance
from roster_intros import CHARACTERS, ROOT, native, points, runner
from roster_fast import FastRosterReference


FIELDS = ("move", "record", "ticks_left", "pose", "x", "y", "right", "scale", "a8", "a9", "signal")
BUTTONS = ("lp", "mp", "hp", "lk", "mk", "hk")


def route(scene, side, facing, mask, seed, markers):
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_EAX, UC_X86_REG_XMM4, UC_X86_REG_XMM5

    actor = scene.actor(0, scene.table, side, facing)
    n = scene.native
    cpu = n.cpu
    start, = [move for move in scene.table.moves if move["name"] == "IntroPose"]
    index = start["index"]
    check(scene.table.moves[index + 1]["name"] == "IntroPose_GetInput"
          and scene.table.moves[index + 2]["name"] == "IntroPose_Choice", "Unknown dispatcher")
    # Reuse the ordinary independent entrance actor and child machines.
    # The first record here is the pre-round pose, not the eventual clip.
    clips = scene.clips
    scene.clips = [start]
    stream = scene.turns(actor, side, 0, 64)
    try:
        next(stream)
    finally:
        scene.clips = clips
    actor.set(0x87, 1)
    n.put(0xC5EFE4, "I", seed)
    controller = n.entity + 0xA0000
    cpu.mem_write(controller, bytes(0x3000))
    n.put(controller + 0x1D4 + 12 * side, "I", actor.actor)
    advance = actor.advance
    actor.advance = lambda _: advance(mask if index <= actor.current <= index + 2 else 0)
    selected = actor.select

    def observe():
        record = selected()
        # Squigly Swing can reach its loop on the command tick.
        # Keep each actual x86 selection before the next rescan.
        markers.append((tick, actor.current, record))
        return record

    actor.select = observe
    for tick in range(64):
        # The original round controller reads the physical team and
        # active actor before setting the handoff signal.
        n.put(controller + 0x308, "f", tick)
        cpu.reg_write(UC_X86_REG_EDI, controller)
        cpu.reg_write(UC_X86_REG_EAX, 1)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        cpu.reg_write(UC_X86_REG_XMM5, 0x3F800000)
        n.run(0x59C622, 0x59C761)
        frame = next(stream)["body"]
        yield frame[:8] + [actor.slot(0xA8), actor.slot(0xA9), actor.slot(0x87)]
        # Painwheel names the cue-linked clip Electric_Start, Turn_Pose
        # or Jump_Pose. Follow the selected command's own link instead
        # of relying exclusively on the common _ForReal suffix.
        if actor.slot(0x87) == 2 and (actor.move in clips or actor.current > index + 2):
            return
    raise native.UnsupportedTransition("No active entrance in 64 ticks")


def measure(args, slug, path, sources):
    if path.is_file() and not args.fresh:
        result = json.loads(zlib.decompress(path.read_bytes()))
        check(result["sources"] == sources and result["character"] == slug
              and result["key"] == runner.key(result["cases"]), "Stale selector cache")
        return result
    oracle = FastRosterReference(args.exe, args.dump, args.data, args.modules)
    scene = (PointEntrance if slug in points.CHARACTERS else native.Entrance)(oracle, slug)
    dispatcher, = [m for m in scene.table.moves if m["name"] == "IntroPose_Choice"]
    cases = {}
    for side, facing in ((0, 1), (0, 0), (1, 1), (1, 0)):
        selections = ((9, "pp", 48), (8, "kk", 384)) if args.button_chords else tuple(
            (i, button, 16 << i) for i, button in enumerate(BUTTONS))
        for i, button, mask in selections:
            key = f"{slug}.p{side + 1}.{button}.{'r' if facing else 'l'}"
            links = [link["target"] for link in dispatcher["transitions"]
                     if link["condition"]["steps"][0]["buttons"][i] == 3]
            check(len(links) == 1, "Ambiguous command link " + key)
            rows, reason, markers = [], None, []
            try:
                rows.extend(route(scene, side, facing, mask, args.seed, markers))
            except native.UnsupportedTransition as error:
                reason = str(error)
            if not reason:
                check(rows and rows[-1][-1] == 2, "Incomplete signal " + key)
            cases[key] = dict(side=side, facing=facing, held=mask, seed=args.seed, command=links[0],
                              rows=rows, reason=reason, markers=markers)
    result = dict(sources=sources, character=slug, key=runner.key(cases), cases=cases)
    path.write_bytes(zlib.compress(json.dumps(result, allow_nan=False).encode()))
    return result


def run(args, slug, cases, folder, restore):
    commands = [slug]
    output = {name: [] for name in cases}
    for name, case in cases.items():
        count = max(1, len(case["rows"]))
        data = (name, case["side"], case["facing"], case["held"], case["seed"], count,
                min(6, count - 1) if restore else -1)
        commands.append(" ".join(map(str, data)))
    stream = ("\n".join(commands) + "\n").encode("ascii")
    raw = subprocess.check_output([args.host, args.data, "--roster-choice"], input=stream, timeout=500)
    tag = "restore" if restore else "normal"
    (folder / (tag + ".in")).write_bytes(stream)
    (folder / (tag + ".txt")).write_bytes(raw)
    for line in raw.decode("ascii").splitlines():
        key, tick, *numbers = line.split()
        check(int(tick) == len(output[key]) and len(numbers) == len(FIELDS), "Bad choice row")
        output[key].append(list(map(float, numbers)))
    check(all(len(v) == max(1, len(cases[k]["rows"])) for k, v in output.items()), "Truncated choices")
    return output


def result(key, case, actual, restored):
    first = None
    for tick, expected in enumerate(case["rows"]):
        diff = {field: [x, y] for field, x, y in zip(FIELDS, expected, actual[tick], strict=True)
                if not runner.filia.equal(x, y)}
        if diff:
            first = dict(tick=tick, diff=diff)
            break
    status = "different" if first or actual != restored else "unsupported" if case["reason"] else "matched"
    reached = any(move == case["command"] for _, move, _ in case["markers"])
    return dict(id=key, command=case["command"], original_command_seen=reached, status=status, first=first,
                checked=len(case["rows"]), reason=case["reason"], rollback=actual != restored)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--reference", type=Path)
    cli.add_argument("--measure-only", action="store_true")
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--seed", type=int, default=1)
    cli.add_argument("--button-chords", action="store_true",
                     help="Test the original two-punch and two-kick round-intro selectors")
    cli.add_argument("--character", action="append", choices=CHARACTERS)
    cli.add_argument("--dump", type=Path)
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = cli.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    args.host = args.build / ("intro-moves-test" + runner.EXT)
    check(0 <= args.seed <= 0xFFFFFFFF, "Invalid scene seed")
    digest = None if args.measure_only else runner.filia.digest(args.host)
    sources = runner.dependencies(args, args.dump)
    sources["choice_inputs"] = "chords" if args.button_chords else "single-buttons"
    for file in ("roster_intro_points", "roster_intro_native", "roster_anchors", "roster_intros",
                 "roster_entities", "roster_umbrella_intro", "roster_hunger", "roster_intro_choices"):
        path = ROOT / "scripts" / (file + ".py")
        sources[path.name] = runner.filia.digest(path)
    reports = {}
    counts = Counter()
    checked = 0
    for name in args.character or CHARACTERS:
        folder = args.out / name
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / (runner.key([name, args.seed, sources]) + ".z")
        if args.reference:
            check(not args.fresh and args.out.resolve() != args.reference.resolve(), "Use distinct inputs")
            path.write_bytes((args.reference / name / path.name).read_bytes())
        bank = measure(args, name, path, sources)
        cases = bank["cases"]
        check(len(cases) == (8 if args.button_chords else 24), "Incomplete selector bank")
        if args.measure_only:
            print(name, len(cases), Counter(c["reason"] for c in cases.values()), flush=True)
            continue
        a = run(args, name, cases, folder, False)
        b = run(args, name, cases, folder, True)
        rows = [result(key, case, a[key], b[key]) for key, case in cases.items()]
        summary = Counter(row["status"] for row in rows)
        checked += sum(row["checked"] for row in rows)
        counts.update(summary)
        reports[name] = summary
        report = dict(character=name, sources=sources, host=digest, results=rows, original=bank["key"])
        (folder / "report.json").write_bytes(runner.encode(report))
        print(name, dict(summary), flush=True)
    if args.measure_only:
        return 0
    check(digest == runner.filia.digest(args.host), "Host changed during comparison")
    total = dict(host=digest, characters=reports, counts=counts, frames=checked)
    (args.out / "report.json").write_bytes(runner.encode(total))
    print(dict(counts), checked)
    return int(counts["matched"] != sum(counts.values()))


if __name__ == "__main__":
    sys.exit(main())

