"""Compare Stunt Double inputs after an actual paired jab earns blockstun.

The point starts at neutral.  The original reserve reads that live point's
block state, meter and position; no reaction or successful command is seeded.
"""

import argparse
from collections import Counter
from copy import copy
import json
from pathlib import Path

from filia_inventory import B, F, HP, HK, LP, MP, MK, mirror
from filia_reference import UnsupportedTransition
import roster_native
from roster_fast import FastRosterReference
from roster_inventory import CHARACTERS, ROOT
from roster_reserve_tools import command, first_difference as observed_difference, runner
import roster_team
import roster_spawn_scene as children
import roster_stunts as stunts

FIELDS = stunts.FIELDS
LIVE = ("blockstun", "stop", "life", "blocks")
OBSERVED = (*FIELDS, "guarding", "stop", "life", "blocks")
VISIBLE = (*OBSERVED, "point_move", "point_pose")


class _SelectionComplete(Exception):
    """Stop a selector-only probe before the outgoing point's next scan."""


def first_difference(original, actual, visible=False):
    # The host's blockstun member also owns the recovery dispatch tick.
    # Observe the displayed guard state and command outcomes, retaining
    # the two differently phased raw counters as explicit diagnostics.
    fields = VISIBLE if visible else OBSERVED
    return observed_difference([{k: r[k] for k in fields} for r in original],
                               [{k: r[k] for k in fields} for r in actual])


def stage_meter(native, actor, *, observe=False):
    """Run the actual 00589530 meter clamp, optionally on a private copy."""
    from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM2
    if observe:
        # exact_meter() exposes the capped balance. The contact pass can
        # transiently exceed that cap before the next actor update.
        scratch = 0x20a1000
        native.cpu.mem_write(scratch + 0x108, bytes(native.cpu.mem_read(actor + 0x108, 4)))
        actor = scratch
    raw = native.cpu.cpu
    saved = raw.context_save()
    try:
        native.cpu.reg_write(UC_X86_REG_ESI, actor)
        native.cpu.reg_write(UC_X86_REG_XMM2, 0)
        native.run(0x589975, 0x5899a6)
        return stunts._read(native, actor + 0x108, "f")
    finally:
        raw.context_restore(saved)


def stage_positions(native, point, reserves):
    """Publish the live point origin through the original 0058CF20 block."""
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_XMM2
    raw = native.cpu.cpu
    saved = raw.context_save()
    stage = 0x20a2000
    try:
        for reserve in reserves:
            native.put(stage + 0x1d4, "I", reserve.actor)
            native.put(native.stack - 0x158, "i", int(point.x))
            native.put(native.stack - 0x144, "i", int(point.y + native.floor))
            native.put(native.stack - 0x168, "i", 0)
            native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
            native.cpu.reg_write(UC_X86_REG_EDI, stage)
            native.cpu.reg_write(UC_X86_REG_ESI, reserve.actor)
            native.cpu.reg_write(UC_X86_REG_XMM2, int.from_bytes(
                bytes(native.cpu.mem_read(point.actor + 0xe0, 4)), "little"))
            native.run(0x58cf20, 0x58cf65)
    finally:
        raw.context_restore(saved)


def update_viewport(actor, enemy, player):
    """Run the original camera with the entrants' actual move categories."""
    view = actor.viewport
    pair = (actor, enemy) if player == 1 else (enemy, actor)
    update = view.update

    def tagged(snap):
        # The ordinary pair helper installs neutral camera records. The
        # hidden DHC clips carry CameraIgnore and must retain their real
        # authored category vectors while the camera selects its focus.
        for address, point in zip(view.bodies, pair, strict=True):
            view.put(address + 0x2ec, "I", point.tables.prepare(point.current))
            view.put(address + 0x3a4, "i", stunts._read(point.native, point.actor + 0x3a4, "i"))
        return update(snap)

    view.update = tagged
    try:
        view.pair(*pair, False)
    finally:
        view.update = update
    left, right, *_ = view.get(view.base + 0x23c, "4f")
    actor.set(0xf, left)
    actor.set(0x10, right)
    return [left, right]


def cases(character="parasoul"):
    for opponent in (character, "filia"):
        for player in (1, 2):
            for right in (True, False):
                for slot, chord in ((1, MP | MK), (2, HP | HK)):
                    for meter in (99, 100, 500):
                        keys = [B] * 20 + [F | chord] + [0] * 59
                        enemy = [0] * 4 + [LP] + [0] * 75
                        if not right:
                            keys, enemy = ([mirror(m) for m in keys], [mirror(m) for m in enemy])
                        yield dict(id=f"{character}.vs-{opponent}.p{player}.live-stunt-{slot}"
                                   f".{meter}.{'r' if right else 'l'}", character=character,
                                   opponent=opponent, player=player, right=right, slot=slot,
                                   action="stunt", meter=meter, keys=keys, enemy=enemy,
                                   ordinals=list(stunts.ORDINALS[character]))


