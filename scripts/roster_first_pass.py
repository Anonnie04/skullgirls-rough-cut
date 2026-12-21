"""First pass command inventory and independent, repeatable point scenarios.

Inspect exported transitions, never infer a selected link from a destination.
Only the original's displayed moves serve as observations. Preserve frame-
equal action misses, and keep new trials separate from the baseline.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import roster_inventory as inventory
import roster_scenarios as scenarios
from roster_status import gameplay_match, read_report
from filia_inventory import B, F, D, U, LP, MP, HP, LK, MK, HK, mirror


@dataclass(frozen=True)
class Trial:
    label: str
    target: str
    command: list[int]
    gap: int = 110
    dummy: tuple[int, ...] = ()
    source: str = ""
    category: str = "movement"
    tail: int = 125


def proposals(character):
    """Relative, actor-first masks. Bind the requested destination by name."""
    idle = [0] * 4
    jump = [U] + [0] * 9
    punches = LP | MP
    if character == "parasoul":
        for key, mask in (("WP", LP), ("HP", HP)):
            yield Trial("second-" + key.lower(), "s." + key + "_2nd",
                        idle + [mask] + [0, 0, mask] * 9, source="s." + key, category="contact")
        for key, mask in (("L", LK), ("M", MK), ("H", HK)):
            yield Trial("rapid-air-" + key.lower(), "j.TearToss_RapidFire2_" + key,
                        idle + jump + [D, D | B, B | mask] + [0, 0, mask] * 18,
                        400, source="j.TearToss_ForReal", category="projectile", tail=225)
        yield Trial("float-end", "j.MK_FloatEnd", idle + jump + [MK] * 22,
                    450, source="j.MK", category="contact")
        yield Trial("float-chain", "Reverse_j.WP", idle + jump + [MK] * 12 + [LP, 0, 0] * 4,
                    450, source="j.MK", category="contact")

    elif character == "peacock":
        for stance, direction in (("s", 0), ("c", D)):
            yield Trial("second-" + stance + "-wp", stance + ".WP_2nd",
                        idle + [direction | LP] + [direction, direction, direction | LP] * 6,
                        source=stance + ".WP", category="contact")
        kicks = (("L", LK), ("M", MK), ("H", HK))
        for first, key in kicks:
            for second, follow in kicks:
                if first != second:
                    yield Trial(f"summon-{first.lower()}-{second.lower()}",
                                f"s.LittleBoy_{second}_From_{first}",
                                idle + [D, D | F, F | key] + [0, 0, follow] * 20,
                                600, source=f"s.LittleBoy_{first}_ForReal", category="projectile", tail=210)
    elif character == "umbrella":
        yield Trial("wk-kicks", "j.WK_Kick_D", idle + jump + [LK, 0, 0] * 18,
                    105, source="j.WK", category="contact")
        yield Trial("follow-mp", "s.MP_Followup_Branch",
                    idle + [MP] + [0, 0, MP] * 8, source="s.MP", category="contact")
        yield Trial("float-end", "j.MK_Float_End", idle + jump + [MK] * 22,
                    450, source="j.MK", category="contact")

    else:
        # Repeat the button while the source is active. The FOIT table picks
        # which chain depth exists for this fighter. The observed destination
        # is required. The ordered edge itself is never inferred from timing.
        for stance in ("s", "c", "j"):
            approach = idle + (jump if stance == "j" else [])
            state = D if stance == "c" else 0
            for key, mask in (("WP", LP), ("MP", MP), ("HP", HP), ("WK", LK), ("MK", MK), ("HK", HK),
                              ("LP", LP), ("Jab", LP), ("Short", LK), ("F+HK", F | HK)):
                name = stance + "." + key
                for suffix in ("2nd", "3rd", "4th", "2", "3", "RapidFire"):
                    presses = {"3": 12, "3rd": 12, "4th": 16}.get(suffix, 8)
                    keys = [state | mask] + [state, state, state | mask] * presses
                    yield Trial(scenarios._label(name + "-" + suffix), name + "_" + suffix, approach + keys,
                                source=name, category="contact")
        if character == "marie":
            yield Trial("scrub", "c.LP_scrub_forward", idle + [D | LP, D, D] * 14,
                        source="c.LP", category="contact")
        if character == "cerebella":
            yield Trial("glide", "j.HP_Glide", idle + jump + [HP] * 55, 450,
                        source="j.HP", category="contact")
        if character == "beowulf":
            yield Trial("dash-hp", "j.HP_FromDash", idle + [F, 0, F, 0, HP], source="DashFwd",
                        category="contact")
        if character == "valentine":
            yield Trial("tool-choice", "s.WP_2nd_ToolChoice", idle + [LP, 0, 0] * 10,
                        source="s.WP", category="contact")

    # Start blocking before the dummy strikes. Enter both punches in the
    # initial freeze, and again during blockstun if the first is suppressed.
    for stance, direction in (("s", B), ("c", B | D)):
        yield Trial("pushblock-" + stance, stance + ".PushBlock_Start",
                    idle + [direction] * 9 + [direction | punches, direction, direction] * 4,
                    dummy=tuple(idle + [LP]), category="contact")
    yield Trial("kara-fwd", "s.KaraThrow_Fwd", idle + [LP, LP | LK],
                source={"fukua": "s.Jab", "marie": "s.LP", "blackdahlia": "s.LP"}.get(character, "s.WP"),
                category="contact", tail=230)
    yield Trial("dash-jump", "Jump_Start_Dash_F", idle + [F, 0, F, F, F, U | F], 680, source="DashFwd")


def generate(table):
    slug = table["entity_name"].lower()
    if slug not in inventory.CHARACTERS:
        raise ValueError(f"Unsupported point fighter {slug}")
    moves = table["moves"]
    lookup = {m["name"]: m["index"] for m in moves}
    links = defaultdict(list)
    for move in moves:
        for edge in move["transitions"]:
            if scenarios._reads_input(edge["condition"]):
                links[edge["target"]].append(move["index"])
    cases = []
    for trial in proposals(slug):
        target = lookup.get(trial.target)
        if target not in links:
            continue
        source = lookup[trial.source] if trial.source else None
        public = scenarios._visible(moves, target)
        masks = trial.command + [0] * trial.tail
        dummy = list(trial.dummy) + [0] * (len(masks) - len(trial.dummy))
        for opponent in (slug, "filia"):
            for player in (1, 2):
                for right in (True, False):
                    frames = [[a, b] if player == 1 else [b, a] for a, b in zip(masks, dummy, strict=True)]
                    if right != (player == 1):
                        frames = [[mirror(a), mirror(b)] for a, b in frames]
                    key = f"{slug}.vs-{opponent}.p{player}.first-{trial.label}.{trial.category}.{'r' if right else 'l'}"
                    row = dict(id=key, character=slug, opponent=opponent, player=player,
                               category=trial.category, facing_right=right, gap=trial.gap, intent="move",
                               meter=[500, 500], source=source if source in links[target] else links[target][0],
                               primary_target=target, expected_move=public, requires="", frames=frames)
                    if source is not None and source != public:
                        row["source_move"] = source
                    cases.append(row)
    return cases


def corner_trials(rows):
    """Hold the standing HP close control fixed except for absolute stage X."""
    controls = [c for c in rows if ".s-hp.close." in c["id"]]
    if len(controls) != 8:
        raise ValueError("Expected the eight standing HP close controls")
    result = []
    for case in controls:
        if "x" in case or case["gap"] != 95 or case["intent"] != "hit":
            raise ValueError(case["id"] + " no longer uses the center setup")
        player = case["player"]
        first = 3750 - 90 - (case["gap"] if player == 1 else 0)
        if case["facing_right"] != (player == 1):
            first = 3750 - first
        ident = case["id"].replace(".s-hp.close.", ".first-corner-s-hp.corner.")
        result.append(dict(case, id=ident, category="corner", x=first))
    return result


def save_rows(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(json.dumps(row, separators=(",", ":")) + "\n")


def cohort(path, slug, expected, simulator, *, filtered=False):
    """Use the comparator's immutable input order and control checks."""
    here = path / slug
    if filtered:
        if not (here / "report.json").exists():
            return [], None
        selected = {json.loads(line)["id"] for line in (here / "inputs.jsonl").read_bytes().splitlines()}
        expected = [case for case in expected if case["id"] in selected]
    report = read_report(path, slug, expected)
    if not report or not expected or report["simulator_sha256"] != simulator:
        raise ValueError(f"{slug}: missing report or simulator hash mismatch")
    if any(r["status"] in ("matched", "unreached") and not gameplay_match(r)
           for r in report["results"]):
        raise ValueError(f"{slug}: inconsistent gameplay comparison")
    return list(zip(expected, report["results"], strict=True)), report


