"""Check installed roster scenarios and static inventory without launching gameplay."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re

from filia_inventory import mirror
from roster_inventory import CHARACTERS, DEFAULT_DATA, DEFAULT_DUMP, VERIFIED_OPPONENTS, build_inventory, load_table
from roster_scenarios import BUTTONS, generate_scenarios


def verify(table):
    slug = table["entity_name"].lower()
    rows = generate_scenarios(table, include_extra=True, include_context=True, include_meter_paths=True)
    by_id = {r["id"]: r for r in rows}
    if not by_id or len(by_id) != len(rows):
        raise AssertionError(f"Missing or duplicate scenarios for {slug}")
    report = build_inventory(table, [r for r in rows if r["category"] != "meter-path"])
    total = sum(len(m["transitions"]) for m in table["moves"])
    if total != report["input_links"] + report["state_links"]:
        raise AssertionError(f"Incomplete transition count for {slug}")
    if report["input_links"] != sum(len(d["links"]) for d in report["destinations"]):
        raise AssertionError(f"Incomplete input destinations for {slug}")
    attacks = Counter()
    for row in rows:
        ident = row["id"]
        if not re.fullmatch("[a-z0-9._-]+", ident) or row["opponent"] not in (slug, *VERIFIED_OPPONENTS):
            raise AssertionError(ident)
        if row["player"] not in (1, 2) or not row["frames"]:
            raise AssertionError(f"Missing player or frames for {ident}")
        if any(not 0 <= mask <= 1023 or mask & 3 == 3 or mask & 12 == 12
               for pair in row["frames"] for mask in pair):
            raise AssertionError(f"Invalid input for {ident}")
        if bool(row["requires"]) != (row["category"] in ("team", "intro")):
            raise AssertionError(f"Missing setup label for {ident}")
        if row["intent"] == "reject" or "control_meter" in row:
            control = by_id[row["control_id"]]
            meter = row["meter"].copy()
            index = row["player"] - 1
            meter[index] = row.get("control_meter", meter[index] + 1)
            if meter[index] <= row["meter"][index]:
                raise AssertionError(f"Control does not raise the meter for {ident}")
            if control["intent"] != "move" or control["meter"] != meter or any(
                    row.get(k) != control.get(k) for k in ("frames", "gap", "x", "opponent", "player",
                                                           "facing_right", "expected_move", "primary_target")):
                raise AssertionError(f"Unpaired rejection control for {ident}")
        if row["category"] in ("whiff", "block", "close"):
            attacks[row["category"], ident.split(".")[3]] += 1
        if row["facing_right"]:
            opposite = by_id[ident[:-1] + "l"]
            reflected = dict(row, id=opposite["id"], facing_right=False,
                             frames=[[mirror(a), mirror(b)] for a, b in row["frames"]])
            if "control_id" in reflected:
                reflected["control_id"] = reflected["control_id"][:-1] + "l"
            if "x" in reflected:
                reflected["x"] = 3750 - row["x"]
            if reflected != opposite:
                raise AssertionError(f"Wrong horizontal reflection for {ident}")
        if row["player"] == 1:
            other = by_id[ident.replace(".p1.", ".p2.")[:-1] + ("l" if row["facing_right"] else "r")]
            if (other["frames"] != [[b, a] for a, b in row["frames"]] or
                    other["meter"] != row["meter"][::-1] or other["expected_move"] != row["expected_move"]):
                raise AssertionError(f"Wrong player order for {ident}")
            if "x" in row and other["x"] != row["x"] + (1 if row["facing_right"] else -1) * row["gap"]:
                raise AssertionError(f"Wrong P2 position for {ident}")
    for stance in "scj":
        for button in BUTTONS:
            for category in ("close", "block", "whiff"):
                if attacks[category, stance + "-" + button] != 4 * (1 + len(VERIFIED_OPPONENTS)):
                    raise AssertionError(f"Missing {slug} {stance}.{button} {category} probe")
    deferred = next(c for c in CHARACTERS if c != slug and c not in VERIFIED_OPPONENTS)
    try:
        generate_scenarios(table, opponents=(deferred,))
    except ValueError:
        pass
    else:
        raise AssertionError(f"Unfinished {deferred} allowed against {slug}")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, default=DEFAULT_DUMP)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    args = parser.parse_args()
    for slug in args.character or CHARACTERS:
        inventory = verify(load_table(slug, args.dump, args.data))
        print(slug, inventory["default_probes"], "regular,", inventory["setup_probes"], "setup,",
              inventory["input_destinations"], "input destinations", flush=True)
