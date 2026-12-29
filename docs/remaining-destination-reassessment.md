# Remaining destination pseudocode check

All 80 current unverified destinations have original-derived move pseudocode. All 80 files match the hashes recorded in the original audit. Their metadata references 17 shared original function bodies, all present. This is not a complete transitive engine dependency graph.

The inventory contains 4,397 incoming link occurrences using 344 distinct conditions within characters. These are state dependencies to trace, not 4,397 independent moves to implement.

The earlier blocker text is historical. It repeats a generic missing-positive-trace statement for all 80 and includes some integration gaps already fixed. It must not be treated as an up-to-date implementation specification.

The latest full build passed; CTest passed 138 of 163 tests, with 25 failures. Compared with the previous completed run, intro-moves now passes, while peacock-moves and eliza-moves newly fail. The causes have not yet been isolated.

Next investigation should work backward from each incoming predicate to its original state writers, group common owner/capture/team scheduling dependencies, and distinguish host bugs from original-reference fixture limitations. Prepared-state comparisons can isolate behavior, but do not establish legal-input reachability.

| Character | Destination | Pseudocode | Incoming links |
| --- | ---: | --- | ---: |
| parasoul | 66 | [DoubleJump_Start](../build/destination-audit/explained/parasoul/0066.md) | 42 |
| parasoul | 155 | [NewChain_j.MK](../build/destination-audit/explained/parasoul/0155.md) | 3 |
| parasoul | 158 | [NewChain_j.HK](../build/destination-audit/explained/parasoul/0158.md) | 3 |
| parasoul | 206 | [j.TearToss_RapidFire2_L](../build/destination-audit/explained/parasoul/0206.md) | 1 |
| parasoul | 207 | [j.TearToss_RapidFire2_M](../build/destination-audit/explained/parasoul/0207.md) | 1 |
| parasoul | 208 | [j.TearToss_RapidFire2_H](../build/destination-audit/explained/parasoul/0208.md) | 1 |
| parasoul | 228 | [s.KaraSnapOut_A2](../build/destination-audit/explained/parasoul/0228.md) | 16 |
| umbrella | 60 | [s.BubbleJump_Start](../build/destination-audit/explained/umbrella/0060.md) | 51 |
| umbrella | 156 | [j.WK_Kick_A](../build/destination-audit/explained/umbrella/0156.md) | 2 |
| umbrella | 157 | [j.WK_Kick_B](../build/destination-audit/explained/umbrella/0157.md) | 1 |
| umbrella | 158 | [j.WK_Kick_C](../build/destination-audit/explained/umbrella/0158.md) | 1 |
| umbrella | 159 | [j.WK_Kick_D](../build/destination-audit/explained/umbrella/0159.md) | 1 |
| umbrella | 166 | [j.MK_Float_End](../build/destination-audit/explained/umbrella/0166.md) | 1 |
| umbrella | 254 | [s.Taunt_Kara](../build/destination-audit/explained/umbrella/0254.md) | 588 |
| umbrella | 259 | [s.KaraSnapOut_A1](../build/destination-audit/explained/umbrella/0259.md) | 8 |
| umbrella | 513 | [TagIn_Normal_Attack](../build/destination-audit/explained/umbrella/0513.md) | 2 |
| cerebella | 225 | [SuperThrow_DPCancel](../build/destination-audit/explained/cerebella/0225.md) | 2 |
| msfortune | 158 | [s.HeadBowlOrRecall_Rekka](../build/destination-audit/explained/msfortune/0158.md) | 18 |
| msfortune | 159 | [s.HeadRecall_BetweenDowns](../build/destination-audit/explained/msfortune/0159.md) | 320 |
| msfortune | 162 | [HeadRecall_Cancel](../build/destination-audit/explained/msfortune/0162.md) | 2 |
| msfortune | 188 | [Rekka3Fast](../build/destination-audit/explained/msfortune/0188.md) | 6 |
| msfortune | 191 | [s.RekkaSlide_Standalone_HCT](../build/destination-audit/explained/msfortune/0191.md) | 160 |
| msfortune | 192 | [s.RekkaSlide_Standalone](../build/destination-audit/explained/msfortune/0192.md) | 160 |
| msfortune | 195 | [s.RekkaAxeKick_Standalone](../build/destination-audit/explained/msfortune/0195.md) | 160 |
| painwheel | 68 | [DoubleJump_Start](../build/destination-audit/explained/painwheel/0068.md) | 40 |
| painwheel | 204 | [j.FlyCancel_Limited](../build/destination-audit/explained/painwheel/0204.md) | 28 |
| painwheel | 207 | [j.ReFly](../build/destination-audit/explained/painwheel/0207.md) | 2 |
| painwheel | 209 | [Fly_End_Manual_Lenient_From_Attack](../build/destination-audit/explained/painwheel/0209.md) | 12 |
| painwheel | 233 | [s.HSF](../build/destination-audit/explained/painwheel/0233.md) | 234 |
| painwheel | 535 | [DHC4](../build/destination-audit/explained/painwheel/0535.md) | 4 |
| squigly | 267 | [j.Divekick_L_FromAirThrow](../build/destination-audit/explained/squigly/0267.md) | 3 |
| squigly | 268 | [j.Divekick_M_FromAirThrow](../build/destination-audit/explained/squigly/0268.md) | 3 |
| squigly | 269 | [j.Divekick_H_FromAirThrow](../build/destination-audit/explained/squigly/0269.md) | 3 |
| bigband | 241 | [s.KaraSnapOut_A1](../build/destination-audit/explained/bigband/0241.md) | 64 |
| bigband | 243 | [s.KaraSnapOut_A2](../build/destination-audit/explained/bigband/0243.md) | 64 |
| bigband | 408 | [s.PreBlock](../build/destination-audit/explained/bigband/0408.md) | 63 |
| bigband | 413 | [c.PreBlock](../build/destination-audit/explained/bigband/0413.md) | 63 |
| bigband | 414 | [c.BlockIdle](../build/destination-audit/explained/bigband/0414.md) | 1 |
| bigband | 417 | [j.PreBlock](../build/destination-audit/explained/bigband/0417.md) | 72 |
| eliza | 69 | [DoubleJump_Start](../build/destination-audit/explained/eliza/0069.md) | 39 |
| eliza | 139 | [c.MP_2nd](../build/destination-audit/explained/eliza/0139.md) | 2 |
| eliza | 228 | [j.Sek_Axe](../build/destination-audit/explained/eliza/0228.md) | 64 |
| eliza | 241 | [s.Sek_SuperLunge_Start_As_Sek_Chained](../build/destination-audit/explained/eliza/0241.md) | 22 |
| eliza | 242 | [s.Sek_SuperLunge_Start_As_Sek](../build/destination-audit/explained/eliza/0242.md) | 92 |
| eliza | 264 | [Sekh_TurnCrouching](../build/destination-audit/explained/eliza/0264.md) | 2 |
| eliza | 286 | [Sekh_Jump_Start_Dash](../build/destination-audit/explained/eliza/0286.md) | 1 |
| beowulf | 69 | [DoubleJump_Start](../build/destination-audit/explained/beowulf/0069.md) | 351 |
| beowulf | 190 | [s.Chair_Recall_Catch](../build/destination-audit/explained/beowulf/0190.md) | 1 |
| beowulf | 232 | [Snapback_StaySeated](../build/destination-audit/explained/beowulf/0232.md) | 1 |
| beowulf | 233 | [Snapback_StaySeated_End](../build/destination-audit/explained/beowulf/0233.md) | 2 |
| beowulf | 254 | [s.Lv3_Grab](../build/destination-audit/explained/beowulf/0254.md) | 875 |
| beowulf | 282 | [GrabMode_Double_Headbutt](../build/destination-audit/explained/beowulf/0282.md) | 14 |
| beowulf | 285 | [GrabMode_Snapback_A1](../build/destination-audit/explained/beowulf/0285.md) | 84 |
| beowulf | 286 | [GrabMode_KaraSnapback_A1](../build/destination-audit/explained/beowulf/0286.md) | 36 |
| beowulf | 287 | [GrabMode_Snapback_A2](../build/destination-audit/explained/beowulf/0287.md) | 84 |
| beowulf | 288 | [GrabMode_KaraSnapback_A2](../build/destination-audit/explained/beowulf/0288.md) | 36 |
| beowulf | 290 | [GrabMode_Cossack](../build/destination-audit/explained/beowulf/0290.md) | 42 |
| beowulf | 291 | [GrabMode_EX_Cossack](../build/destination-audit/explained/beowulf/0291.md) | 42 |
| beowulf | 312 | [GrabMode_EX_FishermanSlam_F](../build/destination-audit/explained/beowulf/0312.md) | 42 |
| beowulf | 334 | [GrabMode_EX_GringoKilla_Air](../build/destination-audit/explained/beowulf/0334.md) | 84 |
| robofortune | 98 | [AirDash_Strict](../build/destination-audit/explained/robofortune/0098.md) | 6 |
| robofortune | 116 | [s.HK_HomingJump_Start_SJ](../build/destination-audit/explained/robofortune/0116.md) | 1 |
| robofortune | 130 | [j.WP_From_HJ](../build/destination-audit/explained/robofortune/0130.md) | 1 |
| robofortune | 132 | [j.WK_From_HJ](../build/destination-audit/explained/robofortune/0132.md) | 1 |
| robofortune | 134 | [j.MP_From_HJ](../build/destination-audit/explained/robofortune/0134.md) | 1 |
| robofortune | 136 | [j.MK_From_HJ](../build/destination-audit/explained/robofortune/0136.md) | 1 |
| robofortune | 138 | [j.HP_From_HJ](../build/destination-audit/explained/robofortune/0138.md) | 1 |
| robofortune | 140 | [j.HK_From_HJ](../build/destination-audit/explained/robofortune/0140.md) | 1 |
| annie | 68 | [DoubleJump_Start](../build/destination-audit/explained/annie/0068.md) | 39 |
| annie | 130 | [s.HP_2nd_ForceNewChain](../build/destination-audit/explained/annie/0130.md) | 2 |
| blackdahlia | 163 | [s.Counter_H](../build/destination-audit/explained/blackdahlia/0163.md) | 162 |
| blackdahlia | 212 | [s.CommandJump](../build/destination-audit/explained/blackdahlia/0212.md) | 24 |
| blackdahlia | 235 | [Detonate_Detonate](../build/destination-audit/explained/blackdahlia/0235.md) | 2 |
| blackdahlia | 241 | [s.BellRing_Kara](../build/destination-audit/explained/blackdahlia/0241.md) | 6 |
| marie | 194 | [SuperGrab_Success_Forward](../build/destination-audit/explained/marie/0194.md) | 6 |
| marie | 198 | [SuperGrab_Success_Backward](../build/destination-audit/explained/marie/0198.md) | 6 |
| marie | 201 | [SuperGrab_Success_Upward](../build/destination-audit/explained/marie/0201.md) | 6 |
| marie | 203 | [SuperGrab_Success_Downward](../build/destination-audit/explained/marie/0203.md) | 6 |
| marie | 218 | [s.Taunt_TurnaroundVersion_End](../build/destination-audit/explained/marie/0218.md) | 1 |
| marie | 473 | [TagIn_Dismount](../build/destination-audit/explained/marie/0473.md) | 2 |