def measurements(pairs):
    summary = Counter()
    for case, row in pairs:
        equal = gameplay_match(row)
        summary["tested"] += 1
        summary["ticks"] += row["frames"]
        summary["checked"] += row["checked"]
        summary["equal"] += equal
        summary["equal_ticks"] += row["checked"] if equal else 0
        summary["confirmed"] += row["status"] == "matched"
        summary["notes"] += equal and row["status"] != "matched"
        summary["open"] += not equal
        summary["differences"] += row["status"] == "different"
        summary["rollback"] += "rollback" in row
    return dict(summary)


def setup_group(name):
    if name.startswith("Intro"):
        return "intro"
    if name.startswith(("Tag", "Possibly_Called", "AlphaCounter", "DHC")) or "Assist" in name or "SnapOut" in name:
        return "team"
    if "Burst" in name:
        return "infinite protection"
    if "Block" in name:
        return "defense"
    if "Tech_" in name:
        return "knockdown recovery"
    if "Jump" in name or "Dash" in name:
        return "movement"
    return "command"


def index_moves(table, pairs, planned):
    """Store ordered input links and the source ordinals of state-only links."""
    cases = [case for case, _ in pairs]
    listing = inventory.build_inventory(table, cases)
    for source, record in zip([table] + table["children"], [listing] + listing["children"], strict=True):
        for move, state in zip(source["moves"], record["moves"], strict=True):
            state["state_ordinals"] = [i for i, edge in enumerate(move["transitions"])
                                       if not scenarios._reads_input(edge["condition"])]
    seen, agreed, suggested = defaultdict(list), defaultdict(list), defaultdict(list)
    for case, result in pairs:
        for public in result.get("reference_moves", ()):
            seen[public].append(case["id"])
            if gameplay_match(result):
                agreed[public].append(case["id"])
    tested = {case["id"] for case, _ in pairs}
    for row in planned:
        if row["id"] not in tested:
            suggested[row["primary_target"]].append(row["id"])
    for record in listing["moves"]:
        i = record["index"]
        record.update(native_cases=len(seen[i]), equal_cases=len(agreed[i]),
                      example_native=next(iter(seen[i]), None), example_equal=next(iter(agreed[i]), None))
    for target in listing["destinations"]:
        i = target["target"]
        display = scenarios._visible(table["moves"], i)
        target.update(group=setup_group(target["name"]), proposed_ids=suggested[i], visible=display,
                      native_cases=len(seen[display]), equal_cases=len(agreed[display]))
    return listing


