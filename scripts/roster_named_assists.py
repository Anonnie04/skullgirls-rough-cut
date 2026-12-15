"""Measure configured assist selection and the first visible action tick for each name."""

from __future__ import annotations

import argparse
from collections import Counter
from copy import copy
from functools import partial
import json
from pathlib import Path
import struct
import subprocess

from filia_reference import UnsupportedTransition
from original_floor import AirRecords, bits
from original_toss import spawn_at
import roster_categories
from roster_inventory import CHARACTERS, ROOT
from roster_reference import RosterReference
from roster_team import Reserve, hashes, runner

FIELDS = ("selected", "move", "record", "ticks_left", "pose", "x", "y", "vx", "vy",
          "facing", "active", "damage")
CHILD_FIELDS = ("id", "x", "y", "facing", "attachment", "scale", "tag1", "tag2", "owner_flag24")
# These children are present on the very first action tick. Their later
# animation, attack and collision timelines are separate comparisons.
INITIALIZERS = {"parasoul": {42, 44}, "peacock": {5}, "umbrella": {47}, "marie": {35}}


class NamedReserve(Reserve):
    def apply_frame(self, frame, *, variant=False):
        remaining = []
        for spawn in frame["spawns"]:
            if spawn["child"] in INITIALIZERS.get(self.tables.arguments[2], ()):
                self.children.append(self.initialize_child(spawn))
            else:
                remaining.append(spawn)
        super().apply_frame(dict(frame, spawns=remaining), variant=variant)

    def initialize_child(self, spawn):
        # The native spawn routine computes integer offsets and evaluates
        # a short script with the new actor and the real reserve as owner.
        # Only the listed initialization slots are covered by this fixture.
        for op, test, source, _, dest in spawn["script"]:
            if (op != 1 or test or source[0] not in (0, 36) or
                    dest not in ([1, 0x39], [1, 0xa4], [1, 0xa8], [1, 0xa9], [40, bits(24)])):
                raise UnsupportedTransition(f"unsupported child initializer {spawn['child']}")
        native = copy(self.native)
        native.entity += 0x20000
        x, y = spawn_at(native, self.right, spawn, self.x, self.y, self.slot(0xa4), self.slot(0xa5))
        child = AirRecords(native, self.fighter["children"][spawn["child"]], self.right, 0, x, y, 0, 0)
        native.put(child.actor + 0x2d0, "B", 1)
        native.put(child.actor + 0x2d4, "I", self.actor)
        native.put(child.actor + 0x2e4, "I", self.actor)
        child.dispatch(spawn["script"])
        # Read the Egret owner latch through the original operand evaluator.
        child.dispatch([[1, False, [40, bits(24)], [0, 0], [1, 0xb0]]])
        tag1, tag2 = struct.unpack("<II", native.cpu.mem_read(child.actor + 4 * 0xa8, 8))
        return dict(id=spawn["child"], x=x, y=y, facing=int(self.right),
                    attachment=child.slot(0x39), scale=child.slot(0xa4),
                    tag1=tag1, tag2=tag2, owner_flag24=int(child.slot(0xb0)))


def headers(binary, data, names):
    """Read the static FOIT header only. No move or gameplay values come from this export."""
    raw = subprocess.check_output([binary, data, "--roster-assist-names"], text=True,
                                  input="\n".join(names) + "\n", timeout=600)
    entries = {c: [] for c in names}
    for line in raw.splitlines():
        character, ordinal, label = line.split(" ", 2)
        if int(ordinal) != len(entries[character]):
            raise ValueError(f"Out of order header in {character}")
        entries[character].append(json.loads(label))
    if any(not labels for labels in entries.values()):
        raise ValueError("Missing assist headers")
    return entries


def cases(character, labels):
    # Multiple motion aliases share a single name. The original resolves
    # a configured name to its first ordinal in the header.
    for label in dict.fromkeys(labels):
        ordinal = labels.index(label)
        for player in (1, 2):
            for right in (True, False):
                yield dict(id=f"{character}.p{player}.assist-{ordinal}.{'r' if right else 'l'}",
                           character=character, player=player, right=right, name=label, ordinal=ordinal)


def original(ref, character, labels, trials):
    table = ref.table(character)
    dispatcher = next(m for m in table.moves if m["name"] == "Assist_Called_DoAction")
    source = dispatcher["index"]
    if len(dispatcher["transitions"]) != len(labels):
        raise ValueError(f"Header length mismatch in {character}")
    table.supported = set(table.supported) | {source}
    output = {}
    template = None
    for c in trials:
        ordinal, right = c["ordinal"], c["right"]
        desired = dispatcher["transitions"][ordinal]["target"]
        try:
            actor = NamedReserve(ref.native, table, right, 1500 if right else 2250, 780, 500)
            actor.children = []
            actor.configure(1, False, source, c["player"])
            # Like Filia's isolated grounded-reserve fixture, the solo actor
            # has no active two-point camera and starts clear of both edges.
            actor.paired = False
            native = actor.native
            if character in ("annie", "marie"):
                # Restore a pristine single-reserve registry on each replay.
                if template is None:
                    if not getattr(ref, "mapped_categories", False):
                        native.cpu.mem_map(roster_categories.BASE, roster_categories.SIZE)
                        ref.mapped_categories = True
                    template = roster_categories._registry({actor.actor: table.definitions})
                data, root, size = template
                native.cpu.mem_write(roster_categories.BASE, data)
                native.put(0xc60314, "II", root, size)
                actor.dispatch = partial(roster_categories._dispatch, actor)
            native.put(actor.actor + 0x2000 + 0x64, "f", 3 - c["player"])
            definition, = struct.unpack("<I", native.cpu.mem_read(actor.actor + 0x330, 4))
            # 00499fa1 recognizes the grounded action and reads the
            # configured ordinal. The record enables slot 0x97 itself.
            native.put(definition + 0x300, "I", table.prepare(source))
            native.put(definition + 0x37c, "i", ordinal)
            actor.set(0x97, 0)
            frame = actor.advance(0)
            latch, = struct.unpack("<i", native.cpu.mem_read(actor.actor + 0x354, 4))
            if actor.path[:3] != [source, source, desired] or latch < 3:
                output[c["id"]] = dict(status="unreached", path=actor.path, target=desired, latch=latch)
                continue
            sample = dict(selected=actor.path[2], **{k: frame[k] for k in FIELDS[1:]})
            output[c["id"]] = dict(path=actor.path, original=sample, children=actor.children)
        except UnsupportedTransition as exc:
            output[c["id"]] = dict(status="unsupported", reason=str(exc), target=desired)
    return output


