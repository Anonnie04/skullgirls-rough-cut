"""Validate the original command-state controls and reserve restoration offline."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_reserve_commands as commands
from roster_reserve_combined import PRIMARY, inspect, require
from roster_reserve_tools import runner

BANK = "77c4e0609a4b3ffe89e2a78aeffe04f32585309cae776afb0ca2e90b98539cbb"
# Input digest, complete remeasurement file, selected prior original rows.
PINS = {
    "valentine": (
        "9711b5e7424bb24858b52cc82ff1b3ec1bc32182dfc4fc0861bce0b7b5beea41",
        "a85726fcae4170220e536a37725830f885dfd1b8bb2f333bd5ad4f446987022a",
        "f3afde01d5c7c27c065b31cbb36efd1305ca4e0e793c5cda768894fce5b9609f"),
    "robofortune": (
        "314078b8eb5ee93627b6dfc54872bb3e761780fdb0b1230f6a8ffa705289bd7c",
        "574048f441d750592668488848f97ae303424957ff7424f01a25630556ba8024",
        "9751e23437fc03bbaf596ff1ee65e19cd8cf3c3c05f26970b0c53b250994cb6f"),
}


def load(folder, name, bank, label):
    report = json.loads((folder / (name + ".json")).read_bytes())
    cases = list(map(json.loads, (folder / (name + ".jsonl")).read_bytes().splitlines()))
    key = runner.key(cases)
    path = f".reference/{bank}/{key}.json"
    require(report["reference_key"] == key and report["reference_file"] == path and
            runner.key(report["reference_hashes"]) == bank, folder)
    raw = (folder / path).read_bytes()
    refs = json.loads(raw)
    results = report["results"]
    require(report["fixture"] == label and report["character"] == name and
            report["order_checked"] and report["restore_checked"], folder)
    require(len(cases) == report["cases"] == len(refs) == len(results) and
            Counter(q["status"] for q in results) == report["counts"] and
            sum(q["checked"] for q in results) == report["checked"], folder)
    if bank == BANK:
        require(PINS[name][:2] == (key, sha256(raw).hexdigest()), folder)
    entries = {}
    for c, q in zip(cases, results, strict=True):
        ident = c["id"]
        require(q["id"] == ident and ident not in entries, ident)
        entries[ident] = c, q, refs[ident]
    return report["simulator_sha256"], entries


def proof(case, before, after):
    ident, right = case["id"], case["right"]
    old, new = before["frames"], after["frames"]
    require(not after.get("reason") and not after.get("unreached") and after["role"] == 0, ident)
    require(before["dispatch"] == after["dispatch"] and after["dispatch"][2] == case["target"], ident)
    require(case["probe"] == "named" and case["opponent"] == case["character"], ident)
    start, sign = (1500, 1) if right else (2250, -1)
    events = [(i, row["child_x"]) for i, row in enumerate(new) if row["children"]]
    if case["target"] == 200:
        require(case["ordinal"] == 22 and len(old) == 79 and len(new) == 75 and not events, ident)
        require(before["moves"] == [[0, 201], [21, 202], [55, 203]] and
                after["moves"] == [[0, 201], [21, 202], [51, 203]], ident)
        require(dict(after["crossing"])[37] == -91 and dict(after["crossing"])[38] == -181, ident)
        require(new[38] == dict(old[38], x=start + sign * 1363, vx=sign * 11.5, pose=665,
                                damage=0, active=0), ident)
        require(before["departure"] == after["departure"] == "NotPoint_ExitScreen_Taunt", ident)
        prefix = 38
    elif case["target"] == 164:
        require(case["ordinal"] == 12 and len(old) == len(new) == 104, ident)
        require(after["moves"] == [[0, 164]] and new[60]["pose"] == 397 and
                after["departure"] == "NotPoint_ExitScreen_Taunt", ident)
        require(events == [(7, start), (22, start), (25, start)], ident)
        prefix = 104
    else:
        require(case["ordinal"] == 18 and case["target"] == 174 and
                before["reason"] == "action did not finish in observation window", ident)
        require(len(old) == 480 and len(new) == 226 and after["departure"] == "Uncrouching", ident)
        require(after["moves"] == [[0, 126], [52, 127], [87, 126], [139, 127], [174, 126]], ident)
        require(after["head_slots"] == [[20, 4, 3], [107, 3, 2], [194, 2, 1]], ident)
        require(events == [(0, start), *((t, start - 42 * sign) for t in (20, 107, 194))], ident)
        require(old[87] == dict(new[87], children=1, child_x=start) and new[87]["children"] == 0, ident)
        prefix = 87
    require(new[:prefix] == old[:prefix], ident)
    return prefix


def check(root, require_match):
    totals, builds = Counter(), set()
    for name in PINS:
        host, source = load(root / "reserve", name, PRIMARY, "grounded reserve actors")
        current, revised = load(root / "reserve-commands", name, BANK, commands.LABEL)
        builds.update((host, current))
        require(runner.key({key: source[key][2] for key in revised}) == PINS[name][2], name)
        for key, (case, result, record) in revised.items():
            prior, old_result, original = source[key]
            require(case == prior and not result.get("reverse"), key)
            inspect(case, old_result, original)
            inspect(case, result, record)
            prefix = proof(case, original, record)
            require(result["status"] in (("matched",) if require_match else ("matched", "different")), key)
            totals.update({result["status"]: 1, "preserved": prefix,
                           "original_ticks": len(record["frames"]), "checked": result["checked"]})
    require(len(builds) == 1 and totals["preserved"] == 916 and totals["original_ticks"] == 1620, totals)
    print("Reserve commands", builds.pop(), dict(totals))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, required=True, help="Folder with reserve and reserve-commands")
    cli.add_argument("--require-match", action="store_true")
    args = cli.parse_args()
    check(args.reports, args.require_match)
