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


def controls(path, *, roster_scope=False):
    log = path.read_text(encoding="utf-8-sig")
    passed = re.findall(r"Test\s+#\d+:\s+(\S+).*?Passed", log)
    selected = (SELECTED - {"peacock-interceptions"}) | {"roster-interceptions"} if roster_scope else SELECTED
    require(Counter(passed) == Counter(selected) and
            "100% tests passed, 0 tests failed out of 30" in log, f"Incorrect test selection or failures in {path}")
    return sorted(passed)


def interceptions(report, trace, runner):
    row = json.loads(report.read_bytes())
    require(row.get("scope") == "Parasoul mirror and Filia helper contacts", report)
    require((row.get("trials"), row.get("helper_trials"), row.get("helper_pairs"),
             row.get("interceptions"), row.get("protected_points"), row.get("mismatches"))
            == (0, 38, 584, 260, 160, 0), "Incorrect scoped helper comparison")
    require(row.get("sha256") == "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"
            and row.get("runner_sha256") == sha(runner)
            and row.get("trace_sha256") == sha(trace), "Unbound scoped helper comparison")
    require(not row.get("examples") and all(row.get(key) == 0 for key in
            ("pairs", "ordered_checks", "wish_trials", "wish_captures", "lenny_contacts", "bubble_samples",
             "life_cases", "filia_scenarios", "filia_pairs", "filia_trials", "assist_scenarios",
             "attacker_scenarios", "strike_scenarios", "clashes")), "Mixed helper comparison")
    expected = {(t, i) for t in (0, 5) for i in range(31, 35)}
    expected.update((t, i) for t in range(10, 46) for i in range(16))
    samples = []
    for line in trace.read_text(encoding="utf-8-sig").splitlines():
        trial, kind, tick = map(int, line.split()[:3])
        require(kind == (210 if trial in (0, 5) else (trial - 10) % 3), "Wrong scoped projectile")
        samples.append((trial, tick))
    require(len(samples) == len(expected) and set(samples) == expected, "Incomplete scoped helper trace")
    return {"report_sha256": sha(report), "trace_sha256": sha(trace),
            "runner_sha256": sha(runner), "deferred": "peacock-interceptions"}


def verify(n, release, *, roster_scope=False):
    base = ROOT / "build"
    snapshot = base / f"roster-w{n}"
    host = sha(snapshot / "filia-trace.exe")
    intro = sha(snapshot / "intro-moves-test.exe")
    app = sha(release / "skullgirls-main-menu.exe")
    require(app == sha(ROOT / "runtime/skullgirls-main-menu.exe"), "Playable build differs from release")
    require(host == sha(release / "filia-trace.exe") and intro == sha(release / "intro-moves-test.exe"),
            "Release and trace snapshot differ")
    log = base / f"roster-windows{n}.log"
    suite = controls(log, roster_scope=roster_scope)
    scoped = interceptions(base / f"roster-p10-dev/guards{n}.json",
                           base / f"roster-p10-dev/guards{n}.trace",
                           release / "peacock-moves-test.exe") if roster_scope else None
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
    result = dict(simulator_sha256=host, intro_sha256=intro, playable_sha256=app, selected=suite,
                  controls=checks, characters=data)
    if scoped:
        result["scope"] = "29 historical Windows tests and roster-interceptions"
        result["interceptions"] = scoped
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=int)
    parser.add_argument("--release", default=ROOT / "build/parity-release", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--roster-scope", action="store_true",
                        help="Verify 29 historical checks plus independently compared roster-interceptions; defer the mixed test")
    args = parser.parse_args()
    result = verify(args.checkpoint, args.release, roster_scope=args.roster_scope)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Verified 30 Windows tests, Filia, 1,208 roster regressions, damage and cancels on",
          result["playable_sha256"])
