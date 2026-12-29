"""Install paired spawn observers after the W24 adapters on both reference paths."""
from pathlib import Path

import roster_spawn_contacts
import roster_spawn_scene
import roster_spawn_shots

# These two W24 adapters acquired narrow dispatch hooks. A different edit
# to either one must never be mistaken for the release of these hooks.
HOOKS = {
    "ext/roster_contacts.py": (
        "7698a3e51e7b06e6ac7a213b87aadf14d5b4d54353a64390735a38f15daee6e1",
        "6c59f7c715afb85d9841f474a1e450a19f46b0dcc7021ae51023c5e3517f7ba6"),
    "ext/roster_projectiles.py": (
        "c66988825a89fe73a6c1a22fa726d59288b014fcd705972675a86c3c8e9c5886",
        "08da89a9b3311ed604b0103ff0555060d0d80f1f51dbaf540bf74c6c3809dc30"),
}
CAPTURES = frozenset(("parasoul", "umbrella", "eliza", "fukua", "squigly", "marie"))


def configure(oracle):
    roster_spawn_contacts.configure(oracle)
    roster_spawn_scene.configure(oracle)
    roster_spawn_shots.configure(oracle)


def hashes(character, digest):
    if character not in roster_spawn_scene.CHARACTERS:
        return {}
    names = ["roster_spawn_stage.py", "roster_spawn_scene.py", "roster_entities.py",
             "roster_animation_flags.py", "roster_categories.py", "roster_contacts.py"]
    if character in roster_spawn_contacts.CHARACTERS:
        names.append("roster_spawn_contacts.py")
    if character in roster_spawn_shots.CHARACTERS:
        names.append("roster_spawn_shots.py")
    if character in CAPTURES:
        names.append("roster_spawn_captures.py")
    return {"spawn/" + name: digest(Path(__file__).with_name(name)) for name in names}


def prior_trace(case, sources, legacy_lookup, read):
    """Remeasure all W24 child stops from reset. Keep disjoint traces immutable."""
    # The first object run covered everything except a separated attack
    # in Marie's seeded retry. A completed replay cannot have taken that
    # previously refused branch. Require the exact preceding worker and
    # current scene revisions. Never reuse an incomplete object replay.
    if sources.get("spawn/roster_spawn_scene.py") == (
            "1383ee17351a5af9643e2d4af3ae0ba6016bb14a8c7fee607ed698a85ebc81e0"):
        older = dict(sources)
        older["spawn/roster_spawn_scene.py"] = "519e3cab35f4b27bcab14fe69222ec78e7259d2d5f9567672cdabda3da5a593e"
        older["spawn/roster_spawn_stage.py"] = "623d0309e891a39ac38efc46d11854fd629c99715a25ddabb3568b493ebeaf14"
        prior = legacy_lookup(older)
        if prior.is_file():
            frames, reason = read(prior)
            if not reason and len(frames) == len(case["frames"]):
                return prior
    base = {key: value for key, value in sources.items() if not key.startswith("spawn/")}
    if len(base) == len(sources):
        return None
    for key, (current, previous) in HOOKS.items():
        if key in base:
            if base[key] != current:
                return None
            base[key] = previous
    prior = legacy_lookup(base)
    if not prior.is_file():
        return None
    _, reason = read(prior)
    if " child " in (reason or ""):
        return None
    return prior