def collect(slug, listing, pairs, proposed, addons):
    """Pending trials are runnable. Other items require explicit fixture work."""
    checked = set()
    for case, result in pairs:
        checked.add(case["id"])
        if not gameplay_match(result):
            yield dict(kind="recheck", id=case["id"], status=result["status"],
                       reason=result.get("reason") or result.get("error"),
                       first=result.get("first"), rollback=result.get("rollback"))
    for case in proposed:
        if case["id"] not in checked:
            yield dict(kind="run", id=case["id"], move=case["primary_target"])
    for target in listing["destinations"]:
        if target["scenario_ids"] or target["proposed_ids"]:
            continue
        yield dict(kind="inspect", group=target["group"], target=target["target"],
                   name=target["name"], visible=target["visible"], seen=target["native_cases"],
                   incoming=len(target["links"]), link=target["links"][0][:2])
    for area, gap in fixed_gaps(slug, addons):
        yield dict(kind="evidence", group=area, detail=gap)


# A final point-state trace cannot establish internal mechanics by itself.
LIMITS = {
    "buffer": "Compare early and late cancel boundaries and release timing.",
    "contact": "Check body separation, active rectangles and response to counter hit.",
    "resources": "Inspect resource changes and meter in the original alongside the host.",
    "knockdown": "Prove knockdown, directional recovery and OTG with a second hit.",
    "burst": "Require a genuine burst-enabled state and measure its response.",
    "objects": "Measure spawned objects through impact, expiry or destruction.",
    "team": "Verify named assists through contact, assist throws, tags, Stunt Double and reserve supers.",
    "intro": "Verify intro choices and attachment motion.",
    "windows": "Check optimized playable build and Filia regression results.",
}
TEAM = ("tag", "reserve", "sequels")
SEPARATE = {"team": "team selector", "assists": "named assist first action tick",
            "trades": "first mirror impact in both contact orders"}


