"""Compare real Circuit Breaker activation and its air-dash input branches."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import inspect
import json
from pathlib import Path
import sys
import zlib

from filia_inventory import B, F, D, U, LP, MP, mirror
import roster_native
from roster_first_pass import save_json, save_rows
from roster_status import gameplay_match

runner = roster_native.runner
ROOT = runner.ROOT
FLAG29 = dict(window=1, buffer=0, flags=4, steps=[dict(
    directions=[9, 10, 10], buttons=[10]*15, hold=0, invert=False,
    tests=[[21, True, [32, 1105723392], [0, 0], [0, 0]]])], reject=None)


def cases():
    for active, phase in ((True, "takeoff"), (True, "rise"), (True, "fall"), (False, "fall")):
        for backward in (False, True):
            for buttons in (False, True):
                direction = B if backward else F
                jump = 307
                when = jump + {"takeoff": 4, "rise": 6, "fall": 14}[phase]
                keys = [0]*430
                if active:
                    keys[4:7] = [D, D|B, B|LP|MP]
                keys[jump:jump+4] = [U]*4
                if buttons:
                    keys[when] = direction|LP|MP
                else:
                    keys[when-2:when+1] = [direction, 0, direction]
                target = (103 if backward else 102) if phase != "fall" else (100 if backward else 97)
                label = f"circuit-{'on' if active else 'off'}-{phase}-{'back' if backward else 'forward'}-{'pp' if buttons else 'tap'}"
                for opponent in ("robofortune", "filia"):
                    for player in (1, 2):
                        for right in (True, False):
                            frames = [[key, 0] if player == 1 else [0, key] for key in keys]
                            if right != (player == 1):
                                frames = [[mirror(a), mirror(b)] for a, b in frames]
                            yield dict(id=f"robofortune.vs-{opponent}.p{player}.{label}.movement.{'r' if right else 'l'}",
                                       character="robofortune", opponent=opponent, player=player,
                                       facing_right=right, gap=1300, meter=[500, 500], requires="", intent="move",
                                       category="movement", source=74 if phase != "fall" else 89,
                                       primary_target=target, expected_move=101 if backward else 99,
                                       circuit_active=active, command_tick=when, frames=frames)


class _Terminal(Exception):
    pass


def original(oracle, case):
    """Observe the real child and owner; never assign a Circuit Breaker flag."""
    scene = oracle.collision
    create = scene.participants
    frames, witness, events, terminals = [], [], [], []

    def participants(*args):
        # The ordinary spawn fixture can replay from reset to establish its
        # shared RNG seed. Keep witnesses from that final original playback.
        witness.clear(); events.clear(); terminals.clear()
        pair = create(*args)
        point = pair[case["player"]-1]
        manager = point.spawn_objects
        publish, select, spawn = manager.publish, point.select, manager.spawn

        def birth(carrier, request):
            body = spawn(carrier, request)
            if body is not None and body.child == 0:
                apply, tick = body.apply_frame, body.tick

                def terminal(frame, *, variant=False):
                    apply(frame, variant=variant)
                    if body.dead:
                        # AirDash_Jet_Loop's tick override sets both 3A and
                        # destroy. Destruction ends this actor update before
                        # the next immediate scan, as in the intro adapter.
                        terminals.append(dict(tick=len(witness), child=0, move=body.current))
                        raise _Terminal

                def update():
                    try:
                        tick()
                    except _Terminal:
                        pass

                body.apply_frame, body.tick = terminal, update
            return body

        def selected():
            previous = point.current
            record = select()
            if previous != point.current:
                events.append([len(witness), previous, point.current])
            return record

        def observed(row):
            publish(row)
            timer = [dict(child=57, move=body.current, remaining=body.slot(0xa8))
                     for body in manager.live if body.child == 57]
            witness.append(dict(tick=row["tick"], move=point.current, dashes=point.slot(0x7d),
                                flag29=point.matches(FLAG29), timer=timer))

        manager.spawn, manager.publish, point.select = birth, observed, selected
        return pair

    scene.participants = participants
    reason = None
    try:
        frames.extend(oracle.run_case(case))
    except Exception as error:
        reason = type(error).__name__ + ": " + str(error)
    finally:
        scene.participants = create
    return dict(frames=frames, witness=witness, selections=events, terminals=terminals, reason=reason)


def outcome(case, native):
    rows = native["witness"]
    if native["reason"] or len(rows) != len(case["frames"]) or len(native["frames"]) != len(rows):
        return "Incomplete original point and timer observations"
    if [row["tick"] for row in rows] != list(range(len(rows))):
        return "Noncontiguous activation witnesses"
    tick = case["command_tick"]
    entries = [e for e in native["selections"] if e[2] == case["primary_target"]]
    if rows[-1]["move"] != 21:
        return "The original did not finish recovery to Stand"
    if case["circuit_active"]:
        if not any(event[0] == 6 and event[2] == 195 for event in native["selections"]):
            return "The actual input did not enter Circuit Breaker"
        if any(row["timer"] or row["flag29"] for row in rows[:151]):
            return "Timer or mode flag appeared before the authored spawn"
        if not rows[151]["timer"] or rows[151]["timer"][0]["remaining"] != 900 or not rows[151]["flag29"]:
            return "The actual Circuit Breaker child did not initialize mode"
        before = rows[tick-1]
        if not before["flag29"] or len(before["timer"]) != 1 or before["timer"][0]["remaining"] <= 0 or before["dashes"] != 1:
            return "Dash did not start with a live timer and remaining dash"
        visible = [e[0] for e in native["selections"] if e[0] >= tick and e[2] == case["expected_move"]]
        if not any(e[0] == tick for e in entries) or not visible or rows[visible[0]]["dashes"] != 0:
            return "The original did not select and spend the requested air dash"
        if case["expected_move"] == 99 and not native["terminals"]:
            return "Jet recovery did not reach its authored terminal record"
    elif (any(row["timer"] or row["flag29"] for row in rows)
          or any(97 <= event[2] <= 103 for event in native["selections"])):
        return "Inactive control unexpectedly enabled an air dash"
    return None


def grade(case, native, normal, restored):
    row = runner.compare(case, normal, restored, native["frames"], native["reason"])
    problem = outcome(case, native)
    row.update(activation_error=problem, native=runner.key(native))
    if problem and gameplay_match(row):
        row["status"] = "unreached"
    return row


def sources(args):
    values = runner.dependencies(args, args.build / "skullgirls-foit-dump.exe", "robofortune")
    # Grading and saved-report validation do not feed the original. Bind
    # the actual reference callback and its constants independently.
    values["robofortune_circuit_original"] = runner.key(dict(
        callback=inspect.getsource(original), flag29=FLAG29, terminal=inspect.getsource(_Terminal)))
    return values


def _worker(exe, dump, data, modules):
    roster_native.install()
    runner.init_oracle(exe, dump, data, modules, True)


def _measure(task):
    case, path = task
    native = original(runner.oracle, case)
    runner.save(path, zlib.compress(runner.encode(native)))
    return case["id"], native["reason"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--verify-only", action="store_true")
    cli.add_argument("--jobs", type=int, default=2)
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    args.out.mkdir(parents=True, exist_ok=True)
    cohort = list(cases())
    runner.validate(cohort)
    identity = sources(args)
    bank_key = runner.key(identity)
    bank = (args.cache or args.out / ".reference") / bank_key
    bank.mkdir(parents=True, exist_ok=True)
    binary = args.build / "filia-trace.exe"
    digest = runner.filia.digest(binary)
    if args.verify_only:
        if list(map(json.loads, (args.out / "inputs.jsonl").read_bytes().splitlines())) != cohort:
            raise ValueError("Changed input cohort")
        normal = json.loads((args.out / "host.json").read_bytes())
        restored = json.loads((args.out / "restored.json").read_bytes())
    else:
        save_rows(args.out / "inputs.jsonl", cohort)
        normal = runner.host(binary, args.data, cohort, False)
        restored = runner.host(binary, args.data, cohort, True)
        save_json(args.out / "host.json", normal)
        save_json(args.out / "restored.json", restored)
    missing = [(case, bank / (runner.key(case)+".z")) for case in cohort
               if not (bank / (runner.key(case)+".z")).is_file()]
    if missing:
        if args.verify_only:
            raise ValueError("Missing original bank")
        with ProcessPoolExecutor(max_workers=args.jobs, initializer=_worker,
                                 initargs=(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules)) as pool:
            for index, (ident, reason) in enumerate(pool.map(_measure, missing)):
                if reason:
                    print(ident, reason, flush=True)
                if (index+1)%8 == 0:
                    print(index+1, "original controls measured", flush=True)
    results = []
    for index, case in enumerate(cohort):
        path = bank / (runner.key(case)+".z")
        if path.exists():
            native = json.loads(zlib.decompress(path.read_bytes()))
        row = grade(case, native, normal[case["id"]], restored[case["id"]])
        row["reference_sha256"] = runner.filia.digest(path)
        results.append(row)
        if (index+1)%8 == 0:
            print(index+1, dict(Counter(r["status"] for r in results)), flush=True)
    report = dict(character="robofortune", simulator_sha256=digest, reference_hashes=identity,
                  reference_key=bank_key, inputs_sha256=runner.key(cohort), cases=len(cohort),
                  frames=sum(len(c["frames"]) for c in cohort), checked=sum(r["checked"] for r in results),
                  counts=Counter(r["status"] for r in results), results=results,
                  active_cases=sum(c["circuit_active"] for c in cohort),
                  inactive_controls=sum(not c["circuit_active"] for c in cohort),
                  rollback_differences=sum("rollback" in r for r in results),
                  host_sha256=runner.filia.digest(args.out / "host.json"),
                  restored_sha256=runner.filia.digest(args.out / "restored.json"))
    if digest != runner.filia.digest(binary) or identity != sources(args):
        raise ValueError("Dependencies changed during replay")
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Changed saved report")
    else:
        save_json(args.out / "report.json", report)
    print(dict(report["counts"]), report["checked"], "point ticks", flush=True)
    return int(any(not gameplay_match(row) or row["activation_error"] for row in results))


if __name__ == "__main__":
    sys.exit(main())
