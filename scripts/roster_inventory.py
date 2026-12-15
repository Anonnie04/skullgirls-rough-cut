"""Inventory installed fighter tables, authored commands, children and replay gaps."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys

from filia_inventory import DEFAULT_DATA, ROOT, _reads_input, _shape

CHARACTERS = (
    "parasoul", "peacock", "umbrella", "cerebella", "msfortune", "painwheel",
    "valentine", "double", "squigly", "bigband", "fukua", "eliza", "beowulf",
    "robofortune", "annie", "blackdahlia", "marie",
)
VERIFIED_OPPONENTS = ("filia",)
DEFAULT_DUMP = ROOT / "build/filia-parity" / ("skullgirls-foit-dump.exe" if sys.platform == "win32"
                                            else "skullgirls-foit-dump")


def load_table(character: str, dump: Path = DEFAULT_DUMP, data: Path = DEFAULT_DATA) -> dict:
    if character not in (*CHARACTERS, "filia"):
        raise ValueError(f"Unknown fighter {character!r}")
    table = json.loads(subprocess.check_output([dump, data, character], timeout=600))
    if table["entity_name"].lower() != character:
        raise ValueError(f"Unexpected table for {character}")
    return table


def records(move):
    yield from move["frames"]
    if move["tick"]:
        yield move["tick"]["frame"]


def inspect_table(table):
    """Retain ordered link identity including duplicate shapes with different predicates."""
    moves = table["moves"]
    inputs, states = 0, 0
    targets = defaultdict(list)
    index = []
    for i, move in enumerate(moves):
        if i != move["index"]:
            raise ValueError(f"Unordered FOIT table at {i}")
        sources = set()
        checks = int(bool(move["tick"]) and _reads_input(move["tick"]["condition"]))
        for frame in records(move):
            checks += sum(_reads_input(v["condition"]) for v in frame["variants"])
            for part in [frame, *frame["variants"]]:
                sources.update(spawn["child"] for spawn in part["spawns"])
        state_targets = []
        for ordinal, link in enumerate(move["transitions"]):
            condition = link["condition"]
            target = link["target"]
            if _reads_input(condition):
                inputs += 1
                targets[target].append((i, ordinal, _shape(condition),
                                        condition["window"], condition["buffer"]))
            else:
                states += 1
                state_targets.append(target)
        index.append(dict(index=i, name=move["name"], successor=move["successor"],
                          records=len(move["frames"]), input_checks=checks,
                          state_targets=state_targets, spawns=sorted(sources)))
    return dict(entity=table["entity_name"], moves=index, input_links=inputs, state_links=states,
                input_destinations=len(targets), links=dict(sorted(targets.items())))


def build_inventory(table: dict, rows=None) -> dict:
    """Keep attempted and unprobed destinations separate from runtime results."""
    if rows is None:
        from roster_scenarios import generate_scenarios
        rows = generate_scenarios(table)
    root = inspect_table(table)
    children = [inspect_table(child) for child in table["children"]]
    moves = table["moves"]
    probed = defaultdict(list)
    for row in rows:
        probed[row["primary_target"]].append(row)
    destinations = []
    for target, links in root.pop("links").items():
        cases = probed[target]
        status = ("generated" if any(not c["requires"] for c in cases) else
                  "needs_setup" if cases else "unprobed")
        destinations.append(dict(target=target, name=moves[target]["name"], status=status,
                                 link_count=len(links), links=links,
                                 scenario_ids=[r["id"] for r in cases]))
    return dict(**root, root_moves=len(moves), root_records=sum(len(m["frames"]) for m in moves),
                child_tables=len(children), child_moves=sum(len(t["moves"]) for t in children),
                child_input_links=sum(t["input_links"] for t in children),
                child_state_links=sum(t["state_links"] for t in children),
                children=children, destinations=destinations,
                destination_counts=dict(Counter(d["status"] for d in destinations)),
                probe_counts=dict(Counter(r["category"] for r in rows)),
                default_probes=sum(not r["requires"] for r in rows),
                setup_probes=sum(bool(r["requires"]) for r in rows),
                frames=sum(len(r["frames"]) for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=CHARACTERS, action="append", help="Repeat, defaults to all")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--dump", type=Path, default=DEFAULT_DUMP)
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-inventory")
    parser.add_argument("--inputs", action="store_true", help="Also write candidate input streams as JSONL")
    parser.add_argument("--base-only", action="store_true", help="Reproduce the initial roster survey")
    parser.add_argument("--include-crossings", action="store_true", help="Append delayed jump-over regressions")
    parser.add_argument("--include-meter-paths", action="store_true", help="Append short super selection probes")
    parser.add_argument("--include-context", action="store_true", help="Include separate team and intro setups")
    args = parser.parse_args()
    from roster_scenarios import generate_scenarios
    args.out.mkdir(parents=True, exist_ok=True)
    for slug in args.character or CHARACTERS:
        table = load_table(slug, args.dump, args.data)
        rows = generate_scenarios(table, include_extra=not args.base_only, include_context=args.include_context,
                                  include_crossings=args.include_crossings, include_meter_paths=args.include_meter_paths)
        inventory = build_inventory(table, rows)
        (args.out / f"{slug}.json").write_text(json.dumps(inventory, separators=(",", ":")) + "\n",
                                              encoding="utf-8")
        if args.inputs:
            with (args.out / f"{slug}.jsonl").open("w", encoding="utf-8") as stream:
                for row in rows:
                    stream.write(json.dumps(row, separators=(",", ":")) + "\n")
        print(slug, len(table["moves"]), "moves,", inventory["input_links"], "input links,",
              inventory["destination_counts"], len(rows), "candidate scenarios,", inventory["frames"], "ticks",
              flush=True)


if __name__ == "__main__":
    main()
