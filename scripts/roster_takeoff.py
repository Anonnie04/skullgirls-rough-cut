"""Compare first-airborne-frame inputs and crouch drag with the original game."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from filia_inventory import B, D, U, mirror
from roster_inventory import CHARACTERS, DEFAULT_DATA, load_table
from roster_scenarios import generate_scenarios

ROOT = Path(__file__).resolve().parents[1]
EXT = ".exe" if sys.platform == "win32" else ""


def cases(table, *, dispatchers_only=False):
    slug = table["entity_name"].lower()
    for source in generate_scenarios(table):
        if source["category"] != "whiff":
            continue
        move = table["moves"][source["expected_move"]]["name"]
        if not move.startswith("j.") or (source["primary_target"] != source["expected_move"]) != dispatchers_only:
            continue
        # Keep the survey's real normal and opponent assignment. Move the
        # input to takeoff; the independent original determines acceptance.
        actor = source["player"] - 1
        buttons = next((frame[actor] & 0x3f0 for frame in source["frames"] if frame[actor] & 0x3f0), 0)
        if not buttons or buttons & (buttons - 1):
            continue
        keys = [0] * 4 + [U] * 4 + [buttons] + [0] * 100
        frames = [[key, 0] if actor == 0 else [0, key] for key in keys]
        if source["facing_right"] != (actor == 0):
            frames = [[mirror(a), mirror(b)] for a, b in frames]
        label = ".takeoff-dispatch." if dispatchers_only else ".takeoff."
        result = dict(source, id=source["id"].replace(".whiff.", label),
                      frames=frames, category="takeoff", intent="move")
        result.pop("source_move", None)
        yield result
    if dispatchers_only:
        return
    # Preserve the last backwards walking impulse while the authored crouch
    # entry applies friction. This catches integer-coordinate drift later.
    stand = next(m["index"] for m in table["moves"] if m["name"] == "Stand")
    crouch = next(m["index"] for m in table["moves"] if m["name"] == "Crouch")
    for opponent in (slug, "filia"):
        for player in (1, 2):
            for right in (True, False):
                keys = [0] * 4 + [B] * 47 + [D] * 15 + [0] * 40
                frames = [[a, 0] if player == 1 else [0, a] for a in keys]
                if right != (player == 1):
                    frames = [[mirror(a), mirror(b)] for a, b in frames]
                yield dict(id=f"{slug}.vs-{opponent}.p{player}.walk-crouch.drag.{'r' if right else 'l'}",
                           character=slug, opponent=opponent, player=player, facing_right=right,
                           gap=1300, meter=[500, 500], source=stand, primary_target=crouch,
                           expected_move=crouch, category="drag", intent="move", requires="", frames=frames)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--character", choices=CHARACTERS, action="append")
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=DEFAULT_DATA)
    cli.add_argument("--jobs", type=int, default=1)
    cli.add_argument("--generate-only", action="store_true")
    cli.add_argument("--dispatchers-only", action="store_true",
                     help="Separate supplemental inputs whose authored target immediately dispatches to another move")
    args = cli.parse_args()
    rows = []
    for slug in args.character or CHARACTERS:
        table = load_table(slug, args.build / ("skullgirls-foit-dump" + EXT), args.data)
        batch = list(cases(table, dispatchers_only=args.dispatchers_only))
        if len({r["id"] for r in batch}) != len(batch):
            raise ValueError(f"Duplicate takeoff inputs for {slug}")
        rows.extend(batch)
        print(slug, len(batch), "takeoff and crouch inputs", flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "inputs.jsonl"
    path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8")
    if args.generate_only:
        return 0
    return subprocess.call([sys.executable, "-B", ROOT / "scripts/roster_native.py", "--fast",
                            "--build", args.build, "--data", args.data, "--cases", path,
                            "--out", args.out, "--jobs", str(args.jobs)])


if __name__ == "__main__":
    raise SystemExit(main())
