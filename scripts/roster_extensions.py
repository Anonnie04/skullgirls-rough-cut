"""Roster-only reference extensions and their native input dependencies.

Diagnostic probes that need the pre-contact pair use the base configuration.
The full comparison additionally installs these hooks on both worker paths.
"""
from pathlib import Path

import roster_contacts
import roster_entities
import roster_projectiles
import roster_simultaneous


# Additional native dependencies beyond the base reference and original_*.py.
# The simultaneous adapter consumes the other hooks' pre-contact replay.
ADAPTERS = (
    (roster_entities, ("roster_animation_flags.py",)),
    (roster_projectiles, ("parasoul_projectiles.py", "peacock_projectiles.py",
                          "roster_fast.py", "roster_visuals.py")),
    (roster_contacts, ()),
    (roster_simultaneous, ("roster_trades.py", "filia_inventory.py")),
)


def configure(oracle):
    for adapter, _ in ADAPTERS:
        adapter.configure(oracle)


def applicable(character):
    return [(module, extra) for module, extra in ADAPTERS
            if character in getattr(module, "CHARACTERS", ())]


def hashes(character, digest):
    result = {}
    for module, extra in applicable(character):
        for filename in (module.__file__, *extra):
            path = Path(__file__).parent / filename
            result["ext/" + path.name] = digest(path)
    if result:
        result["ext/roster_extensions.py"] = digest(Path(__file__))
    return result


def prior_trace(case, sources, legacy_lookup, read):
    """Reuse a legacy trace only when no new handler could have run.

    A previous reference can only have missed an extension if it stopped
    before that step. Always remeasure the whole input for an affected stop.
    Never infer the suffix from the host or edit a prior trace in place.
    """
    base = {k: v for k, v in sources.items() if not k.startswith("ext/")}
    if len(base) == len(sources):
        return None
    prior = legacy_lookup(base)
    if not prior.is_file():
        return None
    frames, reason = read(prior)
    if any(module.affects(case, frames, reason) for module, _ in applicable(case["character"])):
        return None
    return prior
