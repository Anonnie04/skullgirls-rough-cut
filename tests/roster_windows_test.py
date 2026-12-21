"""Bind the selected Windows, Filia and native regression reports to one optimized build."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from roster_inventory import CHARACTERS

SELECTED = frozenset("""
movement-assist-projectiles movement-assist-attacks movement-trades movement-assist-strikes
movement-camera movement-ringlets movement-filia-assists movement-guard-strings movement-recoil
movement-air-guard projectile-counters netplay-moves projectile-owners gregor-rebound peacock-interceptions
reference-moves movement-air-priority peacock-air-shots peacock-lenny filia-inventory movement-chains
filia-moves filia-comparison peacock-moves movement-barrel movement-cancel-windows foit-capture
foit-damage foit-script intro-moves
""".split())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def controls(path):
    log = path.read_text(encoding="utf-8-sig")
    passed = re.findall(r"Test\s+#\d+:\s+(\S+).*?Passed", log)
    require(Counter(passed) == Counter(SELECTED) and
            "100% tests passed, 0 tests failed out of 30" in log, f"Incorrect test selection or failures in {path}")
    return sorted(passed)


def verify(n, release):
    base = ROOT / "build"
    snapshot = base / f"roster-w{n}"
    host = sha(snapshot / "filia-trace.exe")
    intro = sha(snapshot / "intro-moves-test.exe")
    app = sha(release / "skullgirls-main-menu.exe")
    require(app == sha(ROOT / "runtime/skullgirls-main-menu.exe"), "Playable build differs from release")
    require(host == sha(release / "filia-trace.exe") and intro == sha(release / "intro-moves-test.exe"),
            "Release and trace snapshot differ")
    log = base / f"roster-windows{n}.log"
    suite = controls(log)
    filia = base / f"filia-parity/roster-w{n}/summary.json"
    summary = json.loads(filia.read_bytes())
    items = summary["comparisons"]
    require(summary["passed"] and not summary["failed"] and all(v["exit_code"] == 0 for v in items.values()), filia)
    combat = items["combat"]
    require(combat["simulator"] == host and combat["reversed"] and
            combat["facings"] == {"right": 311, "left": 311}, filia)
    for group, count, ticks in (("neutral", 572, 95102), ("prepared_recovery", 50, 4690)):
        result = combat[group]
        require(result["cases"] == result["matched"] == count and result["checked"] == result["ticks"] == ticks,
                f"Changed Filia {group} coverage")
    for name, count in (("named_assists", 54), ("assist_strikes", 48), ("assist_throws", 12),
                        ("team", 32), ("reserve_supers", 6), ("intro", 24)):
        row = items[name]
        require(row["cases"] == count and row.get("matched", count) == count, name)
    damage = base / f"roster-p10-dev/damage{n}.json"
    cancels = base / f"roster-p10-dev/w{n}-cancels.json"
    d, c = (json.loads(p.read_bytes()) for p in (damage, cancels))
    require(d["cases"] == 10824 and not d["mismatch_count"] and d["executable_sha256"] == c["sha256"], damage)
    require((c["cases"], c["normal_inputs"], c["competing_inputs"], c["full_jab_replays"], c["mismatches"])
            == (3080, 4752, 4032, 88, 0), cancels)
    checks = {log.name: sha(log), "filia": sha(filia), damage.name: sha(damage), cancels.name: sha(cancels)}
    total = ticks = 0
    data = {}
    for slug in CHARACTERS:
        path = base / f"roster-regression{n}" / slug / "report.json"
        reg = json.loads(path.read_bytes())
        require(reg["character"] == slug and reg["simulator_sha256"] == host and not reg["rollback_differences"]
                and reg["cases"] == len(reg["results"]) and reg["counts"] == {"matched": reg["cases"]}
                and all(r["status"] == "matched" and r["checked"] == r["frames"] for r in reg["results"])
                and reg["checked"] == reg["frames"] == sum(r["checked"] for r in reg["results"]), path)
        total += reg["cases"]
        ticks += reg["checked"]
        data[slug] = dict(windows=dict(status="reported", checked=reg["checked"], cases=reg["cases"],
                                     evidence=path.as_posix(), report_sha256=sha(path),
                                     simulator_sha256=host, gaps=[]))
    require((total, ticks) == (1208, 147464), "Changed regression inventory")
    return dict(simulator_sha256=host, intro_sha256=intro, playable_sha256=app, selected=suite,
                controls=checks, characters=data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=int)
    parser.add_argument("--release", default=ROOT / "build/parity-release", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.checkpoint, args.release)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified 30 Windows tests, Filia, 1,208 roster regressions, damage and cancels on",
          result["playable_sha256"])
