"""Check the first tag, assist and Stunt Double selection against the offline x86 image."""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import subprocess

from filia_inventory import F, HP, HK, LP, LK, MP, MK, mirror
from filia_reference import UnsupportedTransition
from filia_team import TeamActions
from roster_inventory import CHARACTERS, ROOT
from roster_reference import RosterReference, _RosterPoint

runner = importlib.import_module("compare-roster")


class Reserve(TeamActions, _RosterPoint):
    """Use the Filia selector fields with this character's installed entry points."""


def selectors(character):
    for player in (1, 2):
        for right in (True, False):
            def row(action, slot, label, command, branch):
                masks = [0] * 4 + command
                masks += [0] * (7 - len(masks))
                if not right:
                    masks = [mirror(mask) for mask in masks]
                return dict(id=f"{character}.p{player}.{action}-{slot}-{label}.{'r' if right else 'l'}",
                            character=character, player=player, right=right, action=action,
                            slot=slot, branch=branch, keys=masks)
            for slot, chord in ((1, MP | MK), (2, HP | HK)):
                yield row("tag", slot, "pair", [chord], "TagOut" + str(slot))
                yield row("stunt", slot, "forward", [F | chord], "AlphaCounter")
            for slot, chords in ((1, (LP | MK, MP | LK, HP | LK)), (2, (MP | HK, HP | MK, LP | HK))):
                for index, chord in enumerate(chords, 1):
                    yield row("assist", slot, str(index), [chord], f"Possibly_Called_A{slot}_SameTime")
                    yield row("assist", slot, f"{index}-kara", [chord & (LP | MP | HP), chord],
                              "Possibly_Called_Kara")


def select(table, case):
    names = {m["name"]: m["index"] for m in table.moves}
    started = {names["TagOut1_ForReal"]: "tag", names["TagOut2_ForReal"]: "tag",
               names["Assist_Called"]: "assist", names["AlphaCounter"]: "stunt"}
    tag = case["action"] == "tag"
    source = names["Stand" if tag else "Offscreen_Idle_Loop"]
    right = case["right"]
    chosen = []
    # A successful reserve selection requires both its input match and the
    # offscreen slot checks. Do not supply the requested slot to the oracle.
    for slot in ((0,) if tag else (1, 2)):
        actor = Reserve(table.native, table, right, 1500 if right else 2250, 780, 500)
        actor.configure(slot, case["action"] == "stunt", source, case["player"])
        table.native.put(actor.actor + 0x2000 + 0x64, "f", 3 - case["player"])
        for tick, mask in enumerate(case["keys"]):
            actor.path.clear()
            actor.begin()
            actor.sample(mask)
            actor.animate()
            if actor.current in started:
                result = actor.command(tick, started[actor.current])
                del result["tag_frames"]
                chosen.append(dict(result, path=[table.moves[i]["name"] for i in actor.path]))
                break
    return chosen


def original(ref, character, cases):
    table = ref.table(character)
    allowed = {"TagOut1", "TagOut2", "TagOut1_ForReal", "TagOut2_ForReal", "TagOut_Taunt",
               "Offscreen_Idle_Loop", "Offscreen_Idle_SingleFrame", "Offscreen_Idle_Exit_Called",
               "Possibly_Called_A1", "Possibly_Called_A2", "Possibly_Called_A1_SameTime",
               "Possibly_Called_A2_SameTime", "Possibly_Called_Kara", "Assist_Called", "AlphaCounter"}
    table.supported = set(table.supported) | {m["index"] for m in table.moves if m["name"] in allowed}
    output = {}
    for case in cases:
        try:
            output[case["id"]] = dict(selected=select(table, case))
        except UnsupportedTransition as exc:
            output[case["id"]] = dict(reason=str(exc))
    return output