def host(binary, data, trials):
    requests = [f'{c["id"]} {c["character"]} {c["player"] - 1} {int(c["right"])} {json.dumps(c["name"])}\n'
                for c in trials]
    raw = subprocess.check_output([binary, data, "--roster-assists"], text=True,
                                  input="".join(requests), timeout=600)
    results = {}
    for c, line in zip(trials, raw.splitlines(), strict=True):
        ident, *values = line.split()
        if ident != c["id"] or ident in results:
            raise ValueError(f"Unexpected assist row {ident}")
        row = dict(zip(FIELDS, map(float, values[:len(FIELDS)]), strict=True))
        children = []
        for i in range(len(FIELDS), len(values), len(CHILD_FIELDS)):
            fields = values[i:i+len(CHILD_FIELDS)]
            if len(fields) != len(CHILD_FIELDS):
                raise ValueError(f"Malformed child in {ident}")
            if int(fields[0]) in INITIALIZERS.get(c["character"], ()):
                children.append(dict(zip(CHILD_FIELDS, (int(x) if k in ("tag1", "tag2") else float(x)
                                                     for k, x in zip(CHILD_FIELDS, fields, strict=True)))))
        results[ident] = dict(**row, children=children)
    return results


def compare(c, native, actual, reverse):
    result = dict(c, **native, host=actual)
    if actual != reverse:
        result.update(status="different", reverse=reverse, reason="different result in reversed batch")
    elif "original" in native:
        frame = native["original"]
        diff = {k: [frame[k], actual[k]] for k in FIELDS if not runner.filia.equal(frame[k], actual[k])}
        if len(native["children"]) != len(actual["children"]):
            diff["children"] = [native["children"], actual["children"]]
        else:
            for i, (expected, observed) in enumerate(zip(native["children"], actual["children"], strict=True)):
                for field in CHILD_FIELDS:
                    if not runner.filia.equal(expected[field], observed[field]):
                        diff[f"child[{i}].{field}"] = [expected[field], observed[field]]
        if diff:
            result.update(status="different", first_tick=0, differences=diff)
        else:
            result.update(status="matched")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-assists")
    parser.add_argument("--fresh", action="store_true")
    parser.set_defaults(fast=False)
    args = parser.parse_args()
    binary = args.build / ("filia-trace" + runner.EXT)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    names = args.character or CHARACTERS
    simulator = runner.filia.digest(binary)

    def dependencies():
        return dict(hashes(args, dump), named_assist_script=runner.filia.digest(Path(__file__)),
                    roster_categories=runner.filia.digest(Path(roster_categories.__file__)))

    inputs = dependencies()
    cache = args.out / ".reference" / runner.key(inputs)
    cache.mkdir(exist_ok=True, parents=True)
    labels = headers(binary, args.data, names)
    ref = None
    totals = Counter()
    for character in names:
        trials = list(cases(character, labels[character]))
        bank = cache / (runner.key([labels[character], trials]) + ".json")
        reused = bank.exists() and not args.fresh
        if not reused:
            if ref is None:
                ref = RosterReference(args.exe, dump, args.data, args.modules)
                ref.native.set_floor(64)
            native = original(ref, character, labels[character], trials)
            runner.save(bank, runner.encode(native))
        else:
            native = json.loads(bank.read_bytes())
        actual = host(binary, args.data, trials)
        reverse = host(binary, args.data, list(reversed(trials)))
        results = [compare(c, native[c["id"]], actual[c["id"]], reverse[c["id"]]) for c in trials]
        counts = Counter(r["status"] for r in results)
        totals.update(counts)
        if simulator != runner.filia.digest(binary) or inputs != dependencies():
            raise RuntimeError("Named assist dependencies changed during the run")
        report = dict(character=character, fixture="named assist first action tick",
                      header_entries=len(labels[character]), unique_names=len(set(labels[character])),
                      cases=len(results), checked=sum("original" in r for r in results), counts=counts,
                      simulator_sha256=simulator, reference_key=bank.stem, reference_hashes=inputs,
                      cached=reused, order_checked=True, results=results)
        runner.save(args.out / (character + ".json"), json.dumps(report, indent=2, allow_nan=False).encode())
        print(character, dict(counts), "cached" if reused else "fresh", flush=True)
    print("Named assist selection and first tick", dict(totals))
    return 1 if totals["different"] else 2 if totals["matched"] != sum(totals.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
