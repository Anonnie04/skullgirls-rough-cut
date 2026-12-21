# Ms. Fortune Headsplosion and the missing persistent head

The [W39 head setup](roster-head-setup.md) resolves the 16 accepted-meter cases. The following notes document why the earlier experiment alone could not establish parity.

At the time of that experiment, the 16 cases were unresolved. The paired fixture skips the persistent head during setup. An experimental run that supplies it reaches the end of the super, but its handoff occurs 19 ticks earlier than the host's. The experiment does not establish the retail schedule. It changes earlier reference observations and is unsuitable for a prefix-preserving extension.

## Frozen comparisons

The cases are `headsplosion.super` at 500 meter and `headsplosion-min.meter` at 300, each with both facings and both player assignments against Ms. Fortune or Filia. The eight 299-meter rejection controls are separate. Ticks and records here are zero-based.

The comparison reads the compressed original traces for all 16 cases from `build/.roster-reference/<reference_bank>/<key(case)>.z`, using the inputs and per-case bank from `build/roster-full24/msfortune` and `build/roster-full29/msfortune`. Each W24 trace has 57 rows before the child 45 stop in move 209. Every decoded row matches its W29 counterpart. Each W29 trace has 317 rows. The original fixture reaches 211 and still reports it at tick 316. The host enters 212 at tick 100, the first mismatch in every case. Its observed move sequence continues through 213 and 431.

W29 used `filia-trace.exe` SHA-256 `ea6ca946b6fe7b6e2eb2b4b6131b98e2185e1806cbfbb982f0dba976afa03246`. For `msfortune.vs-filia.p1.headsplosion.super.r`, the W24 and W29 bank identifiers begin with `a030df77deb6` and `f78baf1e91ba`.

## What setup omits

`scripts/roster_reference.py` starts `_RosterPoint` at Stand 21 and dispatches the bit-10 setup latch. The installed `CreateHead` move 20 also emits child 0 at offset (0, 0) with attachment slot `0x39 = 1`. The ordinary paired scene has no such actor. In the P1 right-facing Filia replay the manager instead recorded children 45, 45, 46, 46, 48, 47 and descendants 49, 49, 50, 50, 52, 51 by tick 110.

The head's move 59, `Headsplosion_Float_Loop`, records 2–4 subtract 10 from `0xAE` and clamp at −225. At that threshold with owner slots `0x1B` and `0x48` nonzero, the variant sets owner bit 23 and copies its coordinates to owner slots `0xA8` and `0xA9`. That signal allows 211 to exit. In the earlier host actor diagnostic (`build/agent-character/p9/target-d5.log`) child 0 stays in Attached through tick 76. It reaches 59 record 2 on tick 77 and is at (1500, 225) on tick 99. These child observations come from the diagnostic build. The frozen W29 comparison records point state.

## Isolated alternate probe

I used `msfortune.vs-filia.p1.headsplosion.super.r` from the W29 inputs, gap 780, meter [500, 500]. After four neutral ticks P1 sends masks 4, 5, 49 and then remains idle. P2 stays neutral. The probe used the installed executable, `runtime/data02`, `output/native-compare-deps` and `build/roster-w29/skullgirls-foit-dump.exe` (SHA-256 `f56f9c76e99bc5588793ccb2d3a1c4239a3e8589ee75f270210a83d2460d266d`).

To repeat in an isolated Python process, put `scripts` on the import path, load `compare-roster` with `importlib`, and call `init_oracle(exe, dump, data, modules, fast=False)` with absolute paths. With `o` bound to that module's `oracle`, install this in-memory wrapper after initialization and iterate `o.run_case(case)` directly without writing the reference cache.

```python
participants = o.collision.participants

def with_head(*args):
    pair = participants(*args)
    for manager in o.spawn_scene:
        if manager.name != "msfortune":
            continue
        move = manager.owner.fighter["moves"][20]
        spawn, = (s for frame in move["frames"]
                  for part in [frame, *frame["variants"]]
                  for s in part["spawns"] if s["child"] == 0)
        manager.spawn(manager.owner, spawn)
    return pair

o.collision.participants = with_head
```

This injects the installed emitter after the setup latch and before tick 0. It does not simulate retail character creation, pre-Stand time, or head suppression during the super. The counted run agreed with W29 through tick 80. A second run with the fast backend reproduced the changed handoff and continued to the next unsupported spawn.

| Tick | Experimental observation |
| --- | --- |
| 57 | Owner 210, slot `0xB0 = 6`, child still Attached. |
| 58 | Child 59 record 2, `0xAE = −10`. |
| 76 | Owner 210, child `0xAE = −190`. |
| 77 | Owner 211, child `0xAE = −200`. |
| 80 | Child `0xAE = −225`. |
| 81 | Owner enters 212. W29 still has 211 and 95 ticks left. |
| 145 | The scene stops on child 43 from owner move 213. |

In another fast process I extended `roster_spawn_scene.ROOTS["msfortune"]` by `(43, 44)` in memory. Only 43 appeared. The run reached tick 316 in Stand 21, with P2 still at 15,500 life. This was a single exploratory replay. Child 43 has a hit descriptor and its contact behavior remains unverified.

## Next checks

First establish the retail head's initial timeline, input binding, flash suppression and transition sampling relative to the point. In particular, move 210 record 1 saves owner bit 20 into `0xAB`, clears the bit and conditionally restores it. The experimental owner alternated `0xAB` between 1 and 0 from tick 57. The head tests owner and local bit 20 plus `0xB0` on detach. Compare the repeat behavior of `_Trial.animate` and `MsFortunePlayback::animate` against a full original scene before attributing the 19-tick offset. Then verify child 43 and the exit from 213.

Setup runs for every Ms. Fortune point. A general correction would require auditing all 1,056 W29 scenarios, including both heads in the 532 mirrors and one head in the 524 Filia pairings. The experiment already changes the recorded W29 prefix at tick 81. No frozen traces, scripts or gameplay were changed for this probe.
