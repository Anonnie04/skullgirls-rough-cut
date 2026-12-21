"""Extend original grounded-assist measurements into long actions and throws."""

from copy import copy
from functools import partial
import json
from pathlib import Path
import struct

from filia_inventory import B, F, LP, LK
from filia_reference import UnsupportedTransition, _Trial
import roster_anchors
import roster_categories
import roster_throw_camera
import roster_point_release
import roster_release_stop
import roster_reserve as base
import roster_reserve_extra as legacy
from roster_reserve_tools import parser, runner, verify
import roster_spawn_scene as children
import roster_team

SOURCES = ("filia_named_assists", "roster_named_assists", "roster_reserve", "roster_anchors",
           "roster_categories", "roster_inventory", "roster_contacts", "roster_predicates",
           "roster_spawn_scene", "roster_animation_flags", "roster_entities")
PREVIOUS = ("roster_reserve_extra", "roster_point_release", "roster_release_stop")
EXTRA = (*PREVIOUS, "roster_spawn_captures", "roster_visuals", "roster_throw_camera")
# Only these measured grounded throw paths read camera edges from
# owner slots 0x0f and 0x10. Keep other throw environments unchanged.
VIEWPORT = frozenset({"beowulf", "blackdahlia", "umbrella"})
OLD_RECOVERY = "7af3f5974c20b1dfe90cde99c93f6b3db5b6716c43a3ccba8501ceccfe82639a"


def paths(modules):
    return [Path(__file__).with_name(name + ".py") for name in modules]


def cases(binary, data, name):
    yield from base.cases(binary, data, name)
    if name == "fukua":
        yield from legacy.cases(binary, data, name)


class _Prior:
    """Read only the exact original banks. Host fields never drive selection."""

    def __init__(self, args):
        self.folders = args.baseline
        self.name = None
        self.originals = {}
        self.recovered = set()
        self.hashes = roster_team.hashes(args, args.build / ("skullgirls-foit-dump" + runner.EXT))
        for f in paths((*SOURCES, "roster_reserve_tools")):
            self.hashes[f.name] = runner.filia.digest(f)

    def load(self, name):
        self.name = name
        self.originals.clear()
        for folder in self.folders:
            path = folder / (name + ".json")
            if not path.is_file():
                continue
            report = json.loads(path.read_bytes())
            hashes = dict(self.hashes)
            if report["fixture"] == "grounded assist recovery":
                for source in paths(PREVIOUS):
                    hashes[source.name] = runner.filia.digest(source)
                hashes["roster_reserve_recovery.py"] = OLD_RECOVERY
            elif report["fixture"] == "legacy named strike controls":
                helper = Path(legacy.__file__)
                hashes[helper.name] = runner.filia.digest(helper)
            elif report["fixture"] != "grounded assists":
                raise ValueError(f"Unexpected prior fixture at {path}")
            if hashes != report["reference_hashes"]:
                continue
            inputs = list(map(json.loads, path.with_suffix(".jsonl").read_bytes().splitlines()))
            index = runner.key(inputs)
            if index != report["reference_key"] or name != report["character"]:
                raise ValueError(f"Stale baseline inputs at {path}")
            cache = folder / ".reference" / runner.key(hashes) / (index + ".json")
            expected = json.loads(cache.read_bytes())
            if set(expected) != {c["id"] for c in inputs}:
                raise ValueError(f"Stale baseline reference at {cache}")
            for c in inputs:
                row = expected[c["id"]]
                if report["fixture"] == "grounded assist recovery":
                    self.recovered.add(runner.key(c))
                key = runner.key(c)
                if self.originals.setdefault(key, row) != row:
                    raise ValueError(f"Conflicting original traces for {c['id']}")

    def find(self, c):
        if c["character"] != self.name:
            self.load(c["character"])
        return self.originals.get(runner.key(c))


def release_scope(c):
    return (c["probe"] == "throw" and c["character"] in
            (roster_point_release.CHARACTERS | roster_release_stop.CHARACTERS))


