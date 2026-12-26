"""Seal a private Marie observer against its copied C61 source and support bytes."""
import argparse
import hashlib
import json
from pathlib import Path

from marie_bunny_team import sha, verify_host_pins


def seal(base, candidate=False):
    frozen = json.loads((base / "freeze.json").read_bytes())
    normalized = {name:hashlib.sha256((base / "snapshot" / name).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
                  for name in frozen["normalized_sources"]}
    aggregate = hashlib.sha256("".join(f"{name}:{digest}\n" for name,digest in sorted(normalized.items())).encode()).hexdigest()
    if normalized != frozen["normalized_sources"] or aggregate != frozen["source_aggregate"]:
        raise ValueError("Private source no longer matches C61 normalized source identity")
    files = {name:sha(base/name) for name in frozen["raw_inputs"]}
    if files != frozen["raw_inputs"]:
        raise ValueError("Private copied source/library/object bytes changed")
    extra = [base/"freeze.json",base/"snapshot/tests/marie_bunny_team_test.cpp",
             base/"snapshot/tests/combat_fixture.inc",base/"support/marie_bunny_team_test.obj",
             base/"compile.rsp",base/"link.rsp",base/"marie-bunny-team-test.exe"]
    if candidate:
        extra += list((base/"candidate-rng/snapshot").rglob("*"))
        extra += [base/"rng-compile.rsp",base/"rng-link.rsp",base/"support/marie_bunny_team_rng.obj",
                  base/"marie-bunny-team-rng.exe"]
        changed = [name for name in normalized if (base/"snapshot"/name).read_bytes() !=
                   (base/"candidate-rng/snapshot"/name).read_bytes()]
        if changed != ["src/main_menu.cpp"]:
            raise ValueError("RNG candidate changed more than its declared source file")
    files.update({p.relative_to(base).as_posix():sha(p) for p in extra if p.is_file()})
    target = base/("rng-observer-pins.json" if candidate else "observer-pins.json")
    target.write_text(json.dumps(dict(schema=1,source_aggregate=aggregate,files=files),indent=2)+"\n",encoding="utf-8")
    verify_host_pins(target,base/("marie-bunny-team-rng.exe" if candidate else "marie-bunny-team-test.exe"))
    return target


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base",type=Path,default=Path("build/marie-accept-c61"))
    cli.add_argument("--candidate",action="store_true")
    args=cli.parse_args();target=seal(args.base,args.candidate)
    print(target,sha(target))


if __name__=="__main__":main()