def host(binary, data, cases):
    requests = []
    for case in cases:
        fields = [case["id"], case["character"], case["player"] - 1, int(case["right"]),
                  int(case["action"] == "stunt"), len(case["keys"]), *case["keys"]]
        requests.append(" ".join(map(str, fields)) + "\n")
    raw = subprocess.check_output([binary, data, "--roster-team"], input="".join(requests),
                                  text=True, timeout=600)
    results = {}
    for case, line in zip(cases, raw.splitlines(), strict=True):
        ident, tick, action, slot, meter, *poses = line.split()
        if ident != case["id"] or ident in results or len(poses) % 2:
            raise ValueError(f"Invalid team selector output for {ident}")
        # The roster fixture ends at the first selection. Tag animation
        # remains a separate comparison, as does the incoming assist.
        results[ident] = dict(tick=int(tick), action=action, slot=int(slot), meter=float(meter))
    return results


def compare(case, native, actual, reverse):
    result = dict(id=case["id"], action=case["action"], inputs=case["keys"],
                  original=native, host=actual, status="matched")
    if actual != reverse:
        result.update(status="different", reverse=reverse, reason="host order changed the selected action")
    elif "reason" in native:
        result.update(status="unsupported", reason=native["reason"])
    elif len(native["selected"]) != 1:
        result.update(status="unreached", reason="expected exactly one native selection")
    else:
        selected, = native["selected"]
        diff = {k: [selected[k], v] for k, v in actual.items() if selected[k] != v}
        if diff:
            result.update(status="different", first_tick=min(t for t in (selected["tick"], actual["tick"])
                                                              if t >= 0), differences=diff)
        elif (selected["action"] != case["action"] or selected["slot"] != case["slot"] or
              case["branch"] not in selected["path"]):
            result.update(status="unreached", reason="native action, slot or command path did not match intent")
    return result


def hashes(args, dump):
    dependencies = runner.dependencies(args, dump)
    for path in (Path(__file__), ROOT / "scripts/filia_team.py", ROOT / "scripts/filia_inventory.py"):
        dependencies[path.name] = runner.filia.digest(path)
    return dependencies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-team")
    parser.add_argument("--fresh", action="store_true")
    parser.set_defaults(fast=False)
    args = parser.parse_args()
    binary = args.build / ("filia-trace" + runner.EXT)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    inputs = hashes(args, dump)
    simulator = runner.filia.digest(binary)
    cache = args.out / ".reference" / runner.key(inputs)
    cache.mkdir(exist_ok=True, parents=True)
    ref = None
    totals = Counter()
    for character in args.character or CHARACTERS:
        cases = list(selectors(character))
        bank = cache / (runner.key(cases) + ".json")
        reused = bank.exists() and not args.fresh
        if not reused:
            if ref is None:
                ref = RosterReference(args.exe, dump, args.data, args.modules)
                ref.native.set_floor(64)
            native = original(ref, character, cases)
            runner.save(bank, runner.encode(native))
        else:
            native = json.loads(bank.read_bytes())
        actual = host(binary, args.data, cases)
        reverse = host(binary, args.data, list(reversed(cases)))
        results = [compare(c, native[c["id"]], actual[c["id"]], reverse[c["id"]]) for c in cases]
        counts = Counter(r["status"] for r in results)
        totals.update(counts)
        if simulator != runner.filia.digest(binary) or inputs != hashes(args, dump):
            raise RuntimeError("Team dependencies changed during the run")
        report = dict(character=character, fixture="team selector", cases=len(results), counts=counts,
                      simulator_sha256=simulator, reference_key=bank.stem, reference_hashes=inputs,
                      cached=reused, order_checked=True, results=results)
        runner.save(args.out / (character + ".json"), json.dumps(report, indent=2, allow_nan=False).encode())
        print(character, dict(counts), "cached" if reused else "fresh", flush=True)
    print("Team selectors", dict(totals))
    return 1 if totals["different"] else 2 if totals["matched"] != sum(totals.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