class _Requests:
    """Complete only the observed native post-contact child initializers."""

    def supports(self, source, hit):
        manager = getattr(source, "spawn_objects", None)
        return manager is not None and (manager.name, hit["child_on_hit"]) in {
            ("bigband", 27), ("bigband", 29), ("squigly", 89)}

    def prepare(self, source, target, hit):
        return children._Request(source.spawn_objects, source, target, hit["child_on_hit"])


def _configure(oracle):
    if getattr(oracle, "reserve_recovery", False):
        return
    oracle.reserve_recovery = True
    roster_anchors.configure(oracle)
    roster_point_release.configure(oracle)
    roster_release_stop.configure(oracle)
    oracle.collision._spawn_contacts = children._Contacts(_Requests())


def _action_frame(owner, frame, *, variant=False):
    # Retain the emitter's writes and the first coordinate. Only Bite Grab
    # requires a later child tick for this isolated dispatcher probe.
    for spawn in frame["spawns"]:
        if spawn["child"] == 0xffff:
            if spawn["script"]:
                raise UnsupportedTransition("scripted shared effect on reserve")
            continue
        body = owner.spawn_objects.spawn(owner, spawn)
        owner.children.append((body.child, body.x))
        # Umbrella's tip publishes its terminal state to the reserve
        # through slot b0. Discarding it leaves BiteGrab_Extend_Loop stuck.
        if not (owner.tables.arguments[2] == "umbrella" and owner.current == 233 and body.child == 50):
            owner.spawn_objects.live.remove(body)
    _Trial.apply_frame(owner, dict(frame, spawns=[]), variant=variant)


def _actors(oracle, c):
    reserve, source = base.grounded(oracle, c)
    lead, target = base.actors(oracle, c, reserve)
    base.install_categories(oracle, (reserve, lead, target))
    if c["character"] == "umbrella":
        # The active fighter wrapper seeds a post-Stand tier. A newly
        # selected offscreen member has never run the manager from move 20.
        reserve.set(0x68, reserve.fighter["initial"][0x68])
    if c["probe"] == "throw" and c["character"] in VIEWPORT:
        reserve.select = partial(roster_throw_camera._select, reserve, reserve.select)
    if c["probe"] == "named":
        # Standalone dispatcher, with a stationary dummy. The original
        # isolated step does not use point-body viewport clipping, even
        # when a teleport crosses the dummy's starting position.
        reserve.native = copy(reserve.native)
        step = reserve.native.step

        def unpaired_step(*args, collide=True, bounds=None):
            return step(*args, collide=collide, bounds=None)

        if not (c["character"] == "umbrella" and c["target"] == 233):
            reserve.native.step = unpaired_step
        reserve.apply_frame = partial(_action_frame, reserve)
        # A known grounded dummy is present for enemy-dependent records.
        # Set a real viewport instead of the isolated Filia distance guard.
        pair = (reserve, target) if c["player"] == 1 else (target, reserve)
        reserve.viewport.pair(*pair, True)
        if c["character"] == "painwheel" and c["target"] == 200:
            # Flight consults the top bound before its airborne update.
            # Publish the native viewport block omitted by _Trial.select.
            original_select = reserve.select

            def select_with_view():
                from unicorn.x86_const import UC_X86_REG_EDI
                reserve.native.cpu.reg_write(UC_X86_REG_EDI, reserve.actor)
                reserve.native.run(0x498423, 0x498456)
                return original_select()

            reserve.select = select_with_view
        if c["character"] in ("eliza", "cerebella"):
            n = oracle.native
            raw, root, count = roster_categories._registry({reserve.actor: reserve.tables.definitions})
            n.cpu.mem_write(roster_categories.BASE, raw)
            n.put(0xC60314, "II", root, count)
            reserve.dispatch = partial(roster_categories._dispatch, reserve)
    if c["character"] == "umbrella" and c["probe"] == "throw":
        manager = reserve.spawn_objects
        ordinary = manager.spawn

        def spawn(carrier, request):
            child = ordinary(carrier, request)
            # Here the first spawn is a visual 62 from move 187. The
            # capture registry requires the actual origin of helper 64.
            if carrier is reserve and child.child == 64 and reserve.current == 189:
                manager.entry = reserve.current
            return child

        manager.spawn = spawn
    if c["opponent"] == "valentine" and c["probe"] == "throw":
        # A successful ground tech can emit the defender's child 19,
        # which can write parent flags. Use the other native actor bank.
        pair = (reserve, target) if c["player"] == 1 else (target, reserve)
        target.spawn_objects = children._Objects(oracle.collision, pair, 2 - c["player"],
                                                 oracle.reserve_decks, {"seeded"})
        ordinary_frame = target.apply_frame

        def defender_frame(frame, *, variant=False):
            if target.current == 157 and frame["spawns"]:
                for spawn in frame["spawns"]:
                    if spawn["child"] != 19:
                        raise UnsupportedTransition("unknown tech child")
                    target.spawn_objects.spawn(target, spawn)
                frame = dict(frame, spawns=[])
            ordinary_frame(frame, variant=variant)

        target.apply_frame = defender_frame
    return reserve, source, lead, target


