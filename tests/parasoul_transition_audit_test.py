"""Require unchanged public comparisons and classify the remaining Parasoul inputs."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import parasoul_transition_audit as audit
from roster_command_review import classify
from roster_first_pass import save_rows
from roster_inventory import load_table
from roster_status import gameplay_match

runner = audit.runner
INPUT = "62f5965c9bd2f45708ae9d19734b8af7851aa07f79e005c14c187cfa83f4b7cd"
NEW = "0b2e5aab2bac5365a3bdb1ddf5d658c227d4c5d7c00f31cc1d5a4a26cabfd8a5"
SAMPLES = "15882b836acc0a05cdfde6e4e023691b6f70dd4f7219044036083367257256e6"


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def trials(folder, digest):
    cases = lines(folder / "inputs.jsonl")
    report = json.loads((folder / "report.json").read_bytes())
    results = report["results"]
    require(report["simulator_sha256"] == digest and cases == list(audit.generate())
            and report["inputs"] == runner.key(cases) == INPUT, "unverified cases or build")
    require(Counter(r["status"] for r in results) == report["counts"] == {"matched": 88, "unreached": 8}
            and runner.key(results) == NEW and len(results) == 96, "unverified new results")
    require(sum(r["checked"] for r in results) == report["ticks"] == 15632, "duration")
    for case, row in zip(cases, results, strict=True):
        check_id = case["id"]
        frames, reason = runner.read_trace(folder / "native" / (runner.key(case) + ".z"))
        require(not reason and runner.key(frames) == row["native"] and row["id"] == check_id
                and gameplay_match(row) and len(frames) == row["checked"] == len(case["frames"]), check_id)
        actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
        targets = [m for _, _, m in row["select"]]
        target = case["primary_target"]
        mirror = case["opponent"] == "parasoul"
        if target == 66:
            require(row["status"] == "unreached" and 66 not in targets and 67 not in targets
                    and row["jump_slots"] == [0.0], check_id)
            continue
        require(target in targets and row["status"] == "matched", check_id)
        observations = {
            226: (54, 211), 228: (54, 212), 54: (31, 130), 55: (31, 130),
            399: (45 if mirror else 51, 382), 33: (14, 38), 34: (5, 112), 35: (5, 112),
            163: (5, 112), 21: (40, 452), 36: (40, 450),
        }
        tick, source = observations[target]
        require([tick, source, target] in row["select"]
                and frames[tick][actor + "move"] == case["expected_move"], check_id)
        if target in (226, 228):
            require(frames[108][actor+"hits"] == 0 and frames[109][actor+"hits"] == 1
                    and frames[109][victim+"life"] == 15500
                    and frames[109][victim+"move"] == (356 if mirror else 323)
                    and frames[153][actor+"move"] == 20 and frames[-1][victim+"move"] == 20, check_id)
        if target == 163:
            require(frames[12][actor+"holding"] and not frames[-1][actor+"holding"]
                    and frames[116][actor+"move"] == 24 and frames[-1][victim+"life"] == 14600, check_id)
    samples = lines(folder / "observed.jsonl")
    require(len(samples) == 49 and runner.key(samples) == SAMPLES and sum(r["ticks"] for r in samples) == 7055,
            "historical dispatch or raw reference hashes changed")
    return results + samples


def separate(teams, digest):
    """Actual ordered selectors only. The staged reserve gives separate evidence from the point."""
    found = {}
    for group in ("team", "reserve", "tag", "sequels", "stunts"):
        report = json.loads((teams / group / "parasoul.json").read_bytes())
        require(report["simulator_sha256"] == digest and report["character"] == "parasoul" and
                report["cases"] == len(report["results"]) and
                report["counts"] == Counter(r["status"] for r in report["results"]), group)
        for row in report["results"]:
            if row["status"] != "matched":
                require(group == "reserve" and row["status"] == "unreached", group)
                continue
            if group == "team":
                for choice in row["original"]["selected"]:
                    path = choice["path"]
                    if path and path[0] in ("Possibly_Called_A1_SameTime", "Possibly_Called_A2_SameTime",
                                             "Possibly_Called_Kara") and "Assist_Called" in path:
                        found.setdefault(path[0], row["id"])
            if group == "reserve" and row.get("dispatch", [])[:4] == [504, 504, 218, 219]:
                found.setdefault(218, row["id"])
            if group == "tag" and len(row["path"]) >= 2:
                found.setdefault(row["path"][0], row["id"])
            if group == "sequels" and row.get("debit_tick") is not None:
                found.setdefault(row["command"], row["id"])
            if group == "stunts" and row.get("switch_path", [])[:1] == [523]:
                found.setdefault(523, row["id"])
    return found


def classify_all(review, table, observed, team):
    queue = list(classify(review, "parasoul"))
    inventory = json.loads((review / "parasoul/inventory.json").read_bytes())
    lookup = {r["target"]: r for r in inventory["destinations"]}
    require(len(queue) == 81 and len(lookup) == 150 and inventory["input_links"] == 13943, "inventory")
    require(sum(len(lookup[q["target"]]["links"]) for q in queue) == 2053, "input link count")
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
        elif target == 66:
            result = "negative only"
        elif target == 419 and any([416, 419] == edge[1:] for r in observed for edge in r["select"]):
            result = "displayed only"
        elif target in (562, 564, 566):
            result = "intro selector separate"
        else:
            raise AssertionError(q)
        yield dict(target=target, name=q["name"], route=q["route"], prior=q["observation"],
                   incoming=len(lookup[target]["links"]), result=result, point_origins=sorted(set(pairs)),
                   example=sample)


def campaign(folders, digest):
    """Check the complete nonoverlapping point ID list for this build."""
    hashes = {
        "3e85308cb30e5470881a312fd98f3b7947cf09ffa9651327c393259489d9090d",  # combat
        "4c100d32138742f6dbe61a75fd12dfcdd3dec09b8e90be6fa27cb98f4aff7ecc",  # point
        "b12e3cfe78811197866e4ede27bff2d255c2c9b14e9d6517306ba0b2b95988b9",  # corners
        "18dd1230d3a1c0c11cbef1c5f636a63becb173997601fe2abc0ab46bf5df3497",  # followups
        "3bc36b702aa1622b327d5022c548e0f85d006732997837137cd6c8d49c76eeb4",  # contacts
        "525b04d37949ad2c82e7cb2c10f7e17411bb7bf8740a5d6d5296e53640e2646d",  # outcomes
        "3415eb7e1cb5c0949dbeaab620c91f71f05208174e6ed8855f9e06ce91d9af6d",  # seeded
    }
    ids = {c["id"] for c in audit.generate()}
    counts = Counter(matched=88, unreached=8)
    ticks = 15632
    for folder in folders:
        inputs = lines(folder / "parasoul/inputs.jsonl")
        report = audit.read_report(folder, "parasoul", inputs)
        require(report["inputs_sha256"] in hashes and report["simulator_sha256"] == digest
                and all(map(gameplay_match, report["results"])), folder)
        hashes.remove(report["inputs_sha256"])
        require(ids.isdisjoint(row["id"] for row in inputs), folder)
        ids.update(row["id"] for row in inputs)
        counts.update(report["counts"])
        ticks += report["checked"]
    require(not hashes and len(ids) == 2440 and counts == {"matched": 2294, "unreached": 146}
            and ticks == 390913, "combined point coverage")
    print(len(ids), "point IDs,", ticks, "ticks,", dict(counts))


def priority(oracle):
    """Selector probes only. These controlled slot values are never graded as combat inputs."""
    scene = oracle.collision
    ties = jumps = examined = 0
    for other in ("parasoul", "filia"):
        for side in (0, 1):
            for right in (True, False):
                tables = (oracle.table("parasoul"), oracle.table(other))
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

                for source in (425, 426):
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
                                require((earlier["target"], later["target"]) == (424, 419), source)
                                a = point.matches(earlier["condition"], buffered=True)
                                b = point.matches(later["condition"], buffered=True)
                                require(a == bool(block) and b == bool(block and grounded and key), "guard predicate")
                                point.select()
                                require(point.current == (424 if block else 381 if grounded else source), source)
                                ties += int(a and b)
                                examined += 1
                for ability in (0, 1):
                    point = setup(69)
                    require(point.slot(0x7c) == 0, "default double-jump count")
                    point.set(0x7c, ability)
                    point.set(5, 0)
                    point.sample(0)
                    point.sample(8)
                    point.select()
                    require(point.current == (66 if ability else 69), "double-jump control")
                    jumps += 1
    require((examined, ties, jumps) == (256, 48, 16), "incomplete selector controls")
    print(examined, "guard scans,", ties, "ties,", jumps, "double jump scans")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reports", "teams", "review", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--campaign", nargs=7, type=Path, help="The seven earlier point comparison folders")
    parser.add_argument("--native-selector", action="store_true", help="Also check link priority in the x86 selector")
    parser.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    digest = runner.filia.digest(args.build / "filia-trace.exe")
    evidence = trials(args.reports, digest)
    if args.campaign:
        campaign(args.campaign, digest)
    teams = separate(args.teams, digest)
    dump = args.build / "skullgirls-foit-dump.exe"
    review = json.loads((args.review / "summary.json").read_bytes())
    require(review["dump_sha256"] == runner.filia.digest(dump) and
            review["table_sha256"] == runner.filia.digest(args.data / "characters-foits.gfs"), "review assets")
    table = load_table("parasoul", dump, args.data)
    rows = list(classify_all(args.review, table, evidence, teams))
    totals = Counter(row["result"] for row in rows)
    require(totals == {"point selector": 66, "team selector": 10, "negative only": 1, "displayed only": 1,
                       "intro selector separate": 3}, totals)
    if args.native_selector:
        audit.roster_recovery.roster_native.install()
        runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
        priority(runner.oracle)
    save_rows(args.out, rows)
    print(digest, totals, "96 new + 49 resampled trials")


if __name__ == "__main__":
    main()