def fixed_gaps(slug, evidence):
    for key, item in LIMITS.items():
        if key not in evidence:
            yield key, item
    for key, row in evidence.items():
        for gap in row["gaps"]:
            yield key, gap
    if any(k in evidence for k in TEAM):
        for key in TEAM:
            if key not in evidence:
                yield key, "Separate reserve replay has no report."


def reserve_manifest(path, teams, build):
    """Recompute the supplied manifest from both original banks and all host reports."""
    if not path:
        return None
    if not teams:
        raise ValueError("A reserve manifest requires the matching team reports")
    import roster_reserve_combined
    saved = json.loads(path.read_bytes())
    inputs = argparse.Namespace(build=build, reserve=teams / "reserve", camera=teams / "reserve-camera",
                               children=teams / "reserve-children" if "children" in saved["original_keys"] else None,
                               followup=teams / "reserve-followup" if "followup" in saved["original_keys"] else None,
                               direction=teams / "reserve-direction" if "direction" in saved["original_keys"] else None,
                               punch=teams / "reserve-punch" if "punch" in saved["original_keys"] else None,
                               kick=teams / "reserve-kick" if "kick" in saved["original_keys"] else None,
                               commands=teams / "reserve-commands" if "commands" in saved["original_keys"] else None,
                               character=None)
    current = roster_reserve_combined.combine(inputs)
    if current != saved or not current["full_roster"] or current["lost"] or current["changed_matches"]:
        raise ValueError(f"{path}: incomplete, changed or unrelated reserve evidence")
    return path, current


def reserve_notes(rows, *, audited=False):
    """A full equal miss is a note, never positive contact coverage."""
    notes = []
    for row in rows:
        if (row["status"] != "unreached" or row["checked"] <= 0 or
                row["checked"] != row.get("original_ticks") or
                any(k in row for k in ("first", "reverse", "reason", "host_error", "reverse_error"))):
            continue
        if audited or (row.get("unreached") and row.get("host_ticks") == row["checked"]):
            notes.append(row["id"])
    return notes


