"""Compare absolute two-player inputs with the offline x86 fixture and replay a rollback."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import zlib

from filia_reference import UnsupportedTransition
import roster_anchors
import roster_animation_flags
import roster_categories
import roster_predicates
import roster_visuals
import roster_throw_camera
import roster_rushhour
import roster_extensions as extensions
import roster_spawn_stage as spawns
import roster_tear_chain
import roster_weight_facing
import roster_laser_tags
import roster_release_stop
import roster_contact_motion
import roster_wall_impact
import roster_point_release
from filia_inventory import LP, LK
from roster_inventory import CHARACTERS, VERIFIED_OPPONENTS, load_table
from roster_reference import RosterReference

filia = importlib.import_module("compare-filia")
ROOT, EXT = filia.ROOT, filia.EXT
REQUIRED = {"tick", *(prefix + key for prefix in ("", "p2_")
                     for key in (*filia.REQUIRED, "eligible", "hits", "blocked", "life", "stop", "holding"))}


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def key(value):
    return hashlib.sha256(encode(value)).hexdigest()


def save(path, content):
    temporary = path.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


# Check the newest dependency first so unaffected throws keep their prior
# laser, weight and wall-collision observations in the existing cache.
SCENE_FIXES = (roster_point_release, roster_tear_chain, roster_weight_facing, roster_laser_tags, roster_release_stop,
               roster_contact_motion, roster_wall_impact)


def dependencies(args, dump, character=None):
    paths = [args.exe, dump, args.data / "characters-foits.gfs", ROOT / "scripts/filia_reference.py",
             ROOT / "scripts/roster_reference.py", *sorted(ROOT.glob("scripts/original_*.py"))]
    if getattr(args, "fast", False):
        paths.append(ROOT / "scripts/roster_fast.py")
    if character is not None:
        paths.append(ROOT / "scripts/roster_anchors.py")
        if character in ("umbrella", "cerebella"):
            paths.append(ROOT / "scripts/roster_predicates.py")
        if character in ("annie", "marie"):
            paths.append(ROOT / "scripts/roster_categories.py")
        for adapter in (roster_visuals, roster_animation_flags, roster_throw_camera, roster_rushhour):
            if character in adapter.CHARACTERS:
                paths.append(Path(adapter.__file__))
    sources = {p.name: filia.digest(p) for p in paths}
    if character is not None:
        sources.update(extensions.hashes(character, filia.digest))
        sources.update(spawns.hashes(character, filia.digest))
        for adapter in SCENE_FIXES:
            if character in adapter.CHARACTERS:
                path = Path(adapter.__file__)
                sources[path.name] = filia.digest(path)
    sys.path.insert(0, str(args.modules))
    try:
        for name in ("unicorn", "pefile"):
            package = importlib.metadata.distribution(name)
            sources[name] = package.version
            for file in package.files or ():
                if str(file).endswith((".dll", ".so", ".dylib", ".py")):
                    sources[str(file)] = filia.digest(Path(package.locate_file(file)))
    finally:
        sys.path.pop(0)
    sources["python"] = sys.version
    return sources


def validate(cases):
    filia.validate(cases)
    for c in cases:
        if (c["character"] not in CHARACTERS or c["opponent"] not in (*VERIFIED_OPPONENTS, c["character"])
                or type(c["player"]) is not int or c["player"] not in (1, 2)
                or "recovery_source" in c or type(c["expected_move"]) is not int
                or c["expected_move"] < 0 or not c.get("intent")):
            raise ValueError(f"Invalid or deferred setup for {c['id']}")


def serialize(cases):
    for c in cases:
        first, second = c["character"], c["opponent"]
        if c["player"] == 2:
            first, second = second, first
        line = next(filia.serialize([dict(c, opponent=second)]))
        yield line.replace(" ", " " + first + " ", 1)


def host(binary, data, cases, restore):
    flag = "--restore" if restore else "--roster"
    rows = list(reversed(cases)) if restore else cases
    raw = subprocess.check_output([binary, data, flag], input="".join(serialize(rows)).encode(), timeout=600)
    return filia.parse(raw, rows)


def configure(oracle):
    roster_anchors.configure(oracle)
    roster_predicates.configure(oracle)
    roster_categories.configure(oracle)
    roster_visuals.configure(oracle)
    roster_animation_flags.configure(oracle)
    roster_throw_camera.configure(oracle)
    roster_rushhour.configure(oracle)


def init_oracle(exe, dump, data, modules, fast):
    global oracle, config
    config = exe, dump, data, modules, fast
    backend = RosterReference
    if fast:
        from roster_fast import FastRosterReference
        backend = FastRosterReference
    oracle = backend(exe, dump, data, module_dir=modules)
    configure(oracle)
    extensions.configure(oracle)
    spawns.configure(oracle)
    for adapter in SCENE_FIXES:
        adapter.configure(oracle)


def measure(task):
    case, path = task
    global oracle
    if oracle is None:
        init_oracle(*config)
    try:
        write_trace(oracle, case, path)
        return None
    except Exception as exc:
        # A stopped Unicorn instance cannot run another case. Replay the
        # complete stream from a clean image with instruction counting.
        oracle = None
        try:
            clean = RosterReference(*config[:4])
            configure(clean)
            extensions.configure(clean)
            spawns.configure(clean)
            for adapter in SCENE_FIXES:
                adapter.configure(clean)
            write_trace(clean, case, path)
            return None
        except Exception as retry:
            return f"{type(exc).__name__}: {exc}, isolated retry: {type(retry).__name__}: {retry}"


def write_trace(reference, case, path):
    expected, reason = [], None
    try:
        expected.extend(reference.run_case(case))
    except UnsupportedTransition as exc:
        reason = str(exc)
    except ValueError as exc:
        # Record variants use the same bounded native predicate packer as
        # move links. A representational limit ends the measured prefix.
        if str(exc) not in ("Unknown command predicate", "Unexpected command layout",
                            "Command condition too large"):
            raise
        reason = f"tick {len(expected)}, {exc}"
    if len(expected) > len(case["frames"]) or (not reason and len(expected) != len(case["frames"])):
        raise ValueError(f"Truncated original run for {case['id']}")
    save(path, zlib.compress(encode([expected, reason]), level=2))


def read_trace(path):
    expected, reason = json.loads(zlib.decompress(path.read_bytes()))
    for tick, row in enumerate(expected):
        if row.get("tick") != tick or not REQUIRED <= row.keys():
            raise ValueError(f"Invalid reference at {path} tick {tick}, missing {REQUIRED - row.keys()}")
    return expected, reason


def trace_path(case, sources, cache, fresh):
    """The original named-point fix changes linked captures only.

    The fixture reads these keys only inside _Throw.attach. Its lifetime
    starts at capture and is recorded by holding. Always resample throw
    attempts, captures and incomplete capture paths with every key.
    """
    item = key(case) + ".z"
    path = cache / key(sources) / item
    if fresh or path.exists():
        return path
    for adapter in SCENE_FIXES:
        name = Path(adapter.__file__).name
        if name not in sources:
            continue
        previous = dict(sources)
        del previous[name]
        prior = trace_path(case, previous, cache, False)
        if prior.is_file() and not adapter.affects(case, *read_trace(prior)):
            return prior
        return path
    if "spawn/roster_spawn_stage.py" in sources:
        prior = spawns.prior_trace(
            case, sources, lambda base: trace_path(case, base, cache, False), read_trace)
        return prior or path
    if "ext/roster_extensions.py" in sources:
        prior = extensions.prior_trace(
            case, sources, lambda base: trace_path(case, base, cache, False), read_trace)
        return prior or path
    previous = dict(sources)
    for adapter in (roster_throw_camera, roster_rushhour):
        if previous.pop(Path(adapter.__file__).name, None) is None:
            continue
        prior = trace_path(case, previous, cache, fresh)
        if prior.exists() and not adapter.affects(case, *read_trace(prior)):
            return prior
        return path
    for adapter in (roster_visuals, roster_animation_flags):
        if previous.pop(Path(adapter.__file__).name, None) is None:
            continue
        prior = trace_path(case, previous, cache, fresh)
        if prior.exists() and not adapter.affects(case["character"], read_trace(prior)[1]):
            return prior
        return path
    if previous.pop("roster_predicates.py", None) is not None:
        # Older command packers explicitly stopped at every flag-4
        # comparison. Resample those prefixes with the native random draw.
        prior = cache / key(previous) / item
        if prior.exists():
            _, reason = read_trace(prior)
            if not reason or "Unknown command predicate" not in reason:
                return prior
    if case["category"] == "throw" or case["intent"] in ("throw", "tech"):
        return path
    previous.pop("roster_anchors.py")
    old = cache / key(previous) / item
    if old.exists():
        frames, reason = read_trace(old)
        if ((not reason or " child " in reason or "simultaneous strikes" in reason) and
                all(not f["holding"] and not f["p2_holding"] for f in frames)):
            return old
    return path


def outcome(case, frames):
    """Validate the original action and its contact. Called only on complete traces."""
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    target = case["expected_move"]
    intent = case["intent"]
    start = next((i for i, r in enumerate(frames) if r[who + "move"] == target), None)
    if intent == "reject":
        return None if start is None else "accepted below the meter threshold"
    if start is None:
        return f"did not enter {target}"
    if "source_move" in case:
        prior = [r for r in frames[:start] if r[who + "move"] == case["source_move"]]
        if not prior or (case["category"] == "cancel" and not prior[-1][who+"hits"]):
            return "missing required source move or cancel contact"
    last = frames[-1]
    hits, blocks = last[who + "hits"], last[who + "blocked"]
    previous = frames[start - 1] if start else {}
    if intent == "move":
        return None
    if intent == "hit":
        if hits <= previous.get(who + "hits", 0) or blocks:
            return "expected an unblocked hit after move entry"
    elif intent == "block":
        if blocks <= previous.get(who + "blocked", 0) or hits:
            return "expected a block after move entry"
    elif intent == "miss":
        if hits or blocks or any(r[who + "holding"] for r in frames):
            return "unexpected contact"
    elif intent in ("throw", "tech"):
        held = any(r[who + "holding"] for r in frames)
        damaged = last[other + "life"] < frames[0][other + "life"]
        if not held or last[who + "holding"] or blocks or damaged != (intent == "throw"):
            return "expected capture, release and correct damage outcome"
        if intent == "throw" and not hits:
            return "missing damaging throw hit"
        if intent == "tech" and (case["category"] == "throw" or not hits):
            # A throw can award its first hit only after the tech window.
            # Require a real escape input during capture and entry into
            # the requested ThrowTeched record on the release tick.
            if not (start and frames[start - 1][who + "holding"] and not frames[start][who + "holding"]):
                return "missing release into the requested tech"
            buttons = LP | LK
            if not any(frame[who + "holding"] and keys[2 - case["player"]] & buttons == buttons
                       for frame, keys in zip(frames[:start], case["frames"][:start], strict=True)):
                return "missing tech input during capture"
            if any(frame[other + "life"] != frames[0][other + "life"] for frame in frames):
                return "damage during tech"
    elif intent == "trade":
        if not any(a["hits"] < b["hits"] and a["p2_hits"] < b["p2_hits"]
                   and any(r[other + "move"] == target for r in frames[:i + 1])
                   for i, (a, b) in enumerate(zip(frames, frames[1:]), 1) if i >= start):
            return "no simultaneous hit"
    else:
        return f"unimplemented intent {intent}"
    return None


def compare(c, actual, restored, expected, reason):
    # Preserve the Filia comparator's precise equality and first divergent frame.
    result = filia.compare(c, actual, expected, reason)
    prefix = "" if c["player"] == 1 else "p2_"
    result.update(player=c["player"], opponent=c["opponent"], facing_right=c["facing_right"],
                  intent=c["intent"], observed_moves=sorted({f[prefix+"move"] for f in actual}),
                  reference_moves=sorted({f[prefix+"move"] for f in expected}))
    result["reference_reached"] = c["expected_move"] in result["reference_moves"]
    failure = None if reason else outcome(c, expected)
    if expected:
        result["hits"] = expected[-1][prefix+"hits"]
        result["blocked"] = expected[-1][prefix+"blocked"]
    if failure:
        result["outcome_error"] = failure
    if actual != restored:
        for tick, (a, b) in enumerate(zip(actual, restored, strict=True)):
            if a != b:
                result["rollback"] = dict(tick=tick, differences={k: [a[k], b[k]] for k in a if a[k] != b[k]})
                break
    result["status"] = ("different" if result.get("first") or "rollback" in result else
                        "unsupported" if reason else "unreached" if failure else "matched")
    return result


def check_controls(cases, results):
    by_id = {c["id"]: (c, r) for c, r in zip(cases, results, strict=True)}
    for c, r in by_id.values():
        if (c["intent"] != "reject" and "control_id" not in c) or r["status"] != "matched":
            continue
        control, status = by_id.get(c["control_id"], ({}, {}))
        meter = list(c["meter"])
        side = c["player"] - 1
        meter[side] = c.get("control_meter", meter[side] + 1)
        if (meter[side] <= c["meter"][side] or status.get("status") != "matched"
                or control["intent"] != "move" or control["meter"] != meter
                or any(control.get(k) != c.get(k) for k in ("character", "opponent", "player", "gap", "x",
                                                             "expected_move", "frames", "facing_right"))):
            r.update(status="unsupported", reason="missing successful at-threshold control")


def run_character(args, name, cases, pool, sources):
    validate(cases)
    folder = args.out / name
    folder.mkdir(parents=True, exist_ok=True)
    bank = args.cache / key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    binary = args.build / ("filia-trace" + EXT)
    simulator = filia.digest(binary)
    start = time.perf_counter()
    inputs = b"".join(encode(c) + b"\n" for c in cases)
    comparator = key({path.name: filia.digest(path) for path in
                      (Path(__file__), Path(filia.__file__), ROOT / "scripts/filia_inventory.py")})
    report_file = folder / "report.json"
    if args.resume and not args.fresh and report_file.exists() and (folder / "inputs.jsonl").exists():
        from roster_status import read_report
        if (folder / "inputs.jsonl").read_bytes() == inputs:
            previous = read_report(args.out, name, cases)
            if (previous["simulator_sha256"] == simulator and previous["reference_hashes"] == sources
                    and previous.get("comparator_sha256") == comparator
                    and not previous["counts"].get("error")):
                counts = Counter(previous["counts"])
                print(f"{name}: kept checked report {dict(counts)}, {previous['checked']} frames", flush=True)
                return 1 if counts["different"] else 2 if counts["matched"] != len(cases) else 0
    save(folder / "inputs.jsonl", inputs)
    paths = [trace_path(c, sources, args.cache, args.fresh) for c in cases]
    pending = [(c, path) for c, path in zip(cases, paths) if args.fresh or not path.is_file()]
    print(f"{name}: {len(cases)} inputs, {len(pending)} original traces to generate", flush=True)
    tasks = {c["id"]: pool.submit(measure, (c, path)) for c, path in pending}
    results, fields = [], set()
    with ThreadPoolExecutor(max_workers=2) as hosts:
        for offset in range(0, len(cases), args.batch):
            batch = cases[offset:offset+args.batch]
            play, replay = [hosts.submit(host, binary, args.data, batch, restore) for restore in (False, True)]
            actual, restored = play.result(), replay.result()
            for index, c in enumerate(batch, offset):
                ident = c["id"]
                error = tasks[ident].result() if ident in tasks else None
                frames, reason = ([], error) if error else read_trace(paths[index])
                for row in frames:
                    fields.update(row)
                result = compare(c, actual[ident], restored[ident], frames, reason)
                result["reference_bank"] = paths[index].parent.name
                if error:
                    result.update(status="error", error=error)
                results.append(result)
            save(folder / "progress.json", encode(dict(generated=len(cases), simulator_sha256=simulator,
                                                       original=key(sources), results=results)))
            print(name, len(results), dict(Counter(r["status"] for r in results)), flush=True)
    if simulator != filia.digest(binary) or sources != dependencies(args, args.build / ("skullgirls-foit-dump" + EXT), name):
        raise RuntimeError("Dependencies changed during replay, rerun before accepting")
    check_controls(cases, results)
    counts = Counter(r["status"] for r in results)
    summary = dict(character=name, cases=len(results), checked=sum(r["checked"] for r in results),
                   frames=sum(r["frames"] for r in results), counts=counts,
                   matched_frames=sum(r["frames"] for r in results if r["status"] == "matched"),
                   rollback_differences=sum("rollback" in r for r in results),
                   simulator_sha256=simulator, reference_key=key(sources), reference_hashes=sources,
                   comparator_sha256=comparator,
                   fast=args.fast,
                   inputs_sha256=hashlib.sha256(inputs).hexdigest(), compared_fields=sorted(fields),
                   cached=len(cases)-len(tasks), elapsed_s=round(time.perf_counter()-start, 2),
                   categories={k: Counter(r["status"] for r in results if r["category"] == k)
                               for k in sorted({r["category"] for r in results})}, results=results)
    save(folder / "report.json", json.dumps(summary, indent=2, allow_nan=False).encode())
    print(f"{name}: {dict(counts)}, {summary['checked']}/{summary['frames']} frames, "
          f"{summary['rollback_differences']} replay differences, {summary['elapsed_s']}s", flush=True)
    return 1 if counts["different"] or counts["error"] else 2 if counts["matched"] != len(results) else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-results")
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--batch", type=int, default=128)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--resume", action="store_true", help="Reuse complete reports with identical inputs, "
                        "binary, reference and comparison code. Prefer --fresh to remeasure all originals.")
    parser.add_argument("--fast", action="store_true", help="Use mapped scratch memory and the x86 watchdog")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--category", action="append")
    parser.add_argument("--filter", default=".")
    args = parser.parse_args()
    if min(args.jobs, args.batch) < 1:
        parser.error("jobs and batch must be positive")
    dump = args.build / ("skullgirls-foit-dump" + EXT)
    custom = None
    if args.cases:
        custom = [json.loads(line) for line in args.cases.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        validate(custom)
    names = args.character or ([n for n in CHARACTERS if any(c["character"] == n for c in custom)]
                               if custom else CHARACTERS)
    codes = []
    with ProcessPoolExecutor(args.jobs, initializer=init_oracle,
                             initargs=(args.exe, dump, args.data, args.modules, args.fast)) as pool:
        for name in names:
            if custom:
                rows = [r for r in custom if r["character"] == name]
            else:
                from roster_scenarios import generate_scenarios
                rows = generate_scenarios(load_table(name, dump, args.data))
            selected = {r["id"] for r in rows if re.search(args.filter, r["id"])
                        and (not args.category or r["category"] in args.category)}
            controls = {r["control_id"] for r in rows if r["id"] in selected and "control_id" in r}
            rows = [r for r in rows if r["id"] in selected or r["id"] in controls]
            codes.append(run_character(args, name, rows, pool, dependencies(args, dump, name)))
    return 1 if 1 in codes else max(codes)


if __name__ == "__main__":
    sys.exit(main())
