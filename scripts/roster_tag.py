"""Compare the 34 outgoing tag ticks used by Filia on each mirror and slot."""

from copy import copy
from pathlib import Path

from filia_reference import _Viewport, UnsupportedTransition
from original_floor import AirRecords
from roster_team import Reserve, selectors
from roster_reserve_tools import command, parser, verify

WINDOW = 34


class _Outgoing(Reserve):
    def apply_frame(self, frame, *, variant=False):
        # Fukua's tag emits three copies of the intro actor. Only a
        # different initializer can take the Fall -> Landing branch
        # that writes back into the owner. Check the selected link
        # with the original predicate evaluator for each new actor.
        if self.tables.arguments[2] == "fukua" and self.move["name"] == "TagOut_Taunt":
            for request in frame["spawns"]:
                if request["child"] != 7 or any(e[4][0] not in (1, 32) for e in request["script"]):
                    raise UnsupportedTransition("unverified tag child")
                native = copy(self.native)
                native.entity += 0x60000
                deck = self.fighter["children"][7]
                child = AirRecords(native, deck, self.right, 0, self.x, self.y, 0, 0)
                child.dispatch(request["script"])
                start = deck["moves"][0]
                chosen = [edge["target"] for edge in start["transitions"] if child.matches(edge["condition"])]
                if chosen not in ([6], [8]):
                    raise UnsupportedTransition("unverified Fukua tag branch")
                move = deck["moves"][chosen[0]]
                records = list(move["frames"])
                if move["tick"]:
                    records.append(move["tick"]["frame"])
                if (move["transitions"] or move["successor"] != chosen[0] or any(deck["entity_scripts"])
                        or any(e[4][0] not in (1, 32) for e in move["script"])
                        or any(f["hit"] or f["spawns"] or any(e[4][0] not in (1, 32) for e in f["script"])
                               for row in records for f in (row, *row["variants"]))):
                    raise UnsupportedTransition("nonlocal Fukua tag child")
            frame = dict(frame, spawns=[])
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        super().apply_frame(frame, variant=variant)


def cases(binary, data, character):
    for c in selectors(character):
        if c["action"] == "tag":
            start = next(i for i, v in enumerate(c["keys"]) if v)
            yield dict(c, keys=c["keys"][:start+1] + [0] * (WINDOW - 1))


def measure(oracle, case, result):
    table = oracle.table(case["character"])
    idx = {m["name"]: m["index"] for m in table.moves}
    table.supported = set(table.supported) | {i for k, i in idx.items() if k.startswith("TagOut")}
    right, native = case["right"], oracle.native
    point = _Outgoing(native, table, right, 1500 if right else 2250, 780, 500)
    point.configure(0, False, table.stand, case["player"])
    target = copy(point)
    target.actor, target.x, target.right = point.actor + 0x2000, point.enemy_x, not right
    native.put(target.actor + 0x64, "f", 3 - case["player"])
    view = _Viewport(point)
    selection = None
    for tick, mask in enumerate(case["keys"]):
        pair = (point, target) if case["player"] == 1 else (target, point)
        view.pair(*pair, tick == 0)
        point.path.clear()
        point.advance(mask)
        if not selection:
            if point.current not in (idx["TagOut1_ForReal"], idx["TagOut2_ForReal"]):
                continue
            selection = point.command(tick, "tag")
            result["path"] = [table.moves[i]["name"] for i in point.path]
            if selection["slot"] != case["slot"] or case["branch"] not in result["path"]:
                result["unreached"] = "wrong tag slot or entry branch"
        result["frames"].append(dict(tick=tick, slot=selection["slot"], action=selection["action"],
                                     meter=selection["meter"], pose=point.pose, x=point.x))
    if len(result["frames"]) != WINDOW:
        result["unreached"] = "no timely tag startup"


def host(binary, data, trials, restore=False):
    lines = [" ".join(map(str, [c["id"], c["character"], c["player"] - 1, int(c["right"]),
                                 0, len(c["keys"]), *c["keys"]])) for c in trials]
    out = {}
    mode = "--roster-team-restore" if restore else "--roster-team"
    for case, row in zip(trials, command(binary, data, mode, lines), strict=True):
        ident, when, action, slot, meter, *samples = row.split()
        if ident != case["id"] or len(samples) % 2:
            raise ValueError(f"Malformed tag for {ident}")
        out[ident] = [dict(tick=int(when) + i//2, action=action, slot=int(slot),
                           meter=float(meter), pose=int(samples[i]), x=float(samples[i+1]))
                      for i in range(0, len(samples), 2)]
    return out


if __name__ == "__main__":
    cli = parser(__doc__, "roster-tag")
    cli.add_argument("--restore", action="store_true", help="Run reverse order across a restored save")
    args = cli.parse_args()
    raise SystemExit(verify(args, "outgoing tag startup", [Path(__file__)], cases, measure, host,
                            restore=args.restore))
