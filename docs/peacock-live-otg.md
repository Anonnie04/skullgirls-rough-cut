# Peacock knockdown and OTG from neutral

The [live-contact comparison](../scripts/peacock_live_otg.py) matches all **40 complete inputs over 12,000 ticks** on W57 trace `887b0298`. Twenty inputs confirm an earned OTG hit, including eight contacts while the victim is lying on the floor. Sixteen other inputs are successful sweep-only or ordinary standing-hit controls. The remaining four miss their intended follow-up against Filia and receive no OTG credit. All compared frames, reversed-order playback and restored execution agree.

Each input starts with both fighters in Stand and four neutral ticks. No reaction, contact permission, recovery source or knockdown flag is supplied. Peacock presses down plus HK on tick four for the knockdown inputs. Quarter-circle-forward plus HP or LK then selects Bang or George through the installed command links. Opponents are Peacock and Filia, with both player slots and both physical directions. Every stream lasts 300 ticks and ends with both fighters back in Stand.

| Family | Inputs | Original observations |
| --- | ---: | --- |
| Sweep only | 8 | c.HK hits on 21 for 1,100 damage and enters Hit_Tripped. No projectile follows. |
| Bang against standing | 8 | The quarter-circle starts on 60. Bang hits on 80 for 350 damage and enters the ordinary standing-hit response. No OTG response occurs. |
| Bang during floor bounce | 8 | The quarter-circle starts on 50. Bang hits on 70 while the victim is at Y 42.5 in OnFloor_Front_Bounce_Loop. The original enters OTG_Hit_Front_Start. Final life is 14,050. |
| Later Bang | 8 | Starting the quarter-circle on 60 hits the Peacock mirror on 80 while lying at Y 0. All four mirror assignments enter OTG_Hit_Front_Start. The four Filia assignments miss the follow-up and finish at 14,400 life. |
| George after sweep | 8 | Starting the quarter-circle on 49 hits the mirror on 61 during its floor bounce at Y 11. Against Filia it hits on 81 during OnFloor_Front_LieThere_Loop at Y 0. All eight enter OTG_Hit_Front_Start and finish at 13,850 life. |

The [read-only observer](../scripts/roster_live_contacts.py) wraps the existing original contact routine. Before each actual hit it reads the live move pointer at actor `+2EC`, resolves that original definition and verifies it matches the observed point. It records the victim's installed categories, height and support, then records the native response after the original collision and reaction routines execute. Positive OTG controls require both Knockdown and DownFront categories, a real Bang child 22 or George child 28 contact and the actual OTG start response. A second ordinary hit cannot satisfy the assertion.

The C++ runner performs its normal saved-state replay on tick 100, advances six divergent prediction ticks and restores the full match. This occurs during the live OTG or subsequent knockdown for the positive trials. Every later observation and serialized simulation checksum agrees with uninterrupted playback. A separate reversed ordinary batch also reproduces the traces. All 12,000 original ticks remain part of the comparison, including final recovery; none is replaced by a seeded recovery fixture.

The report and the original contact banks are under `build/agent-peacock/live-otg57`. All four equal missed-follow-up notes remain explicit in `native_outcome.intentional_missed_followup`. They are behavioral agreement and supply no positive OTG evidence. The suite is separate from the frozen combat survey and overlaps the moves covered by earlier projectile and prepared recovery checks; their totals must not be added.

```powershell
python -B scripts/peacock_live_otg.py --build build/roster-w57 --out build/agent-peacock/live-otg-replay --cache build/agent-peacock/live-otg57/.reference
python -B -m unittest discover -s tests -p peacock_live_otg_test.py
```

The seven offline checks reject a missing earned knockdown, missing native categories, an ordinary second hit substituted for OTG, incomplete recovery and a stopped original execution. They also verify that the input matrix contains no prepared recovery state and that equal misses receive no OTG credit. Use `--native-only` for an original-only measurement; it does not certify host parity. A full comparison reruns the host and returns nonzero on any difference or failed original control.

This milestone verifies legal entry into the measured knockdown and OTG paths. Live assist arrival, departures and interruption, earned burst opportunities, further command windows and asymmetric interactions remain separate work. The observer measures gameplay and native contact conditions; rendered pixels, child presentation details and audio are not certified by these point traces. No runtime repair was required for this panel, and Peacock's wider first pass remains open.
