"""Annie's finite input destination/context ledger with original selector examples."""
import argparse
import json
from pathlib import Path

from eliza_move_coverage import audit, sha
from roster_command_review import classify
from roster_inventory import ROOT, load_table


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/roster-w57")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--reports", type=Path, default=ROOT/"build/roster-full60/annie")
    cli.add_argument("--review", type=Path, default=ROOT/"build/roster-first53/review")
    cli.add_argument("--native-panel", action="append", type=Path, default=[])
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    dump = args.build/"skullgirls-foit-dump.exe"
    table = load_table("annie", dump, args.data)
    cases = list(map(json.loads, (args.reports/"inputs.jsonl").read_bytes().splitlines()))
    report = json.loads((args.reports/"report.json").read_bytes())
    residual = {row["target"]: row for row in classify(args.review, "annie")}
    panels = [json.loads(path.read_bytes()) for path in args.native_panel]
    result = audit(table, cases, report, residual, panels)
    files = [Path(__file__), ROOT/"scripts/eliza_move_coverage.py", dump,
             args.data/"characters-foits.gfs", args.reports/"inputs.jsonl", args.reports/"report.json",
             args.review/"annie/inventory.json", args.review/"annie/queue.jsonl"]
    result["sources"] = {str(path): sha(path) for path in files}
    result["native_panels"] = {str(path): sha(path) for path in args.native_panel}
    result["simulator_sha256"] = report["simulator_sha256"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, separators=(",", ":"))+"\n", encoding="utf-8")
    print(result["counts"])


if __name__ == "__main__":
    main()