def host(binary, data, trials, restore=False, visible=False, *, regular=False):
    requests = []
    for c in trials:
        values = [c["id"], c["character"], c["opponent"], c["player"]-1, int(c["right"]),
                  c["meter"], len(c["keys"])]
        values.extend(v for pair in zip(c["keys"], c["enemy"], strict=True) for v in pair)
        requests.append(" ".join(map(str, values)))
    mode = "--roster-live-stunts" + ("-visible" if visible else "") + ("-restore" if restore else "")
    if regular:
        if not visible:
            raise ValueError("The live team observer requires visible fields")
        mode = "--roster-live-team-visible" + ("-restore" if restore else "")
    output = {c["id"]: [] for c in trials}
    bounds = {}
    for line in command(binary, data, mode, requests):
        ident, *tokens = line.split()
        if tokens[0] == "failed":
            raise ValueError(line)
        marker = tokens.index("live")
        body, live = tokens[:marker], tokens[marker+1:]
        live_fields = (*LIVE, "point_move", "point_pose") if visible else LIVE
        if regular:
            live_fields = (*live_fields, "team_action")
        if len(body) not in (4, 11, 13) or len(live) != len(live_fields):
            raise ValueError(line)
        if len(body) == 13:
            bounds.setdefault(ident, {})[int(body[0])] = list(map(float, body[11:]))
        values = list(map(float, body[:11]))
        if len(values) == 4:
            values += [-1, 0, 0, 0, 0, 0, 0]
        row = dict(zip(FIELDS, values, strict=True), **dict(zip(live_fields, map(float, live), strict=True)))
        row["guarding"] = int(row["blockstun"] > 0)
        if row["tick"] != len(output[ident]):
            raise ValueError("Noncontiguous live trace: " + ident)
        output[ident].append(row)
    if any(not r for r in output.values()):
        raise ValueError("Missing live Stunt Double trace")
    for ident, values in list(bounds.items()):
        handoff = next(int(row["tick"]) for row in output[ident] if row["active"])
        launch = handoff + 4
        if launch not in values:
            raise ValueError("Missing declared live launch environment: " + ident)
        bounds[ident] = {str(launch): values[launch]}
    return output, bounds


