"""Compare Peacock's earned knockdown and projectile OTG through complete recovery."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

from filia_inventory import D, F, HP, HK, LK
from original_camera import OriginalCamera
import peacock_transition_audit as point
import roster_live_contacts
import roster_point_projectile
from roster_first_pass import save_json, save_rows

runner = point.runner
ROOT = point.ROOT


def generate():
    for label, when, button, move, sweep in (
            ("sweep-control", None, None, 133, True),
            ("bang-standing", 60, HP, 167, False),
            ("bang-bounce", 50, HP, 167, True),
            ("bang-floor", 60, HP, 167, True),
            ("george-floor", 49, LK, 190, True)):
        keys = [0] * 300
        if sweep:
            keys[4] = D | HK
            keys[5:when or 20] = [D] * ((when or 20) - 5)
        if when is not None:
            keys[when:when + 3] = [D, D | F, F | button]
        for case in point.trial("otg-" + label, 118, move, move, keys, category="live-otg",
                                gap=95, tail=0, require_source=False):
            yield dict(case, otg_family=label)


def outcomes(case, frames, contacts):
    """Credit only observed native effects, with explicitly declared negative controls."""
    family = case["otg_family"]
    mirror = case["opponent"] == "peacock"
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    landed = [event for event in contacts if not event["blocked"] and not event["capture"]]
    second = family not in ("sweep-control", "bang-standing") and not (family == "bang-floor" and not mirror)
    expected_hits = 2 if second else 1
    if len(landed) != expected_hits or frames[-1][actor + "hits"] != expected_hits:
        raise ValueError("Original did not reach the declared hit control " + case["id"])
    otgs = [event for event in landed if event["after"]["name"] == "OTG_Hit_Front_Start"]
    if len(otgs) != int(second):
        raise ValueError("Original did not reach the declared OTG control " + case["id"])
    if family != "bang-standing":
        first = landed[0]
        if first["tick"] != 21 or first["source_move"] != 133 or first["after"]["name"] != "Hit_Tripped":
            raise ValueError("Knockdown was not earned by the ordinary sweep " + case["id"])
    if second:
        contact = otgs[0]
        tags = set(contact["before"]["categories"])
        required = {OriginalCamera.hash("Knockdown"), OriginalCamera.hash("DownFront")}
        if not contact["before"]["name"].startswith("OnFloor_Front_") or not required <= tags:
            raise ValueError("OTG did not come from the live knockdown " + case["id"])
        if contact["child"] not in (22, 28):
            raise ValueError("Missing real projectile contact " + case["id"])
    if frames[-1][actor + "move"] != 20 or frames[-1][victim + "move"] != 20:
        raise ValueError("Both fighters did not finish recovery " + case["id"])
    life = 13850 if second and family == "george-floor" else 14050 if second else 15150 if family == "bang-standing" else 14400
    if frames[-1][victim + "life"] != life:
        raise ValueError("Unexpected native damage " + case["id"])
    return dict(hits=expected_hits, otg=bool(second), contacts=landed,
                ground_otg=bool(otgs and otgs[0]["before"]["y"] == 0),
                final_life=life, intentional_missed_followup=family == "bang-floor" and not mirror)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--native-only", action="store_true")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    binary, dump = args.build / ("filia-trace" + runner.EXT), args.build / ("skullgirls-foit-dump" + runner.EXT)
    point.roster_native.install()
    sources = runner.dependencies(args, dump, "peacock")
    for name in ("peacock_live_otg", "roster_live_contacts", "peacock_transition_audit", "roster_point_projectile"):
        path = ROOT / "scripts" / (name + ".py")
        sources[path.name] = runner.filia.digest(path)
    key = runner.key(sources)
    cache = (args.cache or args.out / ".reference") / key
    cache.mkdir(parents=True, exist_ok=True)
    cases = list(generate())
    runner.validate(cases)
    save_rows(args.out / "inputs.jsonl", cases)
    originals = {}
    oracle = None
    for case in cases:
        path = cache / (runner.key(case) + ".z")
        if not path.exists() or args.fresh:
            if oracle is None:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                oracle = runner.oracle
                roster_point_projectile.configure(oracle)
            frames, contacts = roster_live_contacts.trace(oracle, case)
            bank = dict(case=case, frames=frames, contacts=contacts)
            path.write_bytes(zlib.compress(runner.encode(bank)))
        bank = json.loads(zlib.decompress(path.read_bytes()))
        if bank["case"] != case or len(bank["frames"]) != 300:
            raise ValueError("Changed or incomplete original input " + case["id"])
        originals[case["id"]] = bank
        if len(originals) % 8 == 0:
            print(len(originals), "complete original live-contact traces", flush=True)
    if args.native_only:
        results = [dict(id=case["id"], **outcomes(case, originals[case["id"]]["frames"],
                                                originals[case["id"]]["contacts"])) for case in cases]
        save_json(args.out / "native.json", dict(sources=sources, results=results))
        return 0
    digest = runner.filia.digest(binary)
    normal = runner.host(binary, args.data, cases, False)
    restored = runner.host(binary, args.data, cases, True)
    reverse = runner.host(binary, args.data, list(reversed(cases)), False)
    if normal != reverse:
        raise ValueError("Order-dependent host playback")
    results = []
    for case in cases:
        name = case["id"]
        bank = originals[name]
        result = runner.compare(case, normal[name], restored[name], bank["frames"], None)
        result["native_outcome"] = outcomes(case, bank["frames"], bank["contacts"])
        result["original"] = runner.key(bank)
        results.append(result)
    if digest != runner.filia.digest(binary):
        raise ValueError("Changed host binary")
    counts = Counter(row["status"] for row in results)
    report = dict(host=digest, sources=sources, original_key=key, cases=len(cases), counts=counts,
                  checked=sum(row["checked"] for row in results), order_checked=True,
                  rollback_differences=sum(bool(row.get("rollback")) for row in results),
                  confirmed_otg=sum(row["native_outcome"]["otg"] for row in results),
                  confirmed_ground_otg=sum(row["native_outcome"]["ground_otg"] for row in results),
                  missed_followup_notes=sum(row["native_outcome"]["intentional_missed_followup"] for row in results),
                  results=results)
    save_json(args.out / "report.json", report)
    print(dict(counts), report["checked"], "ticks", flush=True)
    for row in results:
        if row["status"] != "matched":
            print(row["id"], row.get("first"), flush=True)
    return int(counts["matched"] != len(cases))


if __name__ == "__main__":
    sys.exit(main())
