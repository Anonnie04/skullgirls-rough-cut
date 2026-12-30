"""Compare Fukua's two win poses, completion signal and footstep triggers to the installed x86 routines.

This is a body and event-command comparison on a stationary stage. It does
not render audio or compare the Drill pose's cosmetic child sprites.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from filia_reference import _Viewport
from roster_intro_native import Actor
from roster_reference import RosterReference

TICKS = 360
FIELDS = ("move", "record", "ticks", "pose", "x", "y", "facing_right", "signal", "footsteps")
TRIALS = {f"{side}.{right}.{choice}": (side, right, choice)
          for side in range(2) for right in range(2) for choice in range(6)}


class WinPose(Actor):
    def emit(self, source, request):
        # 509/511's cosmetic Drill child has no parent writes.
        if self.current not in (509, 511) or request["child"] != 5:
            raise ValueError(f"Unexpected spawn in {self.current}")

    def apply_frame(self, frame, *, variant=False):
        # Count the selected one-tick marker, including immediate records.
        if not self.repeat:
            self.footsteps += frame["sounds"].count(3791495454)
        super().apply_frame(frame, variant=variant)


def original(native, table, side, right, choice):
    actor = WinPose(native, table, bool(right), 1500 if right else 2250, side)
    actor.current = 506  # Pick_WinPose, before the selector runs
    actor.move = table.moves[actor.current]
    native.put(actor.actor + 0x2EC, "I", table.prepare(actor.current))
    actor.set(0x27, actor.current)
    actor.set(0xA8, choice)
    actor.set(0xA9, 1)
    actor.set(0x87, 2)
    native.put(0xC5EFE4, "I", 0)
    view = _Viewport(actor)
    native.put(0xC5EA4C, "I", view.base)
    native.put(view.base + 0x25C, "4i", 0, 900, 1170, 2580)
    rows = []
    for _ in range(TICKS):
        # Run 0049BC5C on the pre-step box. Animating without publishing
        # 0D never takes 513's exit and retriggers footsteps indefinitely.
        view.actor(view.rider, side, actor.x, actor.y, actor.right, actor.fighter["camera_bounds"])
        actor.set(0x0D, view.edge(view.rider))
        actor.footsteps = 0
        actor.advance(0)
        snap = actor.snapshot()
        rows.append([actor.current, snap["record"], snap["ticks_left"], actor.pose,
                     actor.x, actor.y, int(actor.right), actor.slot(0x87), actor.footsteps])
    return rows


def host(binary, data, restore):
    stream = "".join(f"{key} {side} {right} {choice} {TICKS} {restore}\n"
                     for key, (side, right, choice) in TRIALS.items())
    output = subprocess.check_output([binary, data, "--trace-results"], input=stream.encode(), timeout=240)
    rows = {key: [] for key in TRIALS}
    for line in output.decode().splitlines():
        key, tick, *values = line.split()
        if key not in rows or int(tick) != len(rows[key]) or len(values) != len(FIELDS):
            raise ValueError(f"Unexpected host row {line}")
        rows[key].append(list(map(float, values)))
    if any(len(trial) != TICKS for trial in rows.values()):
        raise ValueError("Incomplete host trace")
    return rows


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "data", "exe", "modules", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--host", type=Path, help="Override the path to fukua-moves-test.exe")
    parser.add_argument("--reference", type=Path, help="Reuse a verified native.json")
    parser.add_argument("--native-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    dump = (args.build / "skullgirls-foit-dump.exe").resolve()
    data = args.data.resolve()
    exported = subprocess.check_output([dump, data, "fukua"], timeout=120)
    inputs = dict(original=digest(args.exe), foit=hashlib.sha256(exported).hexdigest(), script=digest(Path(__file__)))
    if args.reference:
        prior = json.loads(args.reference.with_name("provenance.json").read_text(encoding="utf-8"))
        if prior["inputs"] != inputs or prior["native_sha256"] != digest(args.reference):
            raise ValueError("Native trace or its original inputs changed")
        expected = json.loads(args.reference.read_text(encoding="utf-8"))
    else:
        oracle = RosterReference(args.exe.resolve(), dump, data, args.modules.resolve())
        oracle.native.set_floor(64)
        table = oracle.table("fukua")
        table.supported = range(len(table.moves))
        expected = {key: original(oracle.native, table, *trial) for key, trial in TRIALS.items()}

    if expected.keys() != TRIALS.keys():
        raise ValueError("Incomplete native trial matrix")
    for key, rows in expected.items():
        if len(rows) != TICKS or any(len(row) != len(FIELDS) for row in rows):
            raise ValueError(f"Incomplete native trace {key}")
        run = TRIALS[key][2] % 2
        steps = [i for i, row in enumerate(rows) if row[-1]]
        if steps != ([11, 25, 39, 53, 67, 81] if run else []) or rows[-1][0] != (515 if run else 511) or rows[-1][7]:
            raise ValueError(f"Unexpected native ending {key}")
    native = args.out / "native.json"
    native.write_text(json.dumps(expected), encoding="utf-8")
    receipt = dict(inputs=inputs, native_sha256=digest(native), data=str(data), fields=FIELDS,
                   reference=str(args.reference.resolve()) if args.reference else None)
    provenance = args.out / "provenance.json"
    provenance.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    if args.native_only:
        print(f"Captured {len(expected)} native trials, {TICKS} ticks each")
        return 0

    binary = (args.host or args.build / "fukua-moves-test.exe").resolve()
    receipt["host_sha256"] = digest(binary)
    actual = host(binary, data, -1)
    restored = host(binary, data, 78)  # cross the final step and exit, restore and repeat
    (args.out / "host.json").write_text(json.dumps(actual), encoding="utf-8")
    results = []
    for key, rows in expected.items():
        first = None
        differences = 0
        for tick, (wanted, got) in enumerate(zip(rows, actual[key], strict=True)):
            if wanted != got:
                differences += 1
                if first is None:
                    first = dict(tick=tick, expected=wanted, actual=got)
        results.append(dict(key=key, first=first, different_frames=differences,
                            rollback=actual[key] == restored[key]))
    report = dict(cases=len(results), frames=len(results) * TICKS, results=results,
                  passed=sum(not r["different_frames"] and r["rollback"] for r in results))
    provenance.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    (args.out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return int(report["passed"] != report["cases"])


if __name__ == "__main__":
    raise SystemExit(main())
