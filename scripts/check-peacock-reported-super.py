"""Reproduce punch-only inputs and separated Argus beams against the local original.

Uses the existing native actor/child fixture. Negative trials compare super
selection; distance trials compare every reported point and super-child field.
Rendering is checked separately by peacock-moves-test --argus-distance.
"""
import argparse
import json
from pathlib import Path
import random
import sys

from peacock_projectiles import Probe, simulate, digest, bits
from peacock_supers import SuperReference, CHILDREN


def cases():
    for side in range(2):
        for right in range(2):
            forward = 2 if right else 1
            rng = random.Random(1234)
            patterns = {
                "neutral-pp": [48, 0] * 120,
                "neutral-ppp": [112, 0] * 120,
                "neutral-alternating": [16, 0, 32, 0, 64, 0] * 40,
                "neutral-random": [rng.choice([0, 16, 32, 48, 64, 80, 96, 112]) for _ in range(240)],
                "forward-pp": [forward | 48, forward] * 120,
                "down-pp": [4 | 48, 4] * 120,
                "missing-diagonal": [4, forward | 48] + [0] * 238,
                "expired-motion": [4, 4 | forward, forward] + [0] * 90 + [48, 0] * 73 + [0],
            }
            for label, keys in patterns.items():
                masks = [0] * 6 + keys + [0] * 140
                frames = [(0, k) if side else (k, 0) for k in masks]
                yield Probe(label, side, right, "filia", 1000, 201, 49, frames, 0), False
            for gap in (300, 510, 1000, 1600, 2400):
                masks = [0] * 6 + [4, 4 | forward, forward | 48] + [0] * 371
                frames = [(0, k) if side else (k, 0) for k in masks]
                yield Probe("distance", side, right, "filia", gap, 201, 49, frames, 0), True


def supers(rows):
    return [(t, int(p["move"])) for t, (p, _) in enumerate(rows) if 201 <= p["move"] <= 214]


def beam(rows):
    visible = []
    peak = 0
    for tick, (_, effects) in enumerate(rows):
        segments = [e for e in effects if e["child"] == 48]
        peak = max(peak, len(segments))
        if segments:
            visible.append(tick)
    return dict(peak_segments=peak, first=visible[0] if visible else None,
                last=visible[-1] if visible else None, ticks=len(visible))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--modules", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    build, data = args.build.resolve(), args.data.resolve()
    binary, dump = build / "peacock-moves-test.exe", build / "skullgirls-foit-dump.exe"
    trials = list(cases())
    (args.out / "inputs.txt").write_text("".join(c.line() for c, _ in trials), encoding="utf-8")
    actual, rollback = simulate(binary, data, [c for c, _ in trials])
    oracle = SuperReference(args.exe.resolve(), dump, data, args.modules.resolve())
    results = []
    for case, positive in trials:
        expected = list(oracle.trial(case))
        host = actual[case.name]
        if len(expected) != len(host):
            raise ValueError("Truncated trial " + case.name)
        original_supers, host_supers = supers(expected), supers(host)
        errors = []
        if original_supers != host_supers:
            errors.append("super selection differs")
        # The incomplete diagonal is measured, not presumed invalid: preserve
        # the original matcher leniency rather than enforcing a stricter motion.
        if not positive and case.label != "missing-diagonal" and (original_supers or host_supers):
            errors.append("motion-free/stale input unexpectedly selected a super")
        if positive:
            if not original_supers or beam(expected)["peak_segments"] != 7 or beam(host)["peak_segments"] != 7:
                errors.append("missing super or seven-segment primary beam")
            for tick, ((op, oe), (hp, he)) in enumerate(zip(expected, host)):
                he = [e for e in he if e["child"] in CHILDREN]
                if len(oe) != len(he):
                    errors.append(f"child count differs at {tick}")
                    break
                difference = next((key for a, b in [(op, hp), *zip(oe, he)] for key, value in a.items()
                                   if value != b[key] and bits(value) != bits(b[key])), None)
                if difference:
                    errors.append(f"{difference} differs at {tick}")
                    break
        results.append(dict(id=case.name, distance=positive, ticks=len(host), errors=errors,
                            original_super_frames=original_supers, host_super_frames=host_supers,
                            original_beam=beam(expected), host_beam=beam(host),
                            rollback_ticks=rollback.get(case.name, 0)))
        print(case.name, "PASS" if not errors else errors, flush=True)
    report = dict(scope=__doc__, cases=len(results), distance_cases=sum(p for _, p in trials),
                  mismatches=sum(bool(r["errors"]) for r in results),
                  original_sha256=digest(args.exe), test_sha256=digest(binary), dump_sha256=digest(dump),
                  script_sha256=digest(Path(__file__)), results=results)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(report["mismatches"]))


if __name__ == "__main__":
    sys.exit(main())
