"""Compare legal held-LP Hype boundaries, cap and release with original x86 playback."""
import argparse
from collections import Counter
from contextlib import contextmanager
import csv
import io
import json
from pathlib import Path
import struct
import subprocess
from unittest.mock import patch

import roster_native
from roster_inventory import ROOT

runner=roster_native.runner
FIELDS=tuple(prefix+field for prefix in ("","p2_") for field in
             ("move","record","ticks_left","pose","x","y","vx","vy","facing","stop",
              "life","meter","hits","blocked","hype","chair"))
HOLDS=(15,16,17,18,35,121,122,180)


def cases():
    for hold in HOLDS:
        keys=[0]*4+[16]*hold+[0]*80
        for other in ("beowulf","filia"):
            for player in (1,2):
                for right in (True,False):
                    yield dict(id=f"beowulf.vs-{other}.p{player}.hype-{hold}.{'r' if right else 'l'}",
                               character="beowulf",opponent=other,player=player,
                               facing_right=right==(player==1),gap=1300,meter=[0,0],hold=hold,
                               frames=[[key,0] if player==1 else [0,key] for key in keys])


@contextmanager
def resources(oracle):
    pair=[]
    original=oracle.collision.participants
    def participants(*args):
        result=original(*args);pair[:]=result;return result
    with patch.object(oracle.collision,"participants",participants):
        yield pair


def native(oracle,case):
    rows=[]
    with resources(oracle) as pair:
        for raw in oracle.run_case(case):
            row={key:raw[key] for key in FIELDS if key not in
                 ("meter","p2_meter","hype","chair","p2_hype","p2_chair")}
            for side,point in enumerate(pair):
                prefix="p2_" if side else ""
                beowulf=point.tables.arguments[2]=="beowulf"
                row[prefix+"meter"]=point.slot(0x42)
                row[prefix+"hype"]=point.slot(0x64) if beowulf else 0
                row[prefix+"chair"]=point.slot(0x8b) if beowulf else 0
            row["tick"]=raw["tick"];rows.append(row)
    return rows


def host(binary,data,trials,restore):
    ordered=list(reversed(trials)) if restore else trials
    protocol="".join(runner.serialize(ordered))
    raw=subprocess.check_output([binary,data,*( ["--restore"] if restore else [])],
                                input=protocol.encode(),timeout=600)
    result={case["id"]:[] for case in trials}
    for row in csv.DictReader(io.StringIO(raw.decode()),delimiter="\t"):
        key=row.pop("id")
        if key not in result:raise ValueError("Unsubmitted host case "+key)
        values={k:int(v) if k in ("tick","checksum") else float(v) for k,v in row.items()}
        if set(values)!=set(FIELDS)|{"tick","checksum"} or values["tick"]!=len(result[key]):
            raise ValueError("Invalid Hype host observation "+key)
        result[key].append(values)
    if any(len(result[c["id"]])!=len(c["frames"]) for c in trials):
        raise ValueError("Incomplete Hype host playback")
    return result


def equal(a,b):
    return struct.pack("<f",float(a))==struct.pack("<f",float(b))


def difference(original,actual):
    for tick,(left,right) in enumerate(zip(original,actual)):
        changes={key:[left[key],right[key]] for key in FIELDS if not equal(left[key],right[key])}
        if changes:return dict(tick=tick,fields=changes)
    if len(original)!=len(actual):return dict(tick=min(len(original),len(actual)),length=[len(original),len(actual)])


def outcome(case,rows):
    prefix="p2_" if case["player"]==2 else ""
    moves=[r[prefix+"move"] for r in rows];gauge=[r[prefix+"hype"] for r in rows]
    if len(rows)!=len(case["frames"]) or moves[4]!=112 or moves[-1]!=21:return "Missing complete LP-to-idle playback"
    if any(not 0<=value<=3 for value in gauge):return "Hype outside original gauge bounds"
    if any(r[p+field] for r in rows for p in ("","p2_") for field in ("hits","blocked")):
        return "Whiff control made contact"
    if any(r[p+"life"]!=rows[0][p+"life"] for r in rows for p in ("","p2_")):
        return "Whiff control changed health"
    if case["hold"]<=16:
        if 113 in moves or any(gauge):return "Early release earned Hype"
    else:
        if moves[20]!=113 or not equal(gauge[20],1/35):return "Missing first authored Hype increment"
        if moves[4+case["hold"]]!=114:return "Release did not leave the held record"
        if case["hold"]>=122:
            if gauge[125]!=3 or gauge[-1]!=3:return "Missing cap and retained capped resource"
        elif max(gauge)>=3:return "Before-cap control reached cap"
    if gauge[-1]!=max(gauge):return "Release changed retained Hype"
    return None


