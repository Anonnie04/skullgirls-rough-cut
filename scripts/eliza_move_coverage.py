"""Inventory Eliza's finite input destinations without inferring ordered-link coverage."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from roster_inventory import ROOT, load_table
from roster_scenarios import _reads_input, _visible
from roster_command_review import classify, route


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def key(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit(table, cases, report, residual, native_panels=()):
    moves = table["moves"]
    if [c["id"] for c in cases] != [r["id"] for r in report["results"]]:
        raise ValueError("Input/report identities differ")
    incoming, predicates = defaultdict(list), defaultdict(list)
    for move in moves:
        for ordinal, edge in enumerate(move["transitions"]):
            if not _reads_input(edge["condition"]):
                continue
            digest = key(edge["condition"])
            link = dict(source=move["index"], source_name=move["name"], ordinal=ordinal,
                        target=edge["target"], condition_sha256=digest,
                        condition=edge["condition"])
            incoming[edge["target"]].append(link)
            predicates[digest].append([move["index"], ordinal, edge["target"]])
    positive_targets, positive_display, immediate = defaultdict(list), defaultdict(list), defaultdict(list)
    for case, result in zip(cases, report["results"], strict=True):
        if result["status"] != "matched":
            continue
        target = case["primary_target"]
        if target in incoming:
            positive_targets[target].append(case["id"])
            if target not in result["reference_moves"]:
                immediate[target].append(case["id"])
        for move in set(result["reference_moves"]) & incoming.keys():
            positive_display[move].append(case["id"])
    native_examples = defaultdict(list)
    initial = next(m["index"] for m in moves if m["name"] == "Stand")
    for panel in native_panels:
        for case in panel["results"]:
            if case["status"] != "confirmed":
                continue
            before = initial
            for frame in case["rows"]:
                source = before
                for target in frame.get("selections", []):
                    candidates = [link["ordinal"] for link in incoming.get(target, [])
                                  if link["source"] == source]
                    if source != target and candidates:
                        native_examples[target].append(dict(case=case["id"], tick=frame["tick"],
                            source=source, target=target, candidate_input_ordinals=candidates))
                    source = target
                before = frame["move"]
    rows = []
    for target, links in sorted(incoming.items()):
        name = moves[target]["name"]
        origins = {m["source_name"] for m in links}
        grouping = route(dict(name=name), origins)
        contexts = sorted({operand[1] for link in links for step in link["condition"]["steps"]
                           for expression in step["tests"]
                           for operand in (expression[2], expression[3], expression[4])
                           if operand[0] in (1, 9, 17, 25, 129)})
        for link in links:
            link["identical_condition_sites"] = predicates[link["condition_sha256"]]
        rows.append(dict(target=target, name=name, route=grouping,
                         visible_successor=_visible(moves, target),
                         positive_target_trials=positive_targets[target],
                         positive_display_trials=positive_display[target],
                         immediate_dispatch_unproved=immediate[target],
                         native_dispatch_examples=native_examples[target],
                         original_residual_review=residual.get(target),
                         context_slots=contexts, incoming=links,
                         ordered_links_proved=[],
                         next_control=("native ordered dispatcher selection, then legal source/context control"
                                       if target not in positive_display or immediate[target] else
                                       "native ordered source/predicate/window control")))
    return dict(destinations=rows,
                counts=dict(root_moves=len(moves), input_destinations=len(rows),
                            ordered_input_links=sum(len(v) for v in incoming.values()),
                            unique_conditions=len(predicates),
                            duplicate_condition_sites=sum(len(v)-1 for v in predicates.values()),
                            explicit_positive_targets=sum(bool(r["positive_target_trials"]) for r in rows),
                            displayed_on_positive_trials=sum(bool(r["positive_display_trials"]) for r in rows),
                            destinations_without_positive_display=sum(not r["positive_display_trials"] for r in rows),
                            earlier_residual_destinations=len(residual),
                            residual_routes=dict(Counter(r["route"] for r in residual.values()))),
                limits=["Identical serialized conditions share interpreter semantics, not source state, ordinal priority or timing proof.",
                        "A confirmed visible successor does not prove which immediate input dispatcher ran.",
                        "No authored destination is declared disabled merely from its name or absence in the survey.",
                        "Existing reserve/intro/recovery panels are context evidence, not proof of every listed ordered input link."])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/roster-c60")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--reports", type=Path, default=ROOT/"build/roster-full60/eliza")
    cli.add_argument("--review", type=Path, default=ROOT/"build/roster-first53/review")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--native-panel", action="append", type=Path, default=[],
                     help="Separate positive native selector timelines, retained as context evidence")
    args = cli.parse_args()
    dump = args.build/"skullgirls-foit-dump.exe"
    table = load_table("eliza", dump, args.data)
    cases = list(map(json.loads, (args.reports/"inputs.jsonl").read_bytes().splitlines()))
    report = json.loads((args.reports/"report.json").read_bytes())
    residual = {r["target"]: r for r in classify(args.review, "eliza")}
    panels = [json.loads(p.read_bytes()) for p in args.native_panel]
    result = audit(table, cases, report, residual, panels)
    result["sources"] = {str(p): sha(p) for p in (Path(__file__), dump, args.data/"characters-foits.gfs",
                           args.reports/"inputs.jsonl", args.reports/"report.json",
                           args.review/"eliza/inventory.json", args.review/"eliza/queue.jsonl")}
    result["native_panels"] = {str(p): sha(p) for p in args.native_panel}
    result["simulator_sha256"] = report["simulator_sha256"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, separators=(",", ":"))+"\n", encoding="utf-8")
    print(result["counts"])


if __name__ == "__main__":
    main()
