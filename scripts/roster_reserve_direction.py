"""Publish the original last-attacker direction while a reserve holds a victim."""

from pathlib import Path

from filia_reference import UnsupportedTransition
import roster_reserve as base
import roster_reserve_camera as camera
import roster_reserve_order as order
import roster_reserve_recovery as recovery
from roster_reserve_tools import parser, verify


def measure(oracle, case, result):
    if case["character"] != "eliza" or case["probe"] != "throw":
        raise ValueError("Expected Eliza reserve throw")
    recovery._configure(oracle)
    scene = oracle.collision
    ordinary = scene.capture
    result["direction_changes"] = []

    def capture(owner, target, hits, side):
        ordinary(owner, target, hits, side)
        link = owner.holding
        if not link or link.target is not target:
            raise UnsupportedTransition("missing active capture")
        held = link.tick

        def visit(mask):
            held(mask)
            if owner.holding is link:
                # The real 0058C1A8 visit includes the 004981D0
                # preparation omitted by the isolated held input scan.
                # The last attacker is not necessarily the active point.
                before = target.slot(0x18)
                scene.source_direction(target)
                after = target.slot(0x18)
                if before != after:
                    result["direction_changes"].append([len(result["frames"]), before, after])

        link.tick = visit

    scene.capture = capture
    try:
        camera.measure(oracle, case, result)
    finally:
        scene.capture = ordinary


if __name__ == "__main__":
    cli = parser(__doc__, "roster-reserve-direction")
    args = cli.parse_args()
    if args.character and args.character != ["eliza"]:
        cli.error("Only Eliza has this measured held-direction path")
    args.character = ["eliza"]
    files = [Path(__file__), Path(order.__file__), Path(camera.__file__), Path(recovery.__file__),
             *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve held direction", files, camera.cases, measure,
                           base.host, restore=True))
