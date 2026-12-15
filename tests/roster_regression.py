"""Run the original-backed regression groups from the roster investigation."""
import argparse
import importlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from filia_inventory import U
from roster_inventory import CHARACTERS, load_table
from roster_scenarios import generate_scenarios

runner = importlib.import_module("compare-roster")


def selected(args):
    # Both physical slots and both facings, with both eligible opponents.
    # Select named actions, not a fixed number of arbitrary generated rows.
    requested = {
        "parasoul": ["s-lp.close", "c-mp.close", "j-lp.block", "j-lk.block", "jump-forward.movement",
                     "jump-neutral.movement", "dash-back-pp.movement",
                     "s-phalanx.super", "brigade-1600.corner", "brigade-3100.corner", "s-phalanx-min.meter",
                     "dash-back-tap.movement", "delayed-crouch-turn.movement",
                     "j-b-wk-descent-block.contact", "j-mk-descent-hit.contact",
                     "j-mk-descent-block.contact", "j-lk-to-j-mk.cancel", "s-b-hk.close",
                     "forward-grab.throw", "forward-tech.throw", "back-grab.throw",
                     "back-tech.throw", "air-tech.throw", "air-grab.throw"],
        "peacock": ["delayed-crouch-turn.movement", "jump-neutral.movement", "j-lp.block",
                    "j-mp.block", "j-hp.block", "air-tech.throw", "c-lp-to-c-mp.cancel",
                    "forward-tech.throw", "back-tech.throw", "air-grab.throw",
                    "s-teleport-h.special", "s-teleport-h.release",
                    "dash-back-pp.movement", "dash-back-tap.movement",
                    "airdash-forward-tap.movement", "airdash-forward-pp.movement",
                    "airdash-back-tap.movement", "airdash-back-pp.movement",
                    "doublejump-neutral.movement", "doublejump-forward.movement",
                    "doublejump-back.movement"],
        "umbrella": ["idle.movement", "delayed-crouch-turn.movement", "j-lp.block", "j-mp.block",
                     "c-mk.whiff", "air-tech.throw", "forward-tech.throw", "back-tech.throw",
                     "c-lp-to-c-mp.cancel"],
        "cerebella": ["jump-back.movement", "superjump-forward.movement", "superjump-back.movement",
                      "j-mp.whiff", "s-rushpunch-l-hct.special", "s-rushpunch-m-hct.special",
                      "s-rushpunch-h-hct.special"],
        "msfortune": ["dash-forward-pp.movement", "dash-forward-tap.movement", "c-lp-to-c-mp.cancel"],
        "painwheel": ["dash-forward-pp.movement", "dash-forward-tap.movement",
                      "c-hp.close",
                      "dash-back-pp.movement", "dash-back-tap.movement", "c-lk-to-c-mk.cancel",
                      "c-lp.whiff", "c-lp.close", "forward-miss.throw", "back-miss.throw", "c-wp-early.contact"],
        "valentine": ["dash-forward-pp.movement", "dash-forward-tap.movement",
                      "dash-back-pp.movement", "dash-back-tap.movement", "c-lp-to-c-mp.cancel",
                      "j-mk.whiff", "j-hp.whiff", "j-hp.close", "j-hp.block"],
        "double": ["j-mk.whiff", "j-mk.block", "s-subzeroslide.special", "s-stabbingpeach-l.release",
                   "s-gradiusmoai-below.meter", "c-lk-to-c-mk.cancel"],
        "squigly": ["c-lk-to-c-mk.cancel", "j-mp.whiff", "j-mk.whiff", "j-hp.whiff", "j-hp.close", "j-hp.block"],
        "bigband": ["c-lp-to-c-mp.cancel", "c-mk-to-c-hk.cancel"],
        "fukua": ["walk-forward.movement", "c-lk-to-c-mk.cancel"],
        "eliza": ["dash-forward-pp.movement", "dash-forward-tap.movement", "j-hk.whiff", "j-lk-to-j-mk.cancel"],
        "beowulf": ["s-lp.whiff", "c-lp.whiff", "c-lk.whiff", "j-lp.whiff",
                    "dash-forward-pp.movement", "dash-forward-tap.movement"],
        "robofortune": ["c-lp-to-c-mp.cancel", "delayed-crouch-turn.movement"],
        "annie": ["j-mk.whiff", "c-hp.whiff", "c-lp-to-c-mp.cancel", "s-meteorright.super",
                  "s-meteorright-min.meter", "s-taunt.release", "s-f-hp.close"],
        "blackdahlia": ["c-lp-to-c-mp.cancel", "s-counter-l.special", "s-counter-m.release"],
        "marie": ["dash-back-pp.movement", "dash-back-tap.movement", "j-mk.whiff",
                  "j-mp.whiff", "j-mp.close", "j-mp.block", "j-hk.block", "c-mk-to-c-hk.cancel",
                  "forward-tech.throw", "back-tech.throw"],
    }
    for name in args.character or requested:
        table = load_table(name, args.build / ("skullgirls-foit-dump" + runner.EXT), args.data)
        rows = generate_scenarios(table, include_crossings=True, include_meter_paths=True)
        selected_ids = set()
        if name in ("parasoul", "peacock"):
            meters = [c for c in rows if c["category"] == "meter-path"]
            if len(meters) != 64:
                raise ValueError(f"Missing {name} meter boundary controls")
            selected_ids.update(c["id"] for c in meters)
        for action in requested[name]:
            wanted = {f"{name}.vs-{other}.p{side}.{action}.{suffix}" for other in (name, "filia")
                      for side in (1, 2) for suffix in ("r", "l")}
            batch = [r for r in rows if r["id"] in wanted]
            if len(batch) != len(wanted) or {r["id"] for r in batch} != wanted:
                raise ValueError(f"Missing {name} regression inputs for {action}")
            selected_ids.update(wanted)
        # A low-meter rejection is unproven without the corresponding
        # at-threshold action. Keep both in the filtered input file.
        controls = {r["control_id"] for r in rows if r["id"] in selected_ids and "control_id" in r}
        selected_ids.update(controls)
        if selected_ids - {r["id"] for r in rows}:
            raise ValueError(f"Missing {name} regression meter controls")
        yield from (r for r in rows if r["id"] in selected_ids)
        if name == "peacock":
            # The nominal stationary whiff at 1300 is a real gunshot
            # hit. Preserve that unresolved request in the main survey.
            # Separately require a hit at the maximum gap and a real
            # evasion at the original gap, using identical shot inputs.
            stationary = [c for c in rows if ".s-hp.whiff." in c["id"]]
            if len(stationary) != 8:
                raise ValueError("Incomplete Peacock long-range controls")
            for source in stationary:
                stem = source["id"]
                yield dict(source, id=stem.replace("s-hp.whiff", "s-hp-maximum.contact"),
                           gap=1400, category="contact", intent="hit")
                frames = [list(pair) for pair in source["frames"]]
                for tick in range(36, 41):
                    frames[tick][2-source["player"]] = U
                yield dict(source, id=stem.replace("s-hp.", "s-hp-jump."), frames=frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-regression")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    rows = list(selected(args))
    args.out.mkdir(parents=True, exist_ok=True)
    cases = args.out / "regression.jsonl"
    runner.save(cases, b"".join(runner.encode(c) + b"\n" for c in rows))
    return subprocess.call([sys.executable, "-B", ROOT / "scripts/compare-roster.py", "--fast",
                            "--cases", cases, "--build", args.build, "--data", args.data,
                            "--out", args.out, "--jobs", str(args.jobs)])


if __name__ == "__main__":
    sys.exit(main())
