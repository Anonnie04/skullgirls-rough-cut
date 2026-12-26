"""Original evaluator controls: last-contact writes share the running hurt bank.

These are prepared evaluator controls, not earned poison gameplay outcomes.
They test marker/delay/undizzy writes and preservation through native hurt
updates, using the actual related-entity pointer and original evaluator.
"""
import argparse
from copy import copy
import json
from pathlib import Path
import struct

from filia_reference import _Trial
from original_floor import bits
from roster_fast import FastRosterReference
from roster_reference import _RosterPoint
from roster_inventory import ROOT
from roster_reserve_tools import runner


def measure(oracle, player, right, kind):
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
    n = oracle.native
    source = _RosterPoint(n, oracle.table("valentine"), right, 1200 if right else 2550, 120, 500)
    other = copy(n)
    other.entity += 0x40000
    victim = _RosterPoint(other, oracle.table("parasoul"), not right,
                          1320 if right else 2430, 120, 500)
    n.put(source.actor+0x2d8, "I", victim.actor)
    n.put(victim.actor+0x2d8, "I", source.actor)
    n.put(source.actor+0x2e0, "I", victim.actor)
    source.set(0x19, player)
    victim.set(0x19, 3-player)
    target = next(m["index"] for m in victim.tables.moves if m["name"] == "s.HitMid_Loop")
    n.put(victim.actor+0x2ec, "I", victim.tables.prepare(target))
    n.put(n.stack, "II", n.stop, 1)
    n.cpu.reg_write(UC_X86_REG_ECX, victim.actor)
    n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
    n.run(0x49cdf0, n.stop)
    victim.current, victim.move = target, victim.tables.moves[target]
    victim.set(0x35, 28)
    marker = (0x230afd1b, 0x230afd18, 0x230afd19)[kind]
    expressions = [[1, False, [36, marker], [0, 0], [129, 0x4f]]]
    if kind == 1:
        expressions.append([1, False, [0, bits(-100)], [0, 0], [129, 0x26]])
    if kind == 2:
        expressions.append([1, False, [0, bits(7)], [0, 0], [129, 0x8d]])
    source.dispatch(expressions)
    expected = [marker, -100 if kind == 1 else victim.slot(0x26), 7 if kind == 2 else victim.slot(0x8d)]
    rows = []
    for tick in range(5):
        actual = [struct.unpack("<I", n.cpu.mem_read(victim.actor+4*0x4f, 4))[0],
                  victim.slot(0x26), victim.slot(0x8d)]
        rows.append(dict(tick=tick, move=victim.current, values=actual))
        if actual != expected:
            raise ValueError("Original last-contact write did not persist in active hurt actor")
        victim.advance(0)
    source.dispatch([[1, False, [0, 0], [0, 0], [129, 0x4f]],
                     [1, False, [0, 0], [0, 0], [129, 0x8d]]])
    if victim.slot(0x4f) != 0 or victim.slot(0x8d) != 0:
        raise ValueError("Original status clear did not reach live actor")
    return dict(player=player, right=right, kind=kind, rows=rows, cleared=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    dump = args.build / "skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump)
    sources[Path(__file__).name] = runner.filia.digest(Path(__file__))
    oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
    results = [measure(oracle, player, right, kind) for player in (1, 2)
               for right in (True, False) for kind in range(3)]
    args.out.mkdir(parents=True, exist_ok=True)
    report = dict(scope="Prepared original last-contact evaluator/bank controls; no gameplay credit",
                  sources=sources, cases=len(results), updates=sum(len(r["rows"]) for r in results), results=results)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(len(results), "original last-contact bank controls,", report["updates"], "observations")


if __name__ == "__main__":
    main()
