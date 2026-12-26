"""Validate Annie's native Star Power/tag controls and full restored host replay."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import annie_star_team as fixture


def require(ok, message):
    if not ok:
        raise ValueError(message)


def native(report):
    rows = report["results"]
    expected = {(p, r, o) for p in (1, 2) for r in (False, True) for o in ("annie", "filia")}
    actual = {(r["player"], r["right"], r["opponent"]) for r in rows}
    require(len(rows) == len(actual) == report["cases"] == 8 and actual == expected
            and report["full_panel"] and report["counts"] == Counter(r["status"] for r in rows),
            "Incomplete or inconsistent native Star Power matrix")
    require(report["ticks"] == sum(len(r["rows"]) for r in rows) == 7264, "Changed native tick count")
    for r in rows:
        require(r["status"] == "confirmed", r["id"]+" is not an original positive control")
        fs = r["rows"]
        require(r["keys"] == fixture.keys(r["right"]) and len(fs) == 908
                and [f["tick"] for f in fs] == list(range(908)), r["id"]+" changed input/timeline")
        require(any(237 in f["selections"] for f in fs[:100]) and r["managers_created"] == [23]
                and fs[306]["gauge"] > 0 and fs[306]["managers"] == 1,
                r["id"]+" Star Power was not legally acquired")
        require([(h["old_slot"], h["new_slot"], h["tick"]) for h in r["handoffs"]]
                == [(0, 1, 307), (1, 0, 557)], r["id"]+" missing original tag round trip")
        require(all(f["active"] == 1 and f["role"] == 0 and f["managers"] == 1
                    and f["gauge"] == fs[306]["gauge"] for f in fs[307:557]),
                r["id"]+" manager did not preserve the native bench gauge")
        require(fs[-1]["active"] == 0 and fs[-1]["role"] == 1 and fs[-1]["move"] == 21
                and fs[-1]["managers"] == 1 and 0 < fs[-1]["gauge"] < fs[306]["gauge"],
                r["id"]+" original return did not retain live Star Power")
    return rows


def host(rows, text):
    milestones, traces, current = {}, {}, None
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "ANNIE_STAR_TEAM":
            require(len(parts) == 12, "Malformed host Star Power milestone")
            key = int(parts[1]), bool(int(parts[2])), parts[3]
            require(key not in milestones, "Duplicate host Star Power milestone")
            milestones[key] = list(map(float, parts[4:]))
        elif parts[0] == "TRACE_BEGIN":
            current = int(parts[1]), bool(int(parts[2])), parts[3]
            require(current not in traces, "Duplicate host Star Power trace")
            traces[current] = []
        elif parts[0] == "TRACE_END":
            current = None
        elif current is not None:
            require(len(parts) == 12, "Malformed host Star Power frame")
            traces[current].append(list(map(float, parts)))
    require(set(milestones) == set(traces) == {(r["player"], r["right"], r["opponent"]) for r in rows},
            "Incomplete host Star Power matrix")
    compared = []
    for r in rows:
        key = r["player"], r["right"], r["opponent"]
        loaded, returned, loaded_managers, final_managers, ticks, confirmed, restored, complete = milestones[key]
        fs = traces[key]
        require(len(fs) == 601 and [f[0] for f in fs] == list(range(307, 908)) and ticks == 908
                and restored == 1 and complete == 1, r["id"]+" incomplete/restoration failure")
        # The milestone line is six significant digits; full frames use
        # max_digits10 and retain the exact binary32 gauge at the ending.
        expected_final = r["rows"][-1]["gauge"]
        same_final = struct.pack("<f", fs[-1][7]) == struct.pack("<f", expected_final)
        same_loaded = format(loaded, ".6g") == format(r["rows"][306]["gauge"], ".6g")
        resumed = next((i for i, f in enumerate(fs) if f[0] > 557 and f[1] == 0), None)
        step_control = None
        if resumed is not None and resumed > 0:
            prior, following = fs[resumed-1], fs[resumed]
            for before, after in zip(r["rows"], r["rows"][1:]):
                if (after["role"] == 1 and after["move"] == following[6]
                        and struct.pack("<f", before["gauge"]) == struct.pack("<f", prior[7])
                        and struct.pack("<f", after["gauge"]) == struct.pack("<f", following[7])):
                    step_control = dict(host_resume_tick=int(following[0]), native_step_tick=after["tick"],
                                        before=before["gauge"], after=after["gauge"], move=after["move"])
                    break
        continuity = (same_loaded and loaded_managers == final_managers == 1
                      and fs[-1][8] == 1 and returned > 0 and confirmed == 1 and step_control is not None)
        ok = same_final and continuity
        compared.append(dict(id=r["id"], status="matched" if ok else "different",
                             continuity_status="matched" if continuity else "different",
                             resumed_counter_control=step_control,
                             original_loaded=r["rows"][306]["gauge"], host_loaded=loaded,
                             original_final=expected_final, host_final=fs[-1][7],
                             host_final_managers=final_managers, restored=True, full_host_tag_recovery=True,
                             checked=len(fs)))
    return compared


def manifest(path):
    record = json.loads(path.read_bytes())
    for name, expected in record["raw_files"].items():
        local = path.parent/name if name.startswith(("src/", "tests/")) else path.parent/"link"/Path(name).name
        if name == "src/main_menu.cpp" and "patched_main_sha256" in record:
            expected = record["patched_main_sha256"]
        require(local.is_file() and fixture.sha(local) == expected, "Changed pinned host input "+name)
    if "private_patch_sha256" in record:
        patch = path.parent/"annie-star-owner.patch"
        require(fixture.sha(patch) == record["private_patch_sha256"], "Changed private source patch")
    return record["source_aggregate"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reference", type=Path, required=True)
    cli.add_argument("--host", type=Path)
    cli.add_argument("--host-log", type=Path)
    cli.add_argument("--host-manifest", type=Path)
    cli.add_argument("--data", type=Path, default=fixture.ROOT/"runtime/data02")
    cli.add_argument("--build", type=Path, default=fixture.ROOT/"build/roster-w57")
    cli.add_argument("--exe", type=Path, default=fixture.ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=fixture.ROOT/"output/native-compare-deps")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--allow-differences", action="store_true")
    args = cli.parse_args()
    report = json.loads(args.reference.read_bytes())
    rows = native(report)
    args.fast = True
    standard = fixture.runner.dependencies(args, args.build/"skullgirls-foit-dump.exe")
    require(all(report["sources"].get(name) == value for name, value in standard.items()),
            "Changed standard original dependencies")
    # Every scoped native fixture source remains addressable and pinned.
    roots = [fixture.ROOT/"scripts", fixture.ROOT/"tests", fixture.ROOT/"output/native-compare-deps",
             args.data, args.build, args.exe.parent]
    for name, expected in report["sources"].items():
        if name in standard:
            continue
        paths = [base/name for base in roots]
        require(any(path.is_file() and fixture.sha(path) == expected for path in paths),
                "Changed original fixture "+name)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.host:
        before = fixture.sha(args.host)
        run = subprocess.run([args.host, args.data], text=True, capture_output=True)
        text = run.stdout+run.stderr
        (args.out/"host.log").write_text(text, encoding="utf-8")
        require(fixture.sha(args.host) == before and run.returncode in (0, 1), "Host failed or changed")
        results = host(rows, text)
        require(run.returncode != 0 or all(r["continuity_status"] == "matched" for r in results),
                "False host continuity success")
    else:
        require(args.host_log is not None, "Supply --host or --host-log")
        text = args.host_log.read_text(encoding="utf-8")
        results = host(rows, text)
        before = None
    summary = dict(scope="Native Star Power resource milestones and normal/restored complete host tag timelines",
                   original_sha256=fixture.sha(args.reference), host_sha256=before,
                   log_sha256=fixture.sha(args.out/"host.log" if args.host else args.host_log),
                   cases=len(results), counts=Counter(r["status"] for r in results),
                   continuity_counts=Counter(r["continuity_status"] for r in results), results=results,
                   validator_sha256=fixture.sha(__file__),
                   limits=["Native reference omits visual-only children17/24 and full collision-stage scheduling.",
                           "Host normal/restored traces cover all601 post-activation ticks per context.",
                           "Native resource milestone equality does not establish every native team-animation tick."])
    if args.host_manifest:
        summary["host_manifest_sha256"] = fixture.sha(args.host_manifest)
        summary["host_source_aggregate"] = manifest(args.host_manifest)
    (args.out/"comparison.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(summary["counts"], sum(r["checked"] for r in results), "restored host ticks")
    return int(not args.allow_differences and any(r["status"] != "matched" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