def _run(oracle, c, result):
    _configure(oracle)
    reserve, source, lead, target = _actors(oracle, c)
    action, strike = c["probe"] == "named", c["probe"] == "strike"
    frames, moves, hits = result["frames"], [], [0, 0]
    result["moves"] = moves
    side, scene = c["player"] - 1, oracle.collision
    limit = 480 if action else 120 if strike else 360
    for tick in range(limit):
        reserve.path.clear()
        reserve.children.clear()
        attached = reserve.holding
        if not action:
            pair = (lead, target) if strike or c["character"] in VIEWPORT else (reserve, target)
            reserve.viewport.pair(*(pair[::-1] if side else pair), tick == 0)
            lead.enemy_x = reserve.enemy_x = target.x
            target.enemy_x = lead.x
            reserve.set(8, int(target.threat))
            target.set(8, int(lead.threat))
            lead.advance((B if reserve.right else F) if 60 <= tick < 78 else 0)
        if reserve.slot(0x34) > 0:
            scene.freeze(reserve, 0)
            row = reserve.snapshot()
        else:
            row = reserve.advance(0)
        if not tick:
            result["dispatch"] = reserve.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(reserve.actor + 0x354, 4))
            if reserve.path[:3] != [source, source, c["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if reserve.move["name"] in base.DEPARTURE:
            result["departure"] = reserve.move["name"]
            break
        if not moves or reserve.current != moves[-1][1]:
            moves.append([tick, reserve.current])
        if action:
            if c["character"] == "umbrella" and c["target"] == 233:
                reserve.spawn_objects.advance()
                for tip in reserve.spawn_objects.live:
                    if tip.child == 50 and tip.hit and tip.eligible() and not tip.connected:
                        from roster_visuals import _disjoint
                        if not _disjoint(scene, tip, target):
                            raise UnsupportedTransition("Bite Grab contact in named action")
            row.update(tick=tick, selected=result["dispatch"][2], children=len(reserve.children),
                       child_x=reserve.children[0][1] if reserve.children else 0)
            frames.append({k: row[k] for k in base.FIELDS["named"]})
            continue
        mask = c["defense"] if strike else LP | LK if tick == c["defense"] else 0
        if attached:
            before = target.slot(0x34)
            attached.tick(mask)
            if not reserve.holding and before != target.slot(0x34):
                result["release"] = dict(tick=tick, move=reserve.current, before=before,
                                         after=target.slot(0x34))
        elif target.slot(0x34) > 0:
            scene.freeze(target, mask)
        else:
            target.advance(mask)
        scene.tick_stun(reserve)
        scene.tick_stun(target)
        if not attached and not reserve.holding and not getattr(reserve.spawn_objects, "linked", None):
            scene.separate(lead, target)
        reserve.spawn_objects.advance()
        if hasattr(target, "spawn_objects"):
            target.spawn_objects.advance()
            if any(actor.hit for actor in target.spawn_objects.live):
                raise UnsupportedTransition("attacking tech child")
        ready = [child for child in reserve.spawn_objects.live
                 if not child.paused and child.hit and child.pose > 1 and child.eligible()]
        contact = None
        if ready:
            if (c["character"] == "umbrella" and c["probe"] == "throw"
                    and all(child.child == 64 for child in ready) and not reserve.eligible()):
                reserve.spawn_objects.contacts()
            elif (strike and not reserve.eligible() and len(ready) == 1
                  and (c["character"], ready[0].child) in {("robofortune", 2), ("blackdahlia", 20)}):
                contact = reserve.spawn_objects.collide(ready[0])
                if contact == "capture":
                    raise UnsupportedTransition("capturing reserve normal child")
                if contact is not None:
                    result["contact_child"] = ready[0].child
            else:
                raise UnsupportedTransition(f"interactive reserve child {ready[0].child}")
        if not attached and reserve.eligible():
            contact = scene.native_contact(reserve, target)
            if contact == "capture":
                if strike:
                    raise UnsupportedTransition("capture during reserve normal")
                scene.capture(reserve, target, hits, side)
            elif contact is not None and not strike:
                raise UnsupportedTransition("non-capture during reserve throw")
        sample = dict(tick=tick, pose=reserve.pose, x=reserve.x, y=reserve.y, facing=int(reserve.right),
                      holding=int(bool(reserve.holding)), hits=int(contact is False) if strike else hits[side],
                      blocked=int(contact is True), stop=int(reserve.slot(0x34)), p2_life=int(target.slot(0x40)),
                      p2_x=target.x, p2_y=target.y, p2_pose=target.pose, p2_facing=int(target.right),
                      p2_stop=int(target.slot(0x34)), p2_vx=target.sign*target.slot(0x9E), p2_vy=target.slot(0x9F))
        frames.append({k: sample[k] for k in base.FIELDS[c["probe"]]})
        if strike and contact is not None:
            if contact is not bool(c["defense"]):
                result["unreached"] = "wrong strike outcome"
            return
    else:
        raise UnsupportedTransition("action did not finish in observation window")
    if not frames:
        result["unreached"] = "action had no visible record"
    elif strike:
        result["unreached"] = "no strike contact"
    elif not action:
        tech = c["intent"] == "tech-last"
        teched = any("ThrowTeched" in reserve.tables.moves[i]["name"] for _, i in moves)
        if (not any(x["holding"] for x in frames) or frames[-1]["holding"] or teched != tech or
                (frames[-1]["p2_life"] < frames[0]["p2_life"]) == tech):
            result["unreached"] = "missing throw, release, damage or intended tech"


def measure(oracle, c, result, *, baseline):
    old = baseline.find(c)
    remeasure = (c["character"] == "umbrella" or
                 (c["probe"] == "throw" and c["character"] in VIEWPORT) or
                 (c["probe"] == "named" and c["character"] == "painwheel" and c["target"] == 200))
    if old:
        remeasure |= (bool(old.get("reason")) or
                      (c["probe"] == "named" and "prior_ticks" in old) or
                      (release_scope(c) and runner.key(c) not in baseline.recovered))
    if old and not remeasure:
        result.update(old)
        return
    try:
        _run(oracle, c, result)
    except UnsupportedTransition as exc:
        result["reason"] = str(exc)
    except ValueError as exc:
        if str(exc) not in ("Unknown command predicate", "Unexpected command layout",
                            "Command condition too large"):
            raise
        result["reason"] = str(exc)
    if old:
        before, after = old["frames"], result["frames"]
        count = min(len(before), len(after))
        for t in range(count):
            if before[t] != after[t]:
                result["changed"] = {"tick": t, "fields": [k for k in before[t] if before[t][k] != after[t][k]]}
                count = t
                break
        result["prior_ticks"] = len(before)
        result["unchanged_prefix"] = count
        if result.get("changed"):
            if c["character"] == "umbrella":
                scope = "offscreen hunger and live capture viewport"
            elif c["probe"] == "throw":
                scope = "lead camera and linked reserve"
            elif c["probe"] == "named":
                scope = "isolated action viewport"
            else:
                raise ValueError("unexpected change to earlier strike")
            result["changed"]["scope"] = scope


if __name__ == "__main__":
    cli = parser(__doc__, "roster-reserve-long")
    cli.add_argument("--baseline", action="append", type=Path, default=[])
    args = cli.parse_args()
    if args.fresh:
        args.baseline = []
    reference = partial(measure, baseline=_Prior(args))
    files = [Path(__file__), *paths(SOURCES + EXTRA)]
    raise SystemExit(verify(args, "grounded reserve actors", files, cases, reference, base.host, restore=True))
