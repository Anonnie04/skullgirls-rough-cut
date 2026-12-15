"""Extend symmetric mirror strikes from the original contact through recovery.

The adapter is opt-in. Every other input uses the unmodified paired reference.
Both possible native strike orders must agree on every published observation.
"""

from __future__ import annotations

from types import SimpleNamespace

from filia_inventory import D, LK, LP
from filia_reference import UnsupportedTransition
from roster_inventory import CHARACTERS


def affects(case, frames=None, reason=None):
    """Only a mirror normal with one synchronized button edge and a neutral tail."""
    if (case.get("intent") != "trade" or case.get("category") != "trade" or
            case.get("character") not in CHARACTERS or case["character"] != case.get("opponent") or
            case.get("requires") or "recovery_source" in case):
        return False
    attacks = [(a, b) for a, b in case["frames"] if a or b]
    return attacks in ([(LP, LP)], [(D | LK, D | LK)])


def _snapshot(collision, pair, tick):
    first, second = pair
    row = dict(first.snapshot(), tick=tick, hits=1, blocked=0, stop=int(first.slot(0x34)),
               life=int(first.slot(0x40)), p2_hits=1, p2_blocked=0, p2_stop=int(second.slot(0x34)),
               p2_life=int(second.slot(0x40)), p2_x=second.x, p2_y=second.y,
               p2_pose=second.pose, p2_facing=int(second.right),
               p2_vx=second.slot(0x9E) * second.sign, p2_vy=second.slot(0x9F))
    row.update(collision.extra_fields(first, second))
    return row


def _check_points(collision, pair):
    # No additional contact is implied by the two accepted mode-1 calls.
    # Decline paths needing the projectile, flash or capture scene managers.
    for point in pair:
        if point.holding or point.ball or point.spike or collision.cpu.mem_read(point.actor + 0x33F, 1)[0]:
            raise UnsupportedTransition("nonstandard mirror recovery")


def _recovered(point, prefix, recovery):
    # Fukua's Stand hands off to Stand_Loop. Require the actual return
    # through Stand as well as a neutral, grounded terminal record.
    stand = point.tables.stand
    idle = point.current == stand or (
        point.current == point.tables.moves[stand]["successor"] and point.move["name"] == "Stand_Loop")
    return (idle and point.support and not point.slot(0x34) and not point.slot(0x35) and
            not point.hit and any(row[prefix + "move"] == stand for row in recovery))


def _recover(collision, pair, inputs):
    """Continue the paired x86 point clocks in their usual absolute P1/P2 order."""
    first, second = pair
    _check_points(collision, pair)
    first.viewport.pair(first, second, False)
    first.enemy_x, second.enemy_x = second.x, first.x
    first.set(8, int(second.threat))
    second.set(8, int(first.threat))
    frozen = [p.slot(0x34) > 0 for p in pair]
    for point, keys, stop in zip(pair, inputs, frozen, strict=True):
        if keys:
            raise UnsupportedTransition("non-neutral input during mirror recovery")
        if stop:
            collision.freeze(point, keys)
        else:
            point.advance(keys)
    _check_points(collision, pair)
    for i, point in enumerate(pair):
        if not frozen[i]:
            collision.push_force(point, pair[1 - i])
    for point in pair:
        collision.tick_stun(point)
    collision.separate(first, second)
    if any(point.eligible() for point in pair):
        raise UnsupportedTransition("additional active attack in mirror recovery")


def _trial(ordinary, collision, case, order):
    # incoming() runs both x86 descriptors before either reaction. Keep the
    # actual pair alive through hitstop, including the viewport and input rings.
    from roster_trades import incoming
    create = collision.participants
    pair = []

    def retain(*args):
        pair.extend(create(*args))
        return pair

    collision.participants = retain
    try:
        rows, before, impact = incoming(SimpleNamespace(collision=collision, run_case=ordinary), case, order)
    finally:
        collision.participants = create
    contact_tick = len(rows)
    if (not rows or len(pair) != 2 or len(before) != 2 or
            any(rows[-1][k] for k in ("hits", "blocked", "p2_hits", "p2_blocked")) or
            not all(p["move"] == case["expected_move"] and p["eligible"] for p in before)):
        raise UnsupportedTransition("missing requested mirror attack")
    _check_points(collision, pair)
    if not all(p["stop"] > 0 for p in impact):
        raise UnsupportedTransition("mirror contact without two stopped victims")
    rows.append(_snapshot(collision, pair, contact_tick))
    for tick in range(contact_tick + 1, len(case["frames"])):
        _recover(collision, pair, case["frames"][tick])
        rows.append(_snapshot(collision, pair, tick))
    recovery = rows[contact_tick + 1:]
    if not all(_recovered(point, prefix, recovery)
               for point, prefix in zip(pair, ("", "p2_"), strict=True)):
        raise UnsupportedTransition("mirror inputs end before both victims recover")
    return before, rows


def _paired(ordinary, collision, case):
    try:
        before, forward = _trial(ordinary, collision, case, (0, 1))
        reverse_before, reverse = _trial(ordinary, collision, case, (1, 0))
    except UnsupportedTransition as exc:
        # An unmeasured recovery never turns a short prefix into a pass.
        raise UnsupportedTransition(f"simultaneous strikes: {exc}") from exc
    if before != reverse_before:
        raise UnsupportedTransition("simultaneous strikes: startup changed on fresh replay")
    for tick, (a, b) in enumerate(zip(forward, reverse, strict=True)):
        if a != b:
            raise UnsupportedTransition(f"tick {tick}, simultaneous strikes depend on contact order")
        yield a


def configure(oracle):
    """Install after the other roster adapters. No host observations enter this path."""
    ordinary = oracle.run_case

    def run_case(case):
        if affects(case):
            yield from _paired(ordinary, oracle.collision, case)
        else:
            yield from ordinary(case)

    oracle.run_case = run_case