def stunt_evidence(path, slug, simulator):
    """Check both original reserve slots, prices and the native switch timeline."""
    from roster_reserve_tools import runner
    from roster_stunts import FIELDS

    doc = json.loads(path.read_bytes())
    cases = list(map(json.loads, path.with_suffix(".jsonl").read_bytes().splitlines()))
    key = runner.key(cases)
    bank = runner.key(doc["reference_hashes"])
    ref = f".reference/{bank}/{key}.json"
    expected = {(p, d, o, s, m) for p in (1, 2) for d in (False, True) for o in (slug, "filia")
                for s in (1, 2) for m in (99, 100, 500)}
    setups = {(c["player"], c["right"], c["opponent"], c["slot"], c["meter"]) for c in cases}
    results = doc["results"]
    counts = Counter(r["status"] for r in results)
    if (doc["character"] != slug or doc["fixture"] != "Stunt Double entry" or doc["simulator_sha256"] != simulator
            or setups != expected or doc["cases"] != len(cases) or len(cases) != 48
            or not doc["order_checked"] or not doc["restore_checked"] or doc["counts"] != counts
            or doc["reference_key"] != key or doc["reference_file"] != ref
            or sum(r["checked"] for r in results) != doc["checked"]):
        raise ValueError(f"{path}: inconsistent Stunt Double controls")
    original = json.loads((path.parent / ref).read_bytes())
    if len(original) != len(cases) or set(original) != {c["id"] for c in cases}:
        raise ValueError(f"{path}: incomplete Stunt Double references")
    for case, result in zip(cases, results, strict=True):
        ident = case["id"]
        if case["character"] != slug or case["action"] != "stunt" or result["id"] != ident:
            raise ValueError(f"{ident}: invalid Stunt Double input")
        if result["status"] != "matched":
            continue
        source = original[ident]
        rows = source["frames"]
        slot, meter = case["slot"], case["meter"]
        if (not rows or len(rows) != result["checked"] or len(rows) != result["host_ticks"]
                or len(rows) != result["original_ticks"] or result.get("first") or result.get("reverse")
                or source.get("reason") or source.get("unreached")
                or any(result.get(k) != v for k, v in source.items() if k != "frames")
                or any(set(r) != set(FIELDS) or r["tick"] != i for i, r in enumerate(rows))):
            raise ValueError(f"{ident}: inconsistent matched trace")
        if meter == 99:
            if (len(rows) != 7 or source["selected"] or
                    any(r["meter"] != meter or r["active"] or r["slot"] for r in rows)):
                raise ValueError(f"{ident}: no observed rejection")
        elif (source["selected"] != [[4, slot]] or source["debit"] != [4, meter - 100]
              or source["handoff"] != 19 or len(rows) <= 19 or not source["switch_path"]
              or source["target"] not in source["branch"] or source["ordinal"] != case["ordinals"][slot - 1]
              or rows[4]["meter"] != meter - 100 or any(r["active"] for r in rows[:19])
              or any(r["active"] != slot for r in rows[19:])):
            raise ValueError(f"{ident}: incomplete incoming action")
    opened = len(cases) - counts["matched"]
    return dict(status="partial" if opened else "reported", checked=doc["checked"], cases=len(cases),
                counts=dict(counts), evidence=str(path), reference_key=key, reference_bank=bank,
                gaps=[f"{opened} Stunt Double entry checks remain unresolved."] if opened else [])


def independent(slug, paths, teams, simulator, narrow=None, manifest=None):
    evidence = {}
    if narrow:
        for area, description in SEPARATE.items():
            path = narrow / area / (slug + ".json")
            row = json.loads(path.read_bytes())
            counts = Counter(r["status"] for r in row["results"])
            if (counts != row["counts"] or not row["cases"] or row["character"] != slug
                    or row["simulator_sha256"] != simulator or row["fixture"] != description
                    or row["cases"] != len(row["results"])
                    or row["cases"] != len({r["id"] for r in row["results"]})
                    or (area != "trades" and row["order_checked"] is not True)):
                raise ValueError(f"{path}: inconsistent or unrelated fixture")
            opened = row["cases"] - counts["matched"]
            evidence[area + "-probe"] = dict(status="partial" if opened else "reported",
                fixture=description, cases=row["cases"], counts=dict(counts), evidence=str(path),
                gaps=[f"{opened} outstanding {description} checks."] if opened else [])
    for path in paths:
        more = json.loads(path.read_bytes())["characters"].get(slug, {})
        for key, entry in more.items():
            if (key in evidence or key in TEAM or not isinstance(entry.get("status"), str)
                    or type(entry.get("checked")) is not int or entry["checked"] < 0
                    or not isinstance(entry.get("gaps"), list) or not entry.get("evidence")):
                raise ValueError(f"{path}: malformed or repeated evidence for {slug}/{key}")
            if key in ("knockdown", "burst", "windows") and "report_sha256" in entry:
                report = Path(entry["evidence"])
                if (entry.get("simulator_sha256") != simulator or digest(report) != entry["report_sha256"]
                        or report.parent.name != slug):
                    raise ValueError(f"{path}: changed or unrelated {key} report for {slug}")
            evidence[key] = entry
    if teams:
        if (teams / "stunts").is_dir():
            evidence["stunts"] = stunt_evidence(teams / "stunts" / (slug + ".json"), slug, simulator)
        for area in TEAM:
            path = teams / area / (slug + ".json")
            if not path.exists():
                continue
            row = json.loads(path.read_bytes())
            counts = row["counts"]
            if (sum(counts.values()) != row["cases"] or min(counts.values(), default=-1) < 0
                    or row["character"] != slug or row["simulator_sha256"] != simulator):
                raise ValueError(f"{path}: inconsistent counts")
            notes, checked = [], row["checked"]
            if area == "reserve":
                rows = row["results"]
                ids = {x["id"] for x in rows}
                if (len(ids) != row["cases"] or Counter(x["status"] for x in rows) != counts
                        or not row["order_checked"] or not row["restore_checked"]):
                    raise ValueError(f"{path}: invalid reserve controls")
                if manifest:
                    path, audit = manifest
                    rows = audit["characters"][slug]["inputs"]
                    if (audit["simulator_sha256"] != simulator or len(rows) != len(ids)
                            or {r["id"] for r in rows} != ids):
                        raise ValueError(f"{path}: different set of reserves")
                    counts = Counter(r["status"] for r in rows)
                checked = sum(x["checked"] for x in rows)
                if checked != row["checked"] and not manifest:
                    raise ValueError(f"{path}: reserve tick total changed")
                notes = reserve_notes(rows, audited=bool(manifest))
            opened = row["cases"] - counts.get("matched", 0) - len(notes)
            evidence[area] = dict(status="partial" if opened else "reported", checked=checked,
                                  counts=dict(counts), evidence=str(path), notes=notes,
                                  gaps=[f"{opened}/{row['cases']} comparisons remain unresolved."] if opened else [])
        if "stunts" in evidence and all(k in evidence for k in TEAM) and "team" not in evidence:
            evidence["team"] = dict(status="partial", evidence=str(teams), checked=0,
                gaps=["Verify the full guard switch from live blockstun, beyond the seeded assist entry."])
    return evidence