def original(oracle, c, edges=None, *, team_stage=None):
    """Run live point contacts, then the original reserve and stage handoff."""
    scene, n = oracle.collision, oracle.native
    name, player = c["character"], c["player"]
    table = oracle.table(name)
    ids = {m["name"]: m["index"] for m in table.moves}
    table.supported = set(table.supported) | {v for k, v in ids.items() if k.startswith(
        ("AlphaCounter", "DHC", "Possibly_Called", "Offscreen_", "Assist_Called"))}
    point_case = dict(character=name, opponent=c["opponent"], player=player,
                      facing_right=c["right"] if player == 1 else not c["right"], gap=95,
                      meter=[c["meter"] if side == player-1 else 500 for side in (0, 1)],
                      x=(1500 if c["right"] else 2250) +
                        (0 if player == 1 else 95 if c["right"] else -95),
                      frames=[[a, b] if player == 1 else [b, a]
                              for a, b in zip(c["keys"], c["enemy"], strict=True)])
    pair = []
    create = scene.participants

    candidates = []
    rows, selected, path = [], [], []
    handoff, switch_path = None, []
    launch = {}
    active = pending = 0
    actor = None
    tick = 0
    decision = {}

    def participants(*args):
        result = create(*args)
        pair[:] = result
        point, enemy = pair[player-1], pair[2-player]
        for slot in (1, 2):
            native = copy(n)
            native.entity += 0x20000 + (slot-1)*0x40000
            reserve = stunts._Stunt(native, table, c["right"], point.x, 95, 500)
            reserve.configure(slot, False, ids["Offscreen_Idle_Loop"], player)
            reserve.point = point.actor
            n.put(reserve.actor + 0x2000 + 0x2d8, "I", point.actor)
            n.put(reserve.actor + 0x2000 + 0x64, "f", 3-player)
            n.put(reserve.actor + 0x2d8, "I", enemy.actor)
            # The stage samples one team history. A reserve's accepted
            # command must consume that same history before the point.
            reserve.inputs, reserve.samples = point.inputs, point.samples
            n.put(reserve.actor + 0x3b4, "4I", point.inputs, point.inputs + len(point.samples),
                  point.inputs + len(point.samples), 63)
            candidates.append(reserve)
        begin, sample = point.begin, point.sample
        if team_stage is not None:
            point.set(0x1c, 1)
            point.set(0x22, 1)

        def before_point():
            nonlocal pending, actor
            point.set(0x1a, 0)
            if team_stage is None:
                point.set(0x1c, 1)
                point.set(0x22, 1)
            # 0058A190 builds the actor order as reserve2, reserve1,
            # point when bit2 at +366 is clear. Keep the unsupported
            # alternate order explicit rather than guessing its phase.
            if n.cpu.mem_read(point.actor + 0x366, 1)[0] & 2:
                raise UnsupportedTransition("point-first live team ordering")
            sample(c["keys"][tick])
            latch = 0
            for reserve in reversed(candidates) if not pending else (actor,):
                reserve.viewport = point.viewport
                reserve.path.clear()
                # 0058C0F1/0058C108 propagate slot95 between members of
                # one team. An accepted reserve command therefore denies
                # the point's competing buffered TagOut on this update.
                reserve.set(0x95, latch)
                reserve.begin()
                reserve.advance(None)
                latch = reserve.slot(0x95)
                stage_meter(n, reserve.actor)
                if not pending and reserve.current == ids["AlphaCounter"]:
                    pending = reserve.slot_number
                    actor = reserve
                    selected.append([tick, pending])
                    ordinal = c["ordinals"][pending-1]
                    definition = stunts._read(n, actor.actor + 0x330, "I")
                    n.put(definition + 0x300, "I", table.prepare(ids["Assist_Called_DoAction"]))
                    n.put(definition + 0x37c, "i", ordinal)
                    actor.set(0x97, 0)
                    if not hasattr(oracle, "reserve_decks"):
                        oracle.reserve_decks = {}
                        n.cpu.mem_map(children.BASE, children.entities.STRIDE * 2 * children.LIMIT)
                    actor.spawn_objects = children._Objects(scene, tuple(pair), player-1,
                                                             oracle.reserve_decks, {"seeded"})
            point.set(0x95, latch)
            if c.get("selection_only") and tick == c["when"]:
                decision.update(tick=tick, selected=selected.copy(),
                                stun=point.slot(0x35), stop=point.slot(0x34),
                                meter=stage_meter(n, point.actor, observe=True),
                                point_move=point.current, point_pose=point.pose,
                                reserves=[[r.slot_number, r.current] for r in candidates])
                raise _SelectionComplete
            begin()

        point.begin = before_point
        point.sample = lambda _mask: None
        return result

    tick_stun = scene.tick_stun

    def settle(point):
        tick_stun(point)
        stage_meter(n, point.actor)

    scene.participants, scene.tick_stun = participants, settle
    playback = iter(oracle.run_case(point_case))
    try:
        for tick, mask in enumerate(c["keys"]):
            if not active:
                observed = next(playback)
                point, enemy = pair[player-1], pair[2-player]
                if team_stage is None:
                    stage_positions(n, point, candidates)
                else:
                    team_stage(n, point, candidates, player)
                blocks = observed["p2_blocked" if player == 1 else "blocked"]
            else:
                view = update_viewport(actor, enemy, player)
                enemy.advance(c["enemy"][tick])
                if edges is not None and tick in edges:
                    actor.set(0xf, edges[tick][0])
                    actor.set(0x10, edges[tick][1])
                    view = edges[tick]
                if tick == handoff + 4:
                    launch[str(tick)] = view
                actor.path.clear()
                actor.advance(mask)
                stage_meter(n, actor.actor)
            if pending and actor.slot(0x93):
                if active or actor.slot(0x93) != pending:
                    raise UnsupportedTransition("unexpected live reserve switch")
                active = stunts._switch(actor, enemy, player)
                handoff, switch_path = tick, actor.path.copy()
            body = actor if active else point
            row = dict(tick=tick, slot=pending, active=active,
                       meter=stage_meter(n, body.actor, observe=True),
                       move=-1, pose=0, x=0, y=0, vx=0, vy=0, facing=0,
                       blockstun=body.slot(0x35), stop=body.slot(0x34),
                       raw_meter=body.slot(0x42),
                       point_move=body.current, point_pose=body.pose,
                       guarding=int(body.move["name"].startswith(("s.BlockStun", "c.BlockStun", "j.BlockStun"))),
                       life=body.slot(0x40), blocks=blocks)
            if active:
                row.update(move=actor.current, pose=actor.pose, x=actor.x, y=actor.y,
                           vx=actor.slot(0x9e), vy=actor.slot(0x9f), facing=int(actor.right))
            rows.append(row)
            if active and ids["DHC_EndBranch"] in actor.path:
                path = actor.path.copy()
                break
            if active and (actor.spawn_objects.live or actor.eligible() or enemy.eligible()):
                raise UnsupportedTransition("interactive actor before live assist startup")
        return dict(frames=rows, selected=selected, branch=path, handoff=handoff,
                    switch_path=switch_path, launch=launch)
    except _SelectionComplete:
        return dict(frames=rows, decision=decision)
    finally:
        playback.close()
        scene.participants = create
        scene.tick_stun = tick_stun


