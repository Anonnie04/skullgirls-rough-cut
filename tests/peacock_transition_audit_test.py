"""Check Peacock's original point selections, camera bounds and earlier controls."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import peacock_transition_audit as suite
from filia_inventory import F, LP, MP, U
from roster_command_review import classify
from roster_first_pass import save_rows
from roster_inventory import load_table
from roster_status import gameplay_match, read_report

runner = suite.runner
INPUT = "eea21b8d86b570c68c4ba188b5843f14ce21931b844bc3a0ff0e6388ce3b624d"
RESULT = "858289ac0c075a1d5a08b273c2500edeb0e49fed13f6544445d968f6cea878d5"
LAND = "cedb5c36291726c2df7a6b0a79c4bba5601d171475e408b92a674f376793caea"
W52 = "3873f44cf1ef5f22f75d145558fc8e4e921f5dc0d949b576b16087f927fb541a"


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def trials(folder, cache, digest):
    cases = lines(folder / "inputs.jsonl")
    report = json.loads((folder / "report.json").read_bytes())
    results = report["results"]
    key = report["reference_key"]
    require(report["simulator_sha256"] == digest and cases[:192] == list(suite.generate())
            and report["inputs"] == runner.key(cases) == INPUT, "unverified cases or build")
    require(key == runner.key(report["reference_hashes"]), "cache key")
    require(Counter(r["status"] for r in results) == report["counts"] == {"matched": 215, "unreached": 8}
            and runner.key(results) == RESULT and len(results) == report["cases"] == 223, "results")
    require(sum(r["checked"] for r in results) == report["ticks"] == 32522
            and sum(r["checked"] for r in results[:192]) == 29264, "duration")
    for index, (case, row) in enumerate(zip(cases, results, strict=True)):
        name = case["id"]
        frames, events = json.loads(zlib.decompress((cache / key / (runner.key(case) + ".z")).read_bytes()))
        require(row["native"] == runner.key(frames) and row["select"] == events and row["id"] == name
                and row["historical"] == (index >= 192) and gameplay_match(row)
                and len(frames) == row["checked"] == len(case["frames"]), name)
        if row["historical"]:
            continue
        actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
        target = case["primary_target"]
        mirror = case["opponent"] == "peacock"
        label = name.split(".")[3]
        if label == "select-teleport-16":
            require(row["status"] == "unreached" and [45, 194, 20] in events
                    and all(m not in (183, 186) for _, _, m in events), name)
            continue
        ticks = {
            114: 8 if label.endswith("-8") else 9, 115: 8 if label.endswith("-8") else 9,
            107: 13 if label.endswith("-13") else 18, 417: 27 if mirror else 26, 392: 12,
            389: 67 if mirror else 68, 158: 9, 145: 5, 216: 7, 218: 7, 54: 32, 55: 32,
            56: 32, 33: 14, 34: 5, 35: 5, 183: 21, 21: 39, 36: 39,
        }
        t = ticks[target]
        source = {21: 442, 36: 440}.get(target, case["source"])
        require(row["status"] == "matched" and [t, source, target] in events, name)
        shown = case["expected_move"]
        if target == 107:
            require([max(t, 16), 107, 108] in events, name)
            shown = 107 if t == 13 else 108
        require(frames[t][actor + "move"] == shown, name)
        if target in (158, 145, 216, 218, 54, 55, 56, 183):
            hits, life = {158: (5, 14500), 145: (6, 14350), 216: (1, 15500), 218: (1, 15500),
                          183: (1, 14850)}.get(target, (1, 14900))
            require((row["hits"], frames[-1][victim + "life"]) == (hits, life), name)
        if target in (158, 145):
            require(frames[16 if target == 158 else 12][actor + "holding"]
                    and not frames[-1][actor + "holding"], name)
        if label == "select-air-b-9" and case["player"] == 1 and case["facing_right"]:
            require(frames[51]["x"] == (1021.3333129882812 if mirror else 1019.3333129882812), name)
    return cases, results


def compare_before(folder, cases, results):
    old = json.loads((folder / "report.json").read_bytes())
    require(old["simulator_sha256"] == W52 and cases == lines(folder / "inputs.jsonl")
            and old["inputs"] == INPUT, "baseline")
    require(runner.key(old["results"]) == "a104efcdbedad3be6496347f83ec857fcaaba828c87db2afa0b6bbf3e8dc324d",
            "W52 results")
    changes = Counter()
    for previous, current in zip(old["results"], results, strict=True):
        name = current["id"]
        require(all(previous[k] == current[k] for k in ("id", "native", "select", "checked")), name)
        if previous["status"] == "different":
            require(current["status"] == "matched", name)
            changes[(name.split(".")[3], previous["first"]["tick"])] += 1
        else:
            require(previous == current, name)
    require(changes == {("select-air-f-8", 8): 8, ("select-air-b-8", 8): 8, ("select-kara-air", 8): 8,
                        ("select-air-b-9", 51): 8, ("select-guard-dash-18", 18): 8}, changes)
    print(sum(changes.values()), "W52 differences fixed, no changes to earlier matches or originals")


def landing_inputs():
    keys = [0] * 4 + [U] * 4 + [0, F | LP | MP] + [F] * 66
    return list(suite.trial("land-f", 110, 37, 37, keys, tail=60, gap=800))


def landing(build, oracle, data):
    """Continue forward through the air-dash landing, then release on tick 76."""
    extra = landing_inputs()
    runner.validate(extra)
    binary = build / "filia-trace.exe"
    direct = suite.host(binary, data, extra, False)
    replay = suite.host(binary, data, extra, True)
    observed = []
    for c in extra:
        ident = c["id"]
        expected, events, _ = suite.trace(oracle, c)
        result = runner.compare(c, direct[ident], replay[ident], expected, None)
        result.update(select=events, native=runner.key(expected))
        observed.append(result)
    return observed


def check_landing(rows):
    require(runner.key(rows) == LAND and len(rows) == 8, "air dash into held forward")
    for c, row in zip(landing_inputs(), rows, strict=True):
        require(c["id"] == row["id"] and row["status"] == "matched" and row["checked"] == 136 and
                row["select"][-4:] == [[67, 110, 111], [67, 111, 37], [76, 37, 38], [109, 38, 20]], c["id"])


def reserves(teams, digest):
    """Use the selected reserve-camera evidence, never the superseded raw throw rows."""
    manifest = json.loads((teams / "reserve-manifest.json").read_bytes())
    require(manifest["simulator_sha256"] == digest and manifest["full_roster"], "reserve build")
    index = manifest["characters"]["peacock"]
    indexed = index["inputs"]
    require(Counter(row["source"] for row in indexed) == {"reserve": 320, "camera": 48}
            and len({row["id"] for row in indexed}) == len(indexed)
            and Counter(row["status"] for row in indexed) == {"matched": 360, "unreached": 8}, "reserve index")
    files = {}
    for source, group in (("reserve", "reserve"), ("camera", "reserve-camera")):
        path = teams / group / "peacock.json"
        report = json.loads(path.read_bytes())
        require(report["simulator_sha256"] == digest
                and runner.filia.digest(path) == index[source]["report_sha256"], path)
        files[source] = {r["id"]: r for r in report["results"]}
    for entry in indexed:
        row = files[entry["source"]][entry["id"]]
        require(row["status"] == entry["status"] and runner.key(row) == entry["result_sha256"], entry)
        yield row


def separate(teams, digest):
    """Collect only selectors observed on matching team timelines."""
    found = {}
    reserve_counts = Counter()
    for row in reserves(teams, digest):
        dispatch = row.get("dispatch", [])
        if len(dispatch) < 4 or dispatch[2] not in (174, 175, 176, 213):
            continue
        move = dispatch[2]
        require(dispatch[:4] == [478, 478, move, 214 if move == 213 else 177]
                and row["status"] == "matched", row["id"])
        reserve_counts[move] += 1
        found.setdefault(move, row["id"])
    require(reserve_counts == {174: 4, 175: 4, 176: 4, 213: 4}, reserve_counts)
    for group, count in (("team", 64), ("tag", 8), ("sequels", 12), ("stunts", 48)):
        report = json.loads((teams / group / "peacock.json").read_bytes())
        require(report["simulator_sha256"] == digest and report["character"] == "peacock" and
                report["cases"] == len(report["results"]) == count and
                report["counts"] == Counter(r["status"] for r in report["results"]) == {"matched": count}, group)
        for row in report["results"]:
            if group == "team":
                for choice in row["original"]["selected"]:
                    path = choice["path"]
                    if path and path[0] in ("Possibly_Called_A1_SameTime", "Possibly_Called_A2_SameTime",
                                             "Possibly_Called_Kara") and "Assist_Called" in path:
                        found.setdefault(path[0], row["id"])
            if group == "tag" and len(row["path"]) >= 2:
                found.setdefault(row["path"][0], row["id"])
            if group == "sequels" and row.get("debit_tick") is not None:
                found.setdefault(row["command"], row["id"])
            if group == "stunts" and row.get("switch_path", [])[:1] == [497]:
                found.setdefault(497, row["id"])
    return found


def classify_all(review, table, observed, team):
    queue = list(classify(review, "peacock"))
    inventory = json.loads((review / "peacock/inventory.json").read_bytes())
    lookup = {r["target"]: r for r in inventory["destinations"]}
    require(len(queue) == 72 and len(lookup) == 136 and inventory["input_links"] == 7654, "inventory")
    require(sum(len(lookup[q["target"]]["links"]) for q in queue) == 1989, "input link count")
    for q in queue:
        target = q["target"]
        require(table["moves"][target]["name"] == q["name"], q)
        sample = None
        pairs = []
        for row in observed:
            for tick, source, chosen in row["select"]:
                if chosen == target and source in q["sources"]:
                    links = [link[1] for link in lookup[target]["links"] if link[0] == source]
                    require(links and all(table["moves"][source]["transitions"][j]["target"] == target
                                          for j in links), q)
                    pairs.append(source)
                    if sample is None:
                        sample = dict(case=row["id"], source=source, tick=tick, input_ordinals=links)
        if sample:
            result = "point selector"
        elif target in team or q["name"] in team:
            result = "team selector"
            sample = dict(case=team.get(target, team.get(q["name"])))
        elif target == 409 and any([406, 409] == edge[1:] for r in observed for edge in r["select"]):
            result = "displayed only"
        elif target in (540, 542, 544, 546):
            result = "intro selector separate"
        else:
            raise AssertionError(q)
        yield dict(target=target, name=q["name"], route=q["route"], prior=q["observation"],
                   incoming=len(lookup[target]["links"]), result=result, point_origins=sorted(set(pairs)),
                   example=sample)


def campaign(args, digest, sampled, results):
    """Count distinct point streams once, excluding the 31 repeated selections."""
    hashes = {
        "58c02c1a922723c585d0720d688721add5cf0a31c2577e18250caa819650d4d5",  # survey
        "cc0706324808f38bf1978d66914e2030a0967216c9108d5f3aafff5b265404df",  # point
        "f935a13b210f8fdb89c54ca889ed4807fc9971e3806850bae65abaad192fbe27",  # corners
        "37b77743bdee837bf3034016db2f0caefcd8a977f6d64dadb1752627637523d7",  # recovery
        "a3bc707690bab220786c96f33b9caf25be30da680548ca2bccf8bdcfd3fa9127",  # outcomes
    }
    ids = {c["id"] for c in [*suite.generate(), *landing_inputs()]}
    counts = Counter(matched=192, unreached=8)
    ticks = 29264 + 1088
    repeated = {c["id"]: (c, r["native"]) for c, r in zip(sampled, results, strict=True)}
    for folder in args.campaign:
        inputs = lines(folder / "peacock/inputs.jsonl")
        report = read_report(folder, "peacock", inputs)
        require(report["inputs_sha256"] in hashes and report["simulator_sha256"] == digest
                and all(map(gameplay_match, report["results"])), folder)
        hashes.remove(report["inputs_sha256"])
        require(ids.isdisjoint(row["id"] for row in inputs), folder)
        for case, row in zip(inputs, report["results"], strict=True):
            name = case["id"]
            if name in repeated:
                original_case, native = repeated.pop(name)
                cache = args.point_cache if ".first-" in name else args.previous
                frames, reason = runner.read_trace(cache / row["reference_bank"] / (runner.key(case) + ".z"))
                require(case == original_case and not reason and runner.key(frames) == native, name)
        ids.update(row["id"] for row in inputs)
        counts.update(report["counts"])
        ticks += report["checked"]
    require(not repeated and not hashes and len(ids) == 1840 and counts == {"matched": 1744, "unreached": 96}
            and ticks == 286096, "combined point coverage")
    print(len(ids), "distinct point IDs,", ticks, "ticks,", dict(counts))


def priority(oracle):
    """Selector probes only. These controlled slot values are never graded as combat inputs."""
    scene = oracle.collision
    ties = examined = 0
    for other in ("peacock", "filia"):
        for side in (0, 1):
            for right in (True, False):
                tables = (oracle.table("peacock"), oracle.table(other))
                scene.sides = tables[::-1] if side else tables
                scene.meter = [500, 500]

                def setup(source):
                    point = scene.participants(oracle, right, 1500, 100)[side]
                    point.current = source
                    point.move = point.tables.moves[source]
                    point.native.put(point.actor + 0x2ec, "I", point.tables.prepare(source))
                    point.set(0x27, source)
                    point.set(0x1b, 1)
                    return point

                for source in (415, 416):
                    for block in (0, 1):
                        for grounded in (0, 1):
                            for key in (0, 4, 5, 6):
                                point = setup(source)
                                point.set(5, grounded)
                                point.set(7, block)
                                point.set(0x35, 15)
                                point.set(0x34, 0)
                                point.sample(key)
                                links = point.move["transitions"]
                                earlier, later = links[6], links[8]
                                require((earlier["target"], later["target"]) == (414, 409), source)
                                a = point.matches(earlier["condition"], buffered=True)
                                b = point.matches(later["condition"], buffered=True)
                                require(a == bool(block) and b == bool(block and grounded and key), "guard predicate")
                                point.select()
                                require(point.current == (414 if block else 371 if grounded else source), source)
                                ties += int(a and b)
                                examined += 1
    require((examined, ties) == (256, 48), "incomplete selector controls")
    print(examined, "guard scans,", ties, "ties")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reports", "cache", "teams", "review", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--before", type=Path, help="Earlier W52 transition report")
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--campaign", nargs=5, type=Path, help="Five previous point suite folders for this build")
    parser.add_argument("--previous", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--point-cache", type=Path)
    parser.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    if args.campaign and not args.point_cache:
        parser.error("Provide --point-cache with --campaign to compare the original point samples")
    digest = runner.filia.digest(args.build / "filia-trace.exe")
    cases, evidence = trials(args.reports, args.cache, digest)
    if args.before:
        compare_before(args.before, cases, evidence)
    teams = separate(args.teams, digest)
    dump = args.build / "skullgirls-foit-dump.exe"
    review = json.loads((args.review / "summary.json").read_bytes())
    require(review["dump_sha256"] == runner.filia.digest(dump) and
            review["table_sha256"] == runner.filia.digest(args.data / "characters-foits.gfs"), "review assets")
    table = load_table("peacock", dump, args.data)
    suite.roster_native.install()
    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
    priority(runner.oracle)
    land = landing(args.build, runner.oracle, args.data)
    check_landing(land)
    rows = list(classify_all(args.review, table, evidence + land, teams))
    totals = Counter(row["result"] for row in rows)
    require(totals == {"point selector": 54, "team selector": 13, "displayed only": 1,
                       "intro selector separate": 4}, totals)
    if args.campaign:
        campaign(args, digest, cases[192:], evidence[192:])
    save_rows(args.out, rows)
    suite.save_json(args.out.with_suffix(".landing.json"), dict(simulator_sha256=digest, results=land))
    print(digest, totals, "192 new + 31 historical + 8 held landings")


if __name__ == "__main__":
    main()
