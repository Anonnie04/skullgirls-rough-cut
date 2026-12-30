"""Verify saved Challenge victories from ordinary keyboard input in fresh profiles.

The plan groups attempts by process. Consecutive identical challenges with the
same team are rematches, preserving the game's normal random state. Direction
bits 1/2/4/8 mean back/forward/down/up relative to the opponent. Attack bits
16/32/64/128/256/512 mean A/S/D/Z/X/C. The token 2:8 holds forward for eight
updates. An opening can be a string or a list of [duration, pattern] segments.
After the opening, repeat the given loop until results. No save is preloaded.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess


def digest(path):
    with path.open("rb") as source:
        h = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def opening(value):
    if isinstance(value, str):
        return value
    sequence = []
    for duration, pattern in value:
        if not 1 <= duration <= 60000 or not pattern:
            raise ValueError("Invalid segment")
        left = duration
        while left:
            for token in pattern.split(","):
                key, _, count = token.partition(":")
                ticks = min(left, int(count or "1"))
                if ticks <= 0:
                    raise ValueError(token)
                sequence.append(f"{int(key)}:{ticks}")
                left -= ticks
                if not left:
                    break
    return ",".join(sequence)


def play(exe, data, out, group, plan):
    work = out / group
    work.mkdir()
    env = os.environ.copy()
    for name in ("USERPROFILE", "APPDATA", "LOCALAPPDATA", "HOME", "XDG_CONFIG_HOME", "TMP", "TEMP"):
        env[name] = str(work)
    env.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")

    def invoke(option, commands, log):
        with (work / log).open("w", encoding="utf-8") as stream:
            result = subprocess.run([str(exe), str(data), option], input=commands, cwd=work, env=env,
                                    text=True, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f"{group} failed with {result.returncode}, see {work / log}")
        return (work / log).read_text(encoding="utf-8", errors="replace").splitlines()

    attempts = plan["attempts"]
    commands = "".join(f"{a['id']} {a['team']} {a['repeat']} {opening(a.get('opening', '-'))}\n" for a in attempts)
    rows = []
    for line in invoke("--playthrough", commands, "play.log"):
        if line.startswith("RESULT "):
            _, number, winner, method, updates, action, hp1, hp2 = line.split()
            rows.append(dict(id=int(number), winner=int(winner), method=method, updates=int(updates),
                             playable=int(action), player_hp=int(hp1), cpu_hp=int(hp2)))
    if [r["id"] for r in rows] != [a["id"] for a in attempts]:
        raise RuntimeError(f"Incomplete results in {work}")
    won = sorted({r["id"] for r in rows if r["winner"] == 1})
    if not won:
        raise RuntimeError(f"No wins in {work}")
    log = invoke("--reload-progress", " ".join(map(str, won)) + "\n", "reload.log")
    if f"RELOAD {len(won)}" not in log:
        raise RuntimeError(f"Missing reload in {work}")
    if not set(plan["wins"]).issubset(won):
        raise RuntimeError(f"Expected {plan['wins']}, won {won} in {work}")
    print(f"{group} saved and reloaded {won}", flush=True)
    return dict(results=rows, won=won, trace_sha256=digest(work / "trace.csv"),
                play_sha256=digest(work / "play.log"), reload_sha256=digest(work / "reload.log"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("build", "data", "out"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=1)
    parser.add_argument("--group", action="append", help="Run a subset by two-digit plan key")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / "tests" / "challenge_inputs.json"
    plan = json.loads(source.read_text(encoding="utf-8"))
    if sorted(i for group in plan.values() for i in group["wins"]) != list(range(1, 27)):
        raise SystemExit("Expected one route for each of the 26 Challenges")
    groups = args.group or list(plan)
    if len(set(groups)) != len(groups) or not set(groups) <= plan.keys():
        raise SystemExit("Invalid groups. Choose distinct entries from " + ", ".join(plan))
    exe = (args.build / ("challenge-moves-test.exe" if os.name == "nt" else "challenge-moves-test")).resolve(strict=True)
    data = args.data.resolve(strict=True)
    out = args.out.resolve()
    before, inputs = digest(exe), digest(source)
    out.mkdir(parents=True, exist_ok=False)
    report = dict(executable_sha256=before, inputs_sha256=inputs, data=data.name, groups={}, failed={})
    with ThreadPoolExecutor(args.jobs) as pool:
        tasks = {g: pool.submit(play, exe, data, out, g, plan[g]) for g in groups}
        for group, task in tasks.items():
            try:
                report["groups"][group] = task.result()
            except (OSError, RuntimeError, ValueError) as error:
                report["failed"][group] = str(error)
    rows = [r for g in report["groups"].values() for r in g["results"]]
    report.update(clears=sorted({r["id"] for r in rows if r["winner"] == 1}), attempts=len(rows),
                  wins=sum(r["winner"] == 1 for r in rows), updates=sum(r["updates"] for r in rows))
    if digest(exe) != before or digest(source) != inputs:
        raise SystemExit("Runner or inputs changed during the test")
    (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if report["failed"]:
        raise SystemExit(report["failed"])
    print(f"{len(report['clears'])} Challenges saved in {len(rows)} attempts")


if __name__ == "__main__":
    main()