def outcome(c, native):
    rows = native["frames"]
    if not any(row["blocks"] == 1 and row["blockstun"] > 0 for row in rows[:20]):
        return "The actual jab did not earn blockstun before the command"
    if rows[20]["stop"] != 0:
        return "The command did not occur after hitstop"
    if c["meter"] < 100:
        if native["selected"] or any(row["active"] or row["slot"] for row in rows):
            return "The below-meter command selected a reserve"
    elif (native["selected"] != [[20, c["slot"]]] or not native["branch"]
          or rows[-1]["active"] != c["slot"]):
        return "The intended live guard switch did not reach its assist action"


def dependencies(args, dump):
    sources = roster_team.hashes(args, dump)
    for module in (__file__, stunts.__file__, stunts.reserve.__file__, stunts.recovery.__file__,
                   children.__file__):
        path = Path(module)
        sources[path.name] = runner.filia.digest(path)
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--character", choices=CHARACTERS, default="parasoul")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--visible", action="store_true", help="Require the separate visible-actor observer protocol")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    roster_native.install()
    trials = list(cases(args.character))[:args.limit]
    binary, dump = (args.build / f for f in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    digest = runner.filia.digest(binary)
    hashes = dependencies(args, dump)
    actual, bounds = host(binary, args.data, trials, visible=args.visible)
    restored, reverse_bounds = host(binary, args.data, list(reversed(trials)), True, visible=args.visible)
    if bounds != reverse_bounds:
        raise ValueError("Restoration changed declared launch environment")
    oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
    results = []
    reference_key = runner.key(dict(dependencies=hashes, inputs=trials))
    reference = args.out / ".reference" / reference_key
    reference.mkdir(parents=True, exist_ok=True)
    for c in trials:
        bank = reference / (runner.key(c) + ".json")
        if bank.is_file() and not args.fresh:
            native = json.loads(bank.read_bytes())
        else:
            native = original(oracle, c)
            runner.save(bank, runner.encode(native))
        expected, observed = native["frames"], actual[c["id"]]
        diff = first_difference(expected, observed, args.visible)
        if native["launch"] != bounds.get(c["id"], {}):
            diff = diff or dict(launch=[native["launch"], bounds.get(c["id"], {})])
        if observed != restored[c["id"]]:
            diff = dict(rollback=True, first=diff)
        missed = outcome(c, native)
        result = dict(id=c["id"], status="different" if diff else "unreached" if missed else "matched",
                      outcome_error=missed, checked=min(len(expected), len(observed)),
                      first=diff, selected=native["selected"], branch=native["branch"],
                      handoff=native["handoff"], switch_path=native["switch_path"],
                      launch=native["launch"],
                      reference_file=bank.relative_to(args.out).as_posix(),
                      reference_sha256=runner.filia.digest(bank),
                      original=expected, host=observed)
        results.append(result)
        print(c["id"], result["status"], diff or "", flush=True)
    if digest != runner.filia.digest(binary) or hashes != dependencies(args, dump):
        raise RuntimeError("Live Stunt Double dependencies changed during the comparison")
    report = dict(character=args.character, fixture="live blockstun Stunt Double", cases=len(trials),
                  simulator_sha256=digest, inputs_sha256=runner.key(trials),
                  reference_hashes=hashes, full_panel=len(trials) == 48,
                  reference_key=reference_key, launch_source="original camera", host_launch=bounds,
                  restore_checked=True, order_checked=True,
                  protocol="live-stunts-v2" if args.visible else "live-stunts-v1",
                  comparison_fields=list(VISIBLE if args.visible else OBSERVED),
                  diagnostic_fields=["blockstun", "raw_meter"],
                  counts=Counter(r["status"] for r in results),
                  checked=sum(r["checked"] for r in results), results=results)
    runner.save(args.out / "inputs.jsonl", b"".join(runner.encode(c)+b"\n" for c in trials))
    runner.save(args.out / "host.json", runner.encode(actual))
    runner.save(args.out / "restored.json", runner.encode(restored))
    report["host_sha256"] = runner.filia.digest(args.out / "host.json")
    report["restored_sha256"] = runner.filia.digest(args.out / "restored.json")
    runner.save(args.out / "report.json", runner.encode(report))
    print(report["counts"], report["checked"], "ticks")
    return int(any(r["status"] != "matched" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