def summarize(pairs, listing):
    cases = defaultdict(list)
    for case, row in pairs:
        cases[case["category"]].append((case, row))
    destinations = listing["destinations"]
    return dict(root_moves=listing["root_moves"], root_input_links=listing["input_links"],
                root_state_links=listing["state_links"], child_tables=listing["child_tables"],
                child_moves=listing["child_moves"], child_input_links=listing["child_input_links"],
                child_state_links=listing["child_state_links"], input_destinations=len(destinations),
                targeted=sum(bool(d["scenario_ids"]) for d in destinations),
                displayed=sum(bool(m["native_cases"]) for m in listing["moves"]),
                confirmed_intents=dict(Counter(c["intent"] for c, r in pairs if r["status"] == "matched")),
                categories={cat: measurements(rows) for cat, rows in sorted(cases.items())})


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_cohorts(slug, report, extra, allow_extensions):
    if not extra:
        return
    if report["comparator_sha256"] != extra["comparator_sha256"]:
        raise ValueError(f"{slug}: comparator changed")
    if report["reference_hashes"] == extra["reference_hashes"]:
        if report["reference_key"] != extra["reference_key"]:
            raise ValueError(f"{slug}: inconsistent reference identity")
        return
    # The independent projectile audit checks raw prefix equality. Accept
    # only the exact additional per-fighter fixture hash in this inventory.
    names = {"peacock": "roster_point_projectile.py", "eliza": "roster_point_extensions.py"}
    if not allow_extensions or slug not in names:
        raise ValueError(f"{slug}: native dependencies changed")
    module = Path(__file__).with_name(names[slug])
    expected = {**report["reference_hashes"], module.name: digest(module)}
    key = hashlib.sha256(json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if expected != extra["reference_hashes"] or key != extra["reference_key"]:
        raise ValueError(f"{slug}: undeclared native adapter")


def save_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=inventory.CHARACTERS, action="append")
    parser.add_argument("--data", type=Path, default=inventory.DEFAULT_DATA)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reports", type=Path, help="Full point comparison. Omit to generate inputs only.")
    parser.add_argument("--supplement", type=Path, help="Separate replay of the generated inputs, optionally filtered")
    parser.add_argument("--corner-reports", type=Path, help="Separate standing HP corner replay reports")
    parser.add_argument("--native-extensions", action="store_true",
                        help="Recognize separately audited Peacock and Eliza projectile fixtures")
    parser.add_argument("--teams", type=Path, help="Independent tag, reserve and sequel evidence")
    parser.add_argument("--reserve-manifest", type=Path, help="Verified same-build camera and child comparison overlay")
    parser.add_argument("--narrow", type=Path, help="Separate team selector, assist startup and trade impact reports")
    parser.add_argument("--evidence", action="append", type=Path, default=[])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not args.reports and (args.supplement or args.corner_reports or args.teams or args.evidence or args.narrow):
        parser.error("Supply --reports to aggregate evidence")
    ext = inventory.DEFAULT_DUMP.suffix
    dump = args.build / ("skullgirls-foit-dump" + ext)
    simulator = digest(args.build / ("filia-trace" + ext))
    manifest = reserve_manifest(args.reserve_manifest, args.teams, args.build)
    dataset = args.data / "characters-foits.gfs"
    summary = dict(simulator_sha256=simulator, dump_sha256=digest(dump), table_sha256=digest(dataset),
                   characters={})
    all_rows, all_corners, all_open, all_notes = [], [], [], []
    for slug in dict.fromkeys(args.character or inventory.CHARACTERS):
        table = inventory.load_table(slug, dump, args.data)
        baseline = scenarios.generate_scenarios(table)
        corners = corner_trials(baseline)
        all_corners.extend(corners)
        planned = generate(table)
        folder = args.out / slug
        save_rows(folder / "targets.jsonl", planned)
        save_rows(folder / "corners.jsonl", corners)
        all_rows.extend(planned)
        if not args.reports:
            print(slug, len(planned), "planned inputs", flush=True)
            continue
        base, report = cohort(args.reports, slug, baseline, simulator)
        more, extra = cohort(args.supplement, slug, planned, simulator, filtered=True) if args.supplement else ([], None)
        wall, edge = (cohort(args.corner_reports, slug, corners, simulator, filtered=True)
                      if args.corner_reports else ([], None))
        if (report["reference_hashes"].get(dump.name) != summary["dump_sha256"] or
                report["reference_hashes"].get(dataset.name) != summary["table_sha256"]):
            raise ValueError(f"{slug}: installed table or extractor changed")
        validate_cohorts(slug, report, extra, args.native_extensions)
        validate_cohorts(slug, report, edge, args.native_extensions)
        if edge and sum(r["status"] == "matched" and ".s-hp.close." in c["id"] for c, r in base) != 8:
            raise ValueError(f"{slug}: standing HP close control failed")
        evidence = independent(slug, args.evidence, args.teams, simulator, args.narrow, manifest)
        pairs = base + more + wall
        active_plan = planned + corners if args.corner_reports else planned
        listing = index_moves(table, pairs, active_plan)
        save_json(folder / "inventory.json", listing)
        opened = [dict(character=slug, **item) for item in collect(slug, listing, pairs, active_plan, evidence)]
        if not any(c["category"] == "corner" for c, _ in pairs):
            opened.append(dict(character=slug, kind="evidence", group="corner",
                               detail="No dedicated corner comparison in the selected reports."))
        save_rows(folder / "queue.jsonl", opened)
        all_open.extend(opened)
        for case, row in pairs:
            if row["status"] != "matched" and gameplay_match(row):
                all_notes.append(dict(character=slug, id=case["id"], checked=row["checked"],
                                      reason=row.get("outcome_error") or row.get("reason")))
        totals = summarize(pairs, listing)
        totals.update(baseline=measurements(base), supplement=measurements(more),
                      corners=measurements(wall), corner_inputs_sha256=digest(folder / "corners.jsonl"),
                      corner_reference_key=edge["reference_key"] if edge else None,
                      submitted_corners_sha256=edge["inputs_sha256"] if edge else None,
                      baseline_inputs_sha256=report["inputs_sha256"],
                      baseline_reference_key=report["reference_key"],
                      supplemental_reference_key=extra["reference_key"] if extra else None,
                      supplemental_inputs_sha256=digest(folder / "targets.jsonl"),
                      submitted_supplement_sha256=extra["inputs_sha256"] if extra else None,
                      planned=len(planned), evidence=evidence, queue=dict(Counter(q["kind"] for q in opened)))
        summary["characters"][slug] = totals
        print(slug, len(base), "baseline,", len(more), "/", len(planned), "additional,", totals["queue"], flush=True)
    save_rows(args.out / "targets.jsonl", all_rows)
    save_rows(args.out / "corners.jsonl", all_corners)
    if args.reports:
        save_rows(args.out / "queue.jsonl", all_open)
        save_rows(args.out / "notes.jsonl", all_notes)
        save_json(args.out / "summary.json", summary)


if __name__ == "__main__":
    main()
