# Fukua shadow and tag continuity

Full Fukua acceptance remains **open**. This pilot establishes an original-side owner/child control for the next team milestone; it has no host comparison yet.

The saved experiment is `build/agent-fukua-shadow/pilot.py`, with its original observations in `pilot.json` and exact inputs, dependency hashes and outcome assertions in `pilot-manifest.json`. It runs 598 ticks for P1 facing right, a Fukua/Filia team against Filia at a gap of 1,300. The initial controlled health is 15,500 and initial meter is 500. No shadow state or successful tag is prepared: down, down-back, back plus LK creates the held light shadow, and MP+MK requests both tags.

The x86 actor and child engines confirm these milestones:

- Root move 144 creates both child-10 instances. The sustained shadow remains in its authored slide startup while LK is held. Owner health is 15,251 immediately before the first tag at tick 67.
- The original stage consumes the real tag request at tick 67 and switches to Filia. The living shadow enters its cancellation animation on that tick. The same owner object remains alive offscreen; its health is 15,251 at tick 167.
- Fukua's tag-out emits six child-7 actors. Their original clocks and the shadow clocks all run until destruction. No child remains at tick 167.
- The return request switches back at tick 317. The owner eventually reaches Stand_Loop 22 with no remaining children and health 15,322.5 at tick 597. The intervening health increase must be classified separately from shadow refunds and ordinary offscreen recovery before assigning either mechanic credit.

The helper `team_native_handoff.regular_tag` executes the original stage role, meter and opponent-pointer handoff. The pilot retains all three original actor objects and executes child 10 and tag child 7 through `roster_spawn_scene`; it does not reconstruct stored owner health at a handoff.

The owner fixture exposes meter 502.5 after the special entry because it does not execute the stage meter cap. That value is diagnostic and supplies no meter parity evidence.

Pinned files:

| Item | SHA-256 |
| --- | --- |
| Pilot script | `4da3357115942255c419cb5c27723d664c4711dca097b8a16669b7b6e9eecfbd` |
| Original report | `d6b63de8db9a2c4d3f5fad7094f26c839f760a17eafbc815d6a8e815f41e1e4f` |
| Exact input list | `da41220e992c395ed8a2b2be28937b616b3e21ace3676e327617496e84b062cf` |
| Manifest | `de2a1120d2e35a9a1e8bc5627b05b598ebcdaa10be4e552d549c4505f2441bba` |

The exporter remains the pinned W57 `skullgirls-foit-dump.exe`; the installation is read-only. Reproduction writes only these separate pilot outputs:

```powershell
python -B build/agent-fukua-shadow/pilot.py
```

Next, promote the pilot into a character-scoped driver with the full 24 strength/opponent/slot/facing assignments. Add independent original validation and a standalone legal-input host observer using a private copy of the fixed source manifest. Compare ordinary and restored owner health, child cancellation/expiry and recovered tag-back milestones. Full assist entry/contact/interruption/departure, legal shadow hits and captures, refund versus red-health recovery, other partners, and presentation remain separate requirements.
