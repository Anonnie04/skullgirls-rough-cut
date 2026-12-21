"""Audit the simultaneous landing separately from Peacock's actual blocked j.LK."""
import argparse
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import gameplay_match


def audit(folder, build, cache, data):
    path = folder / "peacock"
    doc = json.loads((path / "report.json").read_bytes())
    binary = build / ("filia-trace" + runner.EXT)
    if doc["simulator_sha256"] != runner.filia.digest(binary):
        raise ValueError("Peacock report and host build differ")
    rows = list(map(json.loads, (path / "inputs.jsonl").read_bytes().splitlines()))
    probes = [(c, r) for c, r in zip(rows, doc["results"], strict=True)
              if c["expected_move"] == 135 and c["intent"] == "block"]
    cases = [c for c, _ in probes]
    play, replay = (runner.host(binary, data, cases, restore) for restore in (False, True))
    observed = Counter()
    ticks = 0
    for c, saved in probes:
        key = c["id"]
        errors = []
        frames = original(cache, c, saved, errors)
        result = runner.compare(c, play[key], replay[key], frames, None)
        descent = ".j-wk-descent-block." in key
        if (key != saved["id"] or errors or not gameplay_match(result) or result["status"] != saved["status"]
                or not result["reference_reached"] or result["hits"] or len(frames) != (118 if descent else 136)):
            raise ValueError(f"{key}: changed gameplay, outcome or replay {errors}")
        actor, defender = ("", "p2_") if c["player"] == 1 else ("p2_", "")
        blocked = next((i for i, f in enumerate(frames) if f[actor + "blocked"]), None)
        if descent:
            if result["status"] != "matched" or result["blocked"] != 3 or blocked != 32:
                raise ValueError(f"{key}: expected three blocks starting at tick 32")
        else:
            # Check the two original landing paths without prescribing an
            # actor-order branch in gameplay. Both contacts must remain absent.
            landing, guard = (42, 383) if c["opponent"] == "peacock" else (41, 360)
            if (".j-lk.block." not in key or result["status"] != "unreached" or blocked is not None or
                    frames[52][defender + "move"] != (landing if c["player"] == 2 else guard)):
                raise ValueError(f"{key}: changed landing or preblock")
        observed[descent, c["opponent"], c["player"], c["facing_right"]] += 1
        ticks += len(frames)
    expected = Counter((d, o, p, f) for d in (False, True) for o in ("filia", "peacock")
                       for p in (1, 2) for f in (False, True))
    if observed != expected:
        raise ValueError("Incomplete or repeated guard matrix")
    print(f"Peacock j.LK, 8 confirmed blocks and 8 matching landing misses across {ticks} ticks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    args = parser.parse_args()
    audit(args.reports, args.build, args.cache, args.data)
