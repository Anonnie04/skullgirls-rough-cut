"""Compare the roster with the extended native fixture, including legacy controls.

Keep compare-roster.py usable on its own to reproduce the frozen surveys.
Install the same additional scene adapters in spawned workers on Windows.
"""

import importlib
from pathlib import Path

import roster_action_categories
import roster_air_camera
import roster_combo_recovery
import roster_flatline
import roster_head_setup
import roster_incoming_gap
import roster_life_settlement
import roster_move_camera
import roster_operation
import roster_roll_motion
import roster_robo_wall
import roster_rush_camera
import roster_spawn_captures
import roster_special_capture
import roster_zero_release

runner = importlib.import_module("compare-roster")
_legacy_dependencies = runner.dependencies
ADAPTERS = (roster_head_setup, roster_robo_wall, roster_rush_camera, roster_move_camera,
            roster_zero_release, roster_roll_motion, roster_air_camera, roster_special_capture,
            roster_operation, roster_flatline, roster_action_categories, roster_life_settlement,
            roster_combo_recovery, roster_incoming_gap)


def dependencies(args, dump, character=None):
    sources = _legacy_dependencies(args, dump, character)
    # Valentine uses _HelperLink only in the Operation extension. Fold it
    # into that key so removing the adapter restores the exact prior bank.
    name = Path(roster_operation.__file__).name
    if name in sources:
        helper = Path(roster_spawn_captures.__file__)
        sources[name] = runner.key({name: sources[name], helper.name: runner.filia.digest(helper)})
    return sources


def install():
    if runner.SCENE_FIXES[:len(ADAPTERS)] != ADAPTERS:
        runner.SCENE_FIXES = ADAPTERS + runner.SCENE_FIXES
        runner.dependencies = dependencies


# Windows workers re-import the entry point as __mp_main__. Importing the
# module from the historical audit must leave its dependency set untouched.
if __name__ in ("__main__", "__mp_main__"):
    install()
if __name__ == "__main__":
    raise SystemExit(runner.main())
