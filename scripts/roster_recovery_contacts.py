"""Run conditional burst descriptors and the Slice actor in the paired recovery fixture."""

import sys

import roster_contacts
import roster_recovery as recovery
import roster_spawn_scene

CHARACTERS = frozenset(("msfortune", "valentine"))


def affects(case, frames=None, reason=None):
    # Re-measure the complete roster of controls for each new adapter.
    return case["character"] in CHARACTERS


def configure(oracle):
    # Each reference worker owns a single emulator. The API also permits
    # in-process runs, so restore the ordinary scene lists after each case.
    play = oracle.run_case

    def run(case):
        name = case["character"]
        if name not in CHARACTERS or case["category"] != "recovery":
            yield from play(case)
            return
        table = oracle.table(name)
        if name == "msfortune":
            # FUN_0049e470 must receive the full comparison list on the
            # recipient, including the category exclusion on both variants.
            entries = tuple(m["index"] for m in table.moves
                            if m["name"] in ("Burst_ForReal", "Burst_ForReal_KeepUndizzy"))
            if len(entries) != 2:
                raise ValueError("Missing burst variants")
            registry = roster_contacts.MOVES
        else:
            # Wait/Slice can write back to its parent through flag 0x28.
            # Advance the actual child and its two secondary requests.
            child = table.fighter["children"][5]
            if [m["name"] for m in child["moves"]] != ["Wait", "Slice"]:
                raise ValueError("Unexpected Valentine Slice definition")
            entries = (5,)
            registry = roster_spawn_scene.ROOTS
        previous = registry.get(name)
        registry[name] = (*previous, *entries) if previous is not None else entries
        try:
            yield from play(case)
        finally:
            if previous is None:
                del registry[name]
            else:
                registry[name] = previous

    oracle.run_case = run


def install():
    recovery.install()
    runner = recovery.runner
    module = sys.modules[__name__]
    if module not in runner.SCENE_FIXES:
        runner.SCENE_FIXES += (module,)


if __name__ in ("__main__", "__mp_main__"):
    install()
if __name__ == "__main__":
    raise SystemExit(recovery.main())