def compare(case,original,actual,restored):
    first=difference(original,actual)
    rollback=actual!=restored
    missed=outcome(case,original)
    return dict(id=case["id"],status="different" if first or rollback else "unreached" if missed else "matched",
                checked=min(len(original),len(actual)),first=first,rollback=rollback,outcome_error=missed,
                peak_hype=max(r[("p2_" if case["player"]==2 else "")+"hype"] for r in original))


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(runner.encode(value))


def dependencies(args):
    sources=runner.dependencies(args,args.dump,"beowulf")
    for path in (Path(__file__),ROOT/"tests/beowulf_hype_trace.cpp"):
        sources[path.name]=runner.filia.digest(path)
    return sources


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--host",type=Path,required=True)
    cli.add_argument("--host-pins",type=Path,required=True)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--cache",type=Path)
    cli.add_argument("--exe",type=Path,default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--dump",type=Path,default=ROOT/"build/roster-w57/skullgirls-foit-dump.exe")
    cli.add_argument("--data",type=Path,default=ROOT/"runtime/data02")
    cli.add_argument("--modules",type=Path,default=ROOT/"output/native-compare-deps")
    cli.add_argument("--verify-only",action="store_true")
    cli.add_argument("--limit",type=int)
    args=cli.parse_args();args.fast=True;roster_native.install()
    trials=list(cases());trials=trials[:args.limit] if args.limit else trials
    digest=runner.filia.digest(args.host);pins=json.loads(args.host_pins.read_bytes())
    if pins["observer_sha256"]!=digest:raise ValueError("Observer executable does not match pinned source")
    for name,sha in pins["files"].items():
        if runner.filia.digest(args.host_pins.parent/name)!=sha:raise ValueError("Changed pinned observer source "+name)
    for name,entry in pins["libraries"].items():
        if runner.filia.digest(Path(entry["path"]))!=entry["sha256"]:raise ValueError("Changed pinned observer library "+name)
    sources=dependencies(args);key=runner.key(sources);cache=(args.cache or args.out/".reference")/key
    if args.verify_only:
        actual=json.loads((args.out/"host.json").read_bytes());restored=json.loads((args.out/"restored.json").read_bytes())
    else:
        actual=host(args.host,args.data,trials,False);restored=host(args.host,args.data,trials,True)
        save(args.out/"host.json",actual);save(args.out/"restored.json",restored)
    oracle=None;results=[]
    for case in trials:
        path=cache/(runner.key(case)+".json")
        if path.exists():
            bank=json.loads(path.read_bytes())
            if bank["case"]!=case or bank["sources"]!=sources:raise ValueError("Changed original Hype input bank")
            original=bank["frames"]
        else:
            if args.verify_only:raise ValueError("Missing original Hype bank")
            if oracle is None:
                runner.init_oracle(args.exe,args.dump,args.data,args.modules,True);oracle=runner.oracle
            original=native(oracle,case);save(path,dict(case=case,sources=sources,frames=original))
        row=compare(case,original,actual[case["id"]],restored[case["id"]])
        row.update(original_file=path.as_posix(),original_sha256=runner.filia.digest(path));results.append(row)
        print(case["id"],row["status"],row["first"] or row["outcome_error"] or "",flush=True)
    report=dict(character="beowulf",fixture="legal held-LP Hype",observer_sha256=digest,
                observer_pins_sha256=runner.filia.digest(args.host_pins),inputs_sha256=runner.key(trials),
                source_manifest=pins,reference_key=key,reference_hashes=sources,full_panel=len(trials)==64,
                cases=len(trials),checked=sum(r["checked"] for r in results),fields=list(FIELDS),
                counts=Counter(r["status"] for r in results),rollback_differences=sum(r["rollback"] for r in results),
                results=results,host_sha256=runner.filia.digest(args.out/"host.json"),
                restored_sha256=runner.filia.digest(args.out/"restored.json"))
    if digest!=runner.filia.digest(args.host) or sources!=dependencies(args):raise ValueError("Hype inputs changed during comparison")
    if args.verify_only:
        if json.loads((args.out/"report.json").read_bytes())!=report:raise ValueError("Changed saved Hype report")
    else:save(args.out/"report.json",report);save(args.out/"inputs.json",trials)
    print(dict(report["counts"]),report["checked"],"ticks",flush=True)
    return int(report["counts"].get("matched",0)!=len(trials))


if __name__=="__main__":raise SystemExit(main())
