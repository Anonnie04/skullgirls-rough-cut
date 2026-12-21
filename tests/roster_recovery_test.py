"""Guard both assignments, facings and positive recovery outcomes against supplied reports."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_recovery as recovery
from roster_status import gameplay_match


def require(value, message):
    if not value:
        raise ValueError(message)


def check_matrix(rows, name):
    require(len(rows) == len({r["id"] for r in rows}) == 192, f"{name}: missing or duplicate cases")
    groups = defaultdict(dict)
    for c in rows:
        same = c["character"] == name
        side = c["player"]
        opponent = c["opponent"]
        require(same and opponent in ("filia", name) and side in (1, 2), c["id"])
        right = c["facing_right"] == (side == 1)
        keys = tuple(f[side - 1] if right else recovery.filia.mirror(f[side - 1]) for f in c["frames"])
        require(not any(f[2 - side] for f in c["frames"]), c["id"])
        require(c["setup"] in recovery.SOURCES and c["category"] == "recovery", c["id"])
        token = (c["source"], c["primary_target"], c["expected_move"], c["gap"], keys, c["intent"])
        groups[token][opponent, side, right] = c
        stream, = recovery.serialize([c])
        require(stream.split()[8] == f"R{side}:{c['source']}", c["id"])
    require(len(groups) == 24 and all(len(g) == 8 for g in groups.values()), f"{name}: asymmetric inputs")
    require(Counter(r["intent"] for r in rows) == {"hit": 32, "miss": 32, "move": 128}, name)
    require(sum(len(r["frames"]) for r in rows) == 18112, name)


def compare_originals(folder, name, before, cache):
    """Require all earlier native frames, including stops, on every new build."""
    runner = recovery.runner
    previous, latest = (base / name for base in (before, folder))
    raw = (latest / "inputs.jsonl").read_bytes()
    require(raw == (previous / "inputs.jsonl").read_bytes(), f"{name}: changed inputs")
    old, new = (json.loads((d / "report.json").read_bytes()) for d in (previous, latest))
    sources = dict(new["reference_hashes"])
    extension = sources.pop("roster_recovery_contacts.py", None)
    if extension:
        script = Path(recovery.__file__).with_name("roster_recovery_contacts.py")
        require(runner.filia.digest(script) == extension, script)
    require(sources == old["reference_hashes"] and runner.key(sources) == old["reference_key"], name)
    ticks = 0
    for c, a, b in zip(map(json.loads, raw.splitlines()), old["results"], new["results"], strict=True):
        ident = c["id"]
        require(ident == a["id"] == b["id"], ident)
        require(a["reference_bank"] == old["reference_key"] and b["reference_bank"] == new["reference_key"], ident)
        if gameplay_match(a):
            require(b["status"] == a["status"] and gameplay_match(b), f"{ident}: lost previous confirmation")
        if extension:
            path = runner.key(c) + ".z"
            frames, reason = runner.read_trace(cache / a["reference_bank"] / path)
            after, stop = runner.read_trace(cache / b["reference_bank"] / path)
            require(len(frames) == a["checked"] and len(after) == b["checked"] and
                    frames == after[:len(frames)], f"{ident}: original prefix changed")
            if reason is None:
                require(not stop and len(frames) == len(after), ident)
            elif not stop:
                require(len(after) == len(c["frames"]) > len(frames), ident)
        ticks += a["checked"]
    return ticks


def audit(folder, build, name, plan, require_match):
    source = folder / name / ("plan.jsonl" if plan else "inputs.jsonl")
    raw = source.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    check_matrix(rows, name)
    if plan:
        return Counter(planned=len(rows))
    report = json.loads((folder / name / "report.json").read_bytes())
    digest = recovery.runner.filia.digest
    require(report["character"] == name and report["cases"] == len(rows), name)
    require(report["simulator_sha256"] == digest(build / ("filia-trace" + recovery.runner.EXT)), name)
    require(report["inputs_sha256"] == hashlib.sha256(raw).hexdigest(), name)
    require(report["reference_hashes"].get("roster_recovery.py") == digest(Path(recovery.__file__)), name)
    require(report["reference_key"] == recovery.runner.key(report["reference_hashes"]), name)
    totals = Counter()
    counts = Counter()
    for case, r in zip(rows, report["results"], strict=True):
        ident = case["id"]
        require(r["id"] == ident and r["frames"] == len(case["frames"]), ident)
        require(r["reference_bank"] == report["reference_key"], ident)
        counts[r["status"]] += 1
        totals["checked"] += r["checked"]
        if not gameplay_match(r):
            totals["open"] += 1
            if require_match:
                raise ValueError(f"{ident}: {r['status']} {r.get('reason') or r.get('first', {}).get('tick')}")
        elif r["status"] == "matched":
            require(case["expected_move"] in r["reference_moves"] and r["reference_reached"], ident)
            if case["intent"] == "hit":
                require(r["hits"] > 0 and not r["blocked"], ident)
            if case["intent"] == "miss":
                require(not r["hits"] and not r["blocked"], ident)
            totals[case["intent"]] += 1
        else:
            totals["notes"] += 1
    require(totals["checked"] == report["checked"] and counts == report["counts"], name)
    require(report["frames"] == 18112 and not report["rollback_differences"], name)
    return totals


def evidence(folder, name):
    """Summarize the two independent groups after the command and bank audit."""
    path = folder / name / "report.json"
    report = json.loads(path.read_bytes())
    groups = {}
    for key, size, limit in (
            ("knockdown", 128, "Verify the actual knockdown and a subsequent OTG hit from neutral."),
            ("burst", 64, "Verify how the burst opportunity is earned in a live combo.")):
        # Use the input intention, independent of the actual hit result.
        rows = [r for r in report["results"] if (r["intent"] == "move") == (key == "knockdown")]
        require(len(rows) == size, (name, key))
        counts = Counter(r["status"] for r in rows)
        different = [r["id"] for r in rows if not gameplay_match(r)]
        notes = [r["id"] for r in rows if gameplay_match(r) and r["status"] != "matched"]
        gaps = [limit]
        if different:
            gaps.append(f"Recheck {len(different)} unresolved {key} inputs in {path.as_posix()}.")
        groups[key] = dict(status="partial", checked=sum(r["checked"] for r in rows),
                           cases=size, counts=dict(counts), notes=notes, gaps=gaps, open=different,
                           evidence=path.as_posix(), report_sha256=recovery.runner.filia.digest(path),
                           reference_key=report["reference_key"], simulator_sha256=report["simulator_sha256"])
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=recovery.ROOT / "build/parity-release")
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--character", action="append", choices=recovery.CHARACTERS)
    parser.add_argument("--evidence", type=Path, help="Write an audited roster review supplement")
    parser.add_argument("--before", type=Path, help="Require unchanged inputs, native prefixes and old confirmations")
    parser.add_argument("--cache", type=Path, default=recovery.ROOT / "build/.roster-reference")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--require-match", action="store_true")
    args = parser.parse_args()
    if args.plan and args.before:
        parser.error("Prefix validation requires measured inputs")
    if args.evidence and (args.plan or not args.before):
        parser.error("A review supplement requires measured inputs and the previous native bank")
    totals = Counter()
    characters = {}
    for character in args.character or recovery.CHARACTERS:
        totals.update(audit(args.reports, args.build, character, args.plan, args.require_match))
        if args.before:
            totals["prior_ticks"] += compare_originals(args.reports, character, args.before, args.cache)
        if args.evidence:
            characters[character] = evidence(args.reports, character)
    if args.evidence:
        args.evidence.parent.mkdir(parents=True, exist_ok=True)
        recovery.runner.save(args.evidence, json.dumps({"characters": characters}, indent=2).encode())
    print(dict(totals))
