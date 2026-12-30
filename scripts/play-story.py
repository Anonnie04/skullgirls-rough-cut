"""Play Story with the ordinary keyboard controls and save one trace per fighter."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

# Longest route first to avoid leaving a single worker busy at the end.
ROSTER = ("fukua blackdahlia peacock eliza umbrella marie parasoul valentine "
          "cerebella bigband squigly robofortune painwheel double filia annie "
          "beowulf msfortune").split()
EPILOGUES = set("annie blackdahlia eliza fukua marie robofortune squigly umbrella".split())


def digest(path):
    with path.open("rb") as source:
        h = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def play(exe, data, out, fighter, retry):
    work = out / fighter
    profile = work / "profile"
    profile.mkdir(parents=True)
    env = os.environ.copy()
    for name in ("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP",
                 "XDG_CONFIG_HOME", "XDG_DATA_HOME", "TMPDIR"):
        env[name] = str(profile)
    env.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
    cmd = [exe, data, "--playthrough", fighter]
    if retry:
        cmd.append("--retry")
    log = work / "play.log"
    try:
        with log.open("xb") as stream:
            result = subprocess.run(cmd, cwd=work, env=env, stdout=stream,
                                    stderr=subprocess.STDOUT, timeout=600)
    except subprocess.TimeoutExpired:
        return {"error": "process timeout"}
    if result.returncode:
        return {"error": f"exit {result.returncode}"}
    text = log.read_text(encoding="utf-8", errors="replace")
    end = re.findall(r"^END frame (\d+) wins (\d+) losses (\d+) credits (\d+) saved 1 "
                     r"story 0 pages (\d+)/(\d+) epilogue ([01])$", text, re.M)
    if len(end) != 1:
        return {"error": "expected one successful exit"}
    frames, wins, losses, scroll, pages, total, epilogue = map(int, end[0])
    outcomes = re.findall(r"^WIN (\d+) .* match_over 1 timeout ([01])$", text, re.M)
    if (wins != len(outcomes) or losses != len(re.findall("^LOSS ", text, re.M))
            or pages != total or total != 64 or bool(epilogue) != (fighter in EPILOGUES)):
        return {"error": "unexpected fight or credits counts"}
    trace = work / "trace.csv"
    with trace.open("rb") as stream:
        ticks = sum(1 for line in stream) - 1
    if ticks < wins:
        return {"error": "missing input samples"}
    print(f"{fighter} finished with {wins} victories and {losses} retries", flush=True)
    return dict(frames=frames, wins=wins, losses=losses, input_ticks=ticks,
                timeout_wins=sum(int(value) for node, value in outcomes),
                credit_ticks=scroll, pages=pages, epilogue=bool(epilogue),
                trace_sha256=digest(trace), log_sha256=digest(log))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("build", "data", "out"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=1)
    parser.add_argument("--retry", action="store_true", help="Give no input on the first attempt")
    parser.add_argument("--fighter", choices=ROSTER, action="append", help="Repeat to check a subset")
    args = parser.parse_args()
    fighters = args.fighter or ROSTER
    if len(fighters) != len(set(fighters)):
        parser.error("Each fighter needs a unique directory")
    suffix = ".exe" if os.name == "nt" else ""
    exe = (args.build / ("story_roster-moves-test" + suffix)).resolve(strict=True)
    data = args.data.resolve(strict=True)
    before = digest(exe)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(args.jobs) as pool:
        tasks = {f: pool.submit(play, exe, data, out, f, args.retry) for f in fighters}
        results = {f: task.result() for f, task in tasks.items()}
    failed = [f for f in fighters if "error" in results[f]]
    totals = {k: sum(r.get(k, 0) for r in results.values()) for k in
              ("wins", "losses", "timeout_wins", "input_ticks", "pages", "epilogue")}
    report = dict(executable_sha256=before, data=data.name, retry=args.retry,
                  routes=results, failed=failed, totals=totals)
    (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if before != digest(exe):
        raise SystemExit("Story test was rebuilt during the run")
    if failed:
        raise SystemExit(f"See play.log under {out} for {failed}")
    if set(fighters) == set(ROSTER) and totals["wins"] != 129:
        raise SystemExit("Expected 129 victories")
    print(totals)


if __name__ == "__main__":
    main()
