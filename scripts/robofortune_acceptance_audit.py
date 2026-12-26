"""List every installed input destination and the exact finite evidence for it.

Displayed moves in a historical combat bank are distinct from incoming-link
selection and from a fresh host replay. Unobserved destinations stay open.
"""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import zlib

from filia_inventory import _reads_input
from roster_inventory import ROOT,load_table


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(table, combat, team, circuit_selections=None):
    links=defaultdict(list)
    for move in table["moves"]:
        for ordinal,link in enumerate(move["transitions"]):
            if _reads_input(link["condition"]):
                links[link["target"]].append(dict(source=move["index"],source_name=move["name"],ordinal=ordinal))
    displayed=defaultdict(list)
    for row in combat["results"]:
        if row["status"]=="matched":
            for target in set(row["reference_moves"]) & set(row["observed_moves"]):
                displayed[target].append(row["id"])
    selected=defaultdict(list)
    for row in team["results"]:
        if row["status"] not in ("confirmed","confirmed_control"):continue
        for tick,robo,source,target in row["selections"]:
            if robo:selected[target].append(dict(id=row["id"],tick=tick,source=source))
    destinations=[]
    circuit_selections=circuit_selections or {}
    for target,incoming in sorted(links.items()):
        name=table["moves"][target]["name"]
        grade=("native_team_selection" if selected[target] else
               "native_circuit_selection" if circuit_selections.get(target) else
               "historical_display_only" if displayed[target] else "open")
        destinations.append(dict(target=target,name=name,grade=grade,incoming=incoming,
            historical_inputs=displayed[target],native_team_selections=selected[target],
            native_circuit_selections=circuit_selections.get(target,[]),
            legality="No disabled or unreachable claim inferred from missing coverage"))
    return dict(root_moves=len(table["moves"]),input_links=sum(map(len,links.values())),
        input_destinations=len(destinations),counts=Counter(r["grade"] for r in destinations),
        destinations=destinations,
        limits=["A displayed destination does not prove its incoming links.",
                "Historical combat agreement is not a C61 binary attestation.",
                "Missing coverage does not prove an installed route is illegal or disabled.",
                "This panel does not sign off DHC, Alpha Counter, interruption, all assist loadouts or presentation."])


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dump",type=Path,default=ROOT/"build/roster-w57/skullgirls-foit-dump.exe")
    cli.add_argument("--data",type=Path,default=ROOT/"runtime/data02")
    cli.add_argument("--combat",type=Path,default=ROOT/"build/roster-full53/robofortune/report.json")
    cli.add_argument("--team",type=Path,required=True)
    cli.add_argument("--circuit",type=Path,default=ROOT/"build/robo-circuit57/report.json")
    cli.add_argument("--circuit-cache",type=Path,default=ROOT/"build/agent-robo-circuit/native")
    cli.add_argument("--out",type=Path,required=True)
    args=cli.parse_args()
    table=load_table("robofortune",args.dump,args.data)
    combat=json.loads(args.combat.read_bytes());team=json.loads(args.team.read_bytes())
    circuit=json.loads(args.circuit.read_bytes())
    inputs=[json.loads(line) for line in args.circuit.with_name("inputs.jsonl").read_bytes().splitlines()]
    from roster_reserve_tools import runner
    selected=defaultdict(list)
    native_files={}
    for case,row in zip(inputs,circuit["results"],strict=True):
        if case["id"]!=row["id"]:raise ValueError("Reordered Circuit input bank")
        path=args.circuit_cache/circuit["reference_key"]/(runner.key(case)+".z")
        native_files[str(path)]=sha(path)
        if native_files[str(path)]!=row["reference_sha256"]:raise ValueError("Changed original Circuit observation")
        native=json.loads(zlib.decompress(path.read_bytes()))
        if row["status"]=="matched" and not native["reason"]:
            for tick,source,target in native["selections"]:
                selected[target].append(dict(id=row["id"],tick=tick,source=source))
    result=audit(table,combat,team,selected)
    result["sources"]={str(p):sha(p) for p in (Path(__file__),args.dump,args.combat,args.team,args.circuit,args.circuit.with_name("inputs.jsonl"))}
    result["original_circuit_files"]=native_files
    result["table_sha256"]=hashlib.sha256(json.dumps(table,sort_keys=True).encode()).hexdigest()
    result["historical_combat_binary"]=combat["simulator_sha256"]
    result["team_counts"]=team["counts"]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(result["input_destinations"],result["input_links"],dict(result["counts"]))
    print("Open:",[(r["target"],r["name"]) for r in result["destinations"] if r["grade"]=="open"])


if __name__=="__main__":main()
