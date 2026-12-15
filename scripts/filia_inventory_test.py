"""Validate the installed Filia command inventory without replaying the game."""

import argparse
from collections import Counter
from pathlib import Path

from filia_inventory import (DEFAULT_DATA, DEFAULT_DUMP, build_inventory,
                             generate_scenarios, load_table, mirror)


def verify(table):
    report = build_inventory(table)
    ordinary = generate_scenarios(table)
    all_rows = generate_scenarios(table, include_context=True)
    if [c for c in all_rows if not c["requires"]] != ordinary:
        raise AssertionError("Setup probes changed the default input sequences")
    if report["input_links"] + report["state_links"] != 10105 or report["input_destinations"] != 126:
        raise AssertionError("Unexpected Filia transition inventory")
    if any(d["status"] == "unmapped" for d in report["destinations"]):
        raise AssertionError("Review the unmapped FOIT inputs")
    configured = [d for d in report["destinations"] if d["status"] == "configured_assist"]
    if ([d["target"] for d in configured] != [169] or configured[0]["scenario_ids"] or
            configured[0]["configured_assist"] != dict(name="Filia_Taunt_Info", source=458,
                                                       target=169, ordinal=28, ordinals=[28])):
        raise AssertionError("The assist taunt must be selected by its configured ordinal")
    assists = [d["configured_assist"] for d in report["destinations"] if d["configured_assist"]]
    if (len(assists) != report["named_assist_count"] or report["named_assist_probes"] != 54 or
            sorted(i for action in assists for i in action["ordinals"]) != list(range(41))):
        raise AssertionError("Review the named assist mappings and duplicate header entries")
    seeded = [r for r in ordinary if "recovery_source" in r]
    expected = Counter({i: 4 for i in (239, 243, 246, 251, 257, 260, 265, 270)})
    expected[209] = expected[323] = 8
    expected[369] = 2
    if Counter(c["recovery_source"] for c in seeded) != expected:
        raise AssertionError("Incomplete or duplicated recovery setups")
    if any(c["source"] != c["recovery_source"] or c["category"] != "recovery" for c in seeded):
        raise AssertionError("A seeded case must start before its recovery command")
    if len(all_rows) % 2:
        raise AssertionError("Unpaired facing")
    for right, left in zip(all_rows[::2], all_rows[1::2]):
        if not right["facing_right"] or left["facing_right"]:
            raise AssertionError(f"Bad facing for {right['id']}")
        mirrored = dict(right, id=right["id"][:-1] + "l", facing_right=False,
                        frames=[[mirror(a), mirror(b)] for a, b in right["frames"]])
        if "x" in right:
            mirrored["x"] = 3750 - right["x"]
        if mirrored != left:
            raise AssertionError(f"Broken mirror for {right['id']}")
        for a, b in right["frames"]:
            if not 0 <= a <= 1023 or not 0 <= b <= 1023:
                raise AssertionError(f"Out of range mask in {right['id']}")
            if right["gap"] == 1300 and b:
                raise AssertionError(f"Far probe moves the dummy in {right['id']}")
    for category in ("whiff", "close", "block"):
        counts = Counter(c["expected_move"] for c in ordinary if c["category"] == category)
        if counts != Counter({i: 2 for i in range(97, 117) if i not in (98, 105)}):
            raise AssertionError(f"Incomplete bilateral normal set for {category}")
    print(f"Validated {len(ordinary)} default cases ({len(ordinary)-len(seeded)} neutral, "
          f"{len(seeded)} seeded), {len(all_rows)-len(ordinary)} optional cases, "
          f"{report['named_assist_count']} named assists, {report['input_destinations']} input destinations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, default=DEFAULT_DUMP)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    args = parser.parse_args()
    verify(load_table(args.dump, args.data))
