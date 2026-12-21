# Spawned-object regression audit

Compared `build/roster-spawns` (643de77a) with `build/roster-full31` (`b05a9b5a09c2cd068cfeaffdbabd6fdf78211c8d2518afb5393ea4703a7245a4`).

Full roster audit.
Checked 19,544 inputs and 3,047,496 measured ticks. Of 14,865 prior passes, 14,865 remained matched. Lost 0 passes and gained 1,312. Found 0 rollback differences.

The selection includes 2,872 original W24 child stops with 168,078 earlier ticks and 672,396 current ticks. Of the 1,332 Preview 9 differences, 1,092 became matches, 220 became unreached, 4 became unsupported and 16 remain different.

Evidence or regression findings on 0 cases. A cleared difference earns a match only when the original reached the intended outcome and required controls also passed.

## Selected roster

| Fighter | Inputs | Prior passes | Passes | Lost | Different | Unsupported | Unreached |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parasoul | 1,360 | 1,190 | 1,262 | 0 | 44 | 0 | 54 |
| peacock | 1,224 | 1,088 | 1,120 | 0 | 38 | 0 | 66 |
| umbrella | 1,144 | 748 | 860 | 0 | 170 | 10 | 104 |
| cerebella | 1,144 | 984 | 1,016 | 0 | 72 | 16 | 40 |
| msfortune | 1,056 | 886 | 886 | 0 | 138 | 0 | 32 |
| painwheel | 1,080 | 828 | 844 | 0 | 144 | 16 | 76 |
| valentine | 1,168 | 934 | 950 | 0 | 152 | 24 | 42 |
| double | 1,080 | 914 | 936 | 0 | 124 | 0 | 20 |
| squigly | 1,184 | 960 | 1,000 | 0 | 120 | 8 | 56 |
| bigband | 1,072 | 844 | 884 | 0 | 176 | 8 | 4 |
| fukua | 1,136 | 832 | 960 | 0 | 160 | 8 | 8 |
| eliza | 1,112 | 776 | 808 | 0 | 176 | 88 | 40 |
| beowulf | 1,040 | 660 | 752 | 0 | 236 | 16 | 36 |
| robofortune | 1,096 | 727 | 839 | 0 | 140 | 4 | 113 |
| annie | 1,312 | 804 | 1,004 | 0 | 192 | 0 | 116 |
| blackdahlia | 1,216 | 810 | 1,024 | 0 | 44 | 0 | 148 |
| marie | 1,120 | 880 | 1,032 | 0 | 64 | 0 | 24 |
| Total | 19,544 | 14,865 | 16,177 | 0 | 2,190 | 198 | 979 |

## W24 child stops

| Fighter | Inputs | Prior differences | Now matched from those | Still different from those | All matched | All different | Lost passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parasoul | 152 | 56 | 56 | 0 | 152 | 0 | 0 |
| peacock | 120 | 40 | 32 | 0 | 104 | 0 | 0 |
| umbrella | 192 | 136 | 104 | 0 | 152 | 0 | 0 |
| cerebella | 24 | 24 | 24 | 0 | 24 | 0 | 0 |
| msfortune | 16 | 16 | 0 | 16 | 0 | 16 | 0 |
| painwheel | 64 | 16 | 16 | 0 | 64 | 0 | 0 |
| valentine | 176 | 32 | 16 | 0 | 160 | 0 | 0 |
| double | 168 | 22 | 22 | 0 | 160 | 0 | 0 |
| squigly | 152 | 64 | 32 | 0 | 120 | 0 | 0 |
| bigband | 16 | 16 | 16 | 0 | 16 | 0 | 0 |
| fukua | 240 | 128 | 120 | 0 | 232 | 0 | 0 |
| eliza | 120 | 32 | 32 | 0 | 96 | 0 | 0 |
| beowulf | 144 | 32 | 28 | 0 | 140 | 0 | 0 |
| robofortune | 224 | 104 | 68 | 0 | 180 | 0 | 0 |
| annie | 248 | 208 | 176 | 0 | 216 | 0 | 0 |
| blackdahlia | 456 | 238 | 206 | 0 | 368 | 0 | 0 |
| marie | 360 | 168 | 144 | 0 | 336 | 0 | 0 |
| Total | 2,872 | 1,332 | 1,092 | 16 | 2,520 | 16 | 0 |

| Preview 9 | Current | Inputs |
| --- | --- | ---: |
| different | different | 16 |
| different | matched | 1,092 |
| different | unreached | 220 |
| different | unsupported | 4 |
| matched | matched | 1,420 |
| unreached | unreached | 104 |
| unsupported | matched | 8 |
| unsupported | unsupported | 8 |

### Corrected x86 tear contacts

Each listed Rapid L case preserved the full W24 prefix and Preview 9 ticks 0 through 186. The native tear-chain fixture changed the last 92 ticks. The corrected hit counts reached one at 176, two at 187 and three at 188. These are reference changes. The comparison grades above still use the full input and independent host result.

| Input | Rechecked native ticks | Result |
| --- | ---: | --- |
| `parasoul.vs-filia.p1.rapid-l.projectile.l` | 279 | Verified original suffix |
| `parasoul.vs-filia.p1.rapid-l.projectile.r` | 279 | Verified original suffix |
| `parasoul.vs-filia.p2.rapid-l.projectile.l` | 279 | Verified original suffix |
| `parasoul.vs-filia.p2.rapid-l.projectile.r` | 279 | Verified original suffix |
| `parasoul.vs-parasoul.p1.rapid-l.projectile.l` | 279 | Verified original suffix |
| `parasoul.vs-parasoul.p1.rapid-l.projectile.r` | 279 | Verified original suffix |
| `parasoul.vs-parasoul.p2.rapid-l.projectile.l` | 279 | Verified original suffix |
| `parasoul.vs-parasoul.p2.rapid-l.projectile.r` | 279 | Verified original suffix |

### Corrected x86 weight orientation

The immediate spawner supplies the facing direction for child 39. Its contact changes the mirror from tick 420 and the Filia matchup from 422. All earlier ticks, including the full W24 prefix, were identical. The old host discrepancy at 385 predates this correction.

| Input | First changed native tick | Changed ticks |
| --- | ---: | ---: |
| `peacock.vs-filia.p1.taunt-heavy-drop.projectile.l` | 422 | 209 |
| `peacock.vs-filia.p1.taunt-heavy-drop.projectile.r` | 422 | 209 |
| `peacock.vs-filia.p2.taunt-heavy-drop.projectile.l` | 422 | 209 |
| `peacock.vs-filia.p2.taunt-heavy-drop.projectile.r` | 422 | 209 |
| `peacock.vs-peacock.p1.taunt-heavy-drop.projectile.l` | 420 | 211 |
| `peacock.vs-peacock.p1.taunt-heavy-drop.projectile.r` | 420 | 211 |
| `peacock.vs-peacock.p2.taunt-heavy-drop.projectile.l` | 420 | 211 |
| `peacock.vs-peacock.p2.taunt-heavy-drop.projectile.r` | 420 | 211 |

### Corrected x86 laser categories

Verified 48 ground beam inputs against fresh native traces. Light and medium first contact occurs at tick 24. Heavy makes contact at tick 36 in the mirror or 37 against Filia. Release inputs shift those ticks by 90. The original observations before each contact were unchanged. No airborne changes are permitted.

### Corrected x86 throw release freeze

Verified 24 Umbrella throw inputs against fresh native traces. On tick 76 for a ground throw or 72 for an air throw, the victim's stop timer starts at two instead of three. No other fields change in the first three ticks. The helper reaches record 45 three ticks after release. Earlier observations and all throw controls still require exact equality.

### Corrected x86 ground-trip motion

Verified 32 ground trips against fresh native traces. The contact itself is unchanged. On the first frozen tick, the victim rises 120 units after Annie’s heavy North Knuckle or 40 after Big Band’s crouching heavy punch. Height is the only corrected field through the final frozen tick.

### Corrected x86 wall impact

Verified 8 Marie air throws against fresh native traces. The wall transition starts on tick 155 in the mirror or 156 against Filia. The victim remains at the clipped position as the stop timer counts from 20 to zero. The record clock resumes on the following tick. All earlier observations are unchanged.

### First host differences in the child cohort

| Change | Inputs |
| --- | ---: |
| Cleared | 1,092 |
| Cleared, still open | 224 |
| Unchanged | 16 |

### Missed original outcomes among earlier differences

| Outcome | Inputs |
| --- | ---: |
| accepted below the meter threshold | 172 |
| expected a block after move entry | 28 |
| did not enter 181 | 8 |
| did not enter 238 | 8 |
| expected an unblocked hit after move entry | 4 |

## Open cases from the original discrepancies

Each row groups one command and result. The example is the earliest remaining difference in that group. For missed actions and unsupported checks the example gives the recorded reason. Player assignments and facings remain separate inputs.

| Command | Result | Cases | First tick | Example input | Fields or reason |
| --- | --- | ---: | ---: | --- | --- |
| annie `s-gravityslingshot-below.meter` | unreached | 8 | — | `annie.vs-annie.p1.s-gravityslingshot-below.meter.l` | accepted below the meter threshold |
| annie `s-saganbeam-below.meter` | unreached | 8 | — | `annie.vs-annie.p1.s-saganbeam-below.meter.l` | accepted below the meter threshold |
| annie `s-saganbeam-hct-below.meter` | unreached | 8 | — | `annie.vs-annie.p1.s-saganbeam-hct-below.meter.l` | accepted below the meter threshold |
| annie `s-starpowerdeactivate.special` | unreached | 8 | — | `annie.vs-annie.p1.s-starpowerdeactivate.special.l` | did not enter 238 |
| beowulf `j-d-hk.block` | unreached | 4 | — | `beowulf.vs-filia.p1.j-d-hk.block.l` | expected a block after move entry |
| blackdahlia `c-mk.block` | unreached | 8 | — | `blackdahlia.vs-blackdahlia.p1.c-mk.block.l` | expected a block after move entry |
| blackdahlia `s-superreload-below.meter` | unreached | 8 | — | `blackdahlia.vs-blackdahlia.p1.s-superreload-below.meter.l` | accepted below the meter threshold |
| blackdahlia `s-supertoss-below.meter` | unreached | 8 | — | `blackdahlia.vs-blackdahlia.p1.s-supertoss-below.meter.l` | accepted below the meter threshold |
| blackdahlia `s-supertoss-friendlyfire-below.meter` | unreached | 8 | — | `blackdahlia.vs-blackdahlia.p1.s-supertoss-friendlyfire-below.meter.l` | accepted below the meter threshold |
| fukua `s-blackpol-below.meter` | unreached | 8 | — | `fukua.vs-filia.p1.s-blackpol-below.meter.l` | accepted below the meter threshold |
| marie `s-giantfist-below.meter` | unreached | 8 | — | `marie.vs-filia.p1.s-giantfist-below.meter.l` | accepted below the meter threshold |
| marie `s-skeletonorb-below.meter` | unreached | 8 | — | `marie.vs-filia.p1.s-skeletonorb-below.meter.l` | accepted below the meter threshold |
| marie `s-supergrab-below.meter` | unreached | 8 | — | `marie.vs-filia.p1.s-supergrab-below.meter.l` | accepted below the meter threshold |
| msfortune `headsplosion-min.meter` | different | 8 | 100 | `msfortune.vs-filia.p1.headsplosion-min.meter.l` | owner.move, owner.ticks_left |
| msfortune `headsplosion.super` | different | 8 | 100 | `msfortune.vs-filia.p1.headsplosion.super.l` | owner.move, owner.ticks_left |
| peacock `s-peacocklaser-below.meter` | unreached | 8 | — | `peacock.vs-filia.p1.s-peacocklaser-below.meter.l` | accepted below the meter threshold |
| robofortune `c-hk.block` | unreached | 8 | — | `robofortune.vs-filia.p1.c-hk.block.l` | expected a block after move entry |
| robofortune `c-mk-to-c-hk.cancel` | unreached | 4 | — | `robofortune.vs-robofortune.p1.c-mk-to-c-hk.cancel.l` | expected an unblocked hit after move entry |
| robofortune `s-ironclaw-below.meter` | unreached | 8 | — | `robofortune.vs-filia.p1.s-ironclaw-below.meter.l` | accepted below the meter threshold |
| robofortune `s-superlaser-below.meter` | unreached | 4 | — | `robofortune.vs-filia.p1.s-superlaser-below.meter.r` | accepted below the meter threshold |
| robofortune `s-superlaser-below.meter` | unsupported | 4 | — | `robofortune.vs-filia.p1.s-superlaser-below.meter.l` | missing successful at-threshold control |
| robofortune `s-superlaser-min.meter` | unreached | 4 | — | `robofortune.vs-filia.p1.s-superlaser-min.meter.l` | did not enter 181 |
| robofortune `s-superlaser.super` | unreached | 4 | — | `robofortune.vs-filia.p1.s-superlaser.super.l` | did not enter 181 |
| squigly `c-hp.block` | unreached | 8 | — | `squigly.vs-filia.p1.c-hp.block.l` | expected a block after move entry |
| squigly `s-opera-l-h-below.meter` | unreached | 8 | — | `squigly.vs-filia.p1.s-opera-l-h-below.meter.l` | accepted below the meter threshold |
| squigly `s-opera-l-m-below.meter` | unreached | 8 | — | `squigly.vs-filia.p1.s-opera-l-m-below.meter.l` | accepted below the meter threshold |
| squigly `s-opera-m-h-3buttons-below.meter` | unreached | 8 | — | `squigly.vs-filia.p1.s-opera-m-h-3buttons-below.meter.l` | accepted below the meter threshold |
| umbrella `s-fallingbomb-below.meter` | unreached | 8 | — | `umbrella.vs-filia.p1.s-fallingbomb-below.meter.l` | accepted below the meter threshold |
| umbrella `s-retina-reflector-lens-lh-below.meter` | unreached | 8 | — | `umbrella.vs-filia.p1.s-retina-reflector-lens-lh-below.meter.l` | accepted below the meter threshold |
| umbrella `s-retina-reflector-lens-lm-below.meter` | unreached | 8 | — | `umbrella.vs-filia.p1.s-retina-reflector-lens-lm-below.meter.l` | accepted below the meter threshold |
| umbrella `s-retina-reflector-lens-mh-below.meter` | unreached | 8 | — | `umbrella.vs-filia.p1.s-retina-reflector-lens-mh-below.meter.l` | accepted below the meter threshold |
| valentine `j-dioscalpels-below.meter` | unreached | 8 | — | `valentine.vs-filia.p1.j-dioscalpels-below.meter.l` | accepted below the meter threshold |
| valentine `s-dioscalpels-below.meter` | unreached | 8 | — | `valentine.vs-filia.p1.s-dioscalpels-below.meter.l` | accepted below the meter threshold |

## Changed grades or first differences

| Input | Before | After | Change | Earlier tick | Current tick |
| --- | --- | --- | --- | ---: | ---: |
| `parasoul.vs-parasoul.p1.s-silentscope.super.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p1.s-silentscope.super.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p2.s-silentscope.super.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p2.s-silentscope.super.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p1.s-silentscope.super.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p1.s-silentscope.super.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p2.s-silentscope.super.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p2.s-silentscope.super.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting.super.r` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting.super.l` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting.super.r` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting.super.l` | different | matched | Cleared | 62 | — |
| `parasoul.vs-filia.p1.s-crimsonhunting.super.r` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p1.s-crimsonhunting.super.l` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p2.s-crimsonhunting.super.r` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p2.s-crimsonhunting.super.l` | different | matched | Cleared | 63 | — |
| `parasoul.vs-parasoul.p1.s-soldiercall-point.special.r` | different | matched | Cleared | 111 | — |
| `parasoul.vs-parasoul.p1.s-soldiercall-point.special.l` | different | matched | Cleared | 111 | — |
| `parasoul.vs-parasoul.p2.s-soldiercall-point.special.r` | different | matched | Cleared | 111 | — |
| `parasoul.vs-parasoul.p2.s-soldiercall-point.special.l` | different | matched | Cleared | 111 | — |
| `parasoul.vs-filia.p1.s-soldiercall-point.special.r` | different | matched | Cleared | 110 | — |
| `parasoul.vs-filia.p1.s-soldiercall-point.special.l` | different | matched | Cleared | 110 | — |
| `parasoul.vs-filia.p2.s-soldiercall-point.special.r` | different | matched | Cleared | 110 | — |
| `parasoul.vs-filia.p2.s-soldiercall-point.special.l` | different | matched | Cleared | 110 | — |
| `parasoul.vs-parasoul.p1.s-soldiercall-point.release.r` | different | matched | Cleared | 197 | — |
| `parasoul.vs-parasoul.p1.s-soldiercall-point.release.l` | different | matched | Cleared | 197 | — |
| `parasoul.vs-parasoul.p2.s-soldiercall-point.release.r` | different | matched | Cleared | 197 | — |
| `parasoul.vs-parasoul.p2.s-soldiercall-point.release.l` | different | matched | Cleared | 197 | — |
| `parasoul.vs-filia.p1.s-soldiercall-point.release.r` | different | matched | Cleared | 195 | — |
| `parasoul.vs-filia.p1.s-soldiercall-point.release.l` | different | matched | Cleared | 195 | — |
| `parasoul.vs-filia.p2.s-soldiercall-point.release.r` | different | matched | Cleared | 195 | — |
| `parasoul.vs-filia.p2.s-soldiercall-point.release.l` | different | matched | Cleared | 195 | — |
| `parasoul.vs-parasoul.p1.s-silentscope-min.meter.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p1.s-silentscope-min.meter.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p2.s-silentscope-min.meter.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p2.s-silentscope-min.meter.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p1.s-silentscope-min.meter.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p1.s-silentscope-min.meter.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p2.s-silentscope-min.meter.r` | different | matched | Cleared | 86 | — |
| `parasoul.vs-filia.p2.s-silentscope-min.meter.l` | different | matched | Cleared | 86 | — |
| `parasoul.vs-parasoul.p1.s-silentscope-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p1.s-silentscope-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p2.s-silentscope-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p2.s-silentscope-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p1.s-silentscope-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p1.s-silentscope-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p2.s-silentscope-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p2.s-silentscope-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting-min.meter.r` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting-min.meter.l` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting-min.meter.r` | different | matched | Cleared | 62 | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting-min.meter.l` | different | matched | Cleared | 62 | — |
| `parasoul.vs-filia.p1.s-crimsonhunting-min.meter.r` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p1.s-crimsonhunting-min.meter.l` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p2.s-crimsonhunting-min.meter.r` | different | matched | Cleared | 63 | — |
| `parasoul.vs-filia.p2.s-crimsonhunting-min.meter.l` | different | matched | Cleared | 63 | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p1.s-crimsonhunting-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p2.s-crimsonhunting-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p1.s-crimsonhunting-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p1.s-crimsonhunting-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p2.s-crimsonhunting-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-filia.p2.s-crimsonhunting-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `parasoul.vs-parasoul.p1.rapid-l.projectile.r` | different | matched | Cleared | 187 | — |
| `parasoul.vs-parasoul.p1.rapid-l.projectile.l` | different | matched | Cleared | 187 | — |
| `parasoul.vs-parasoul.p2.rapid-l.projectile.r` | different | matched | Cleared | 187 | — |
| `parasoul.vs-parasoul.p2.rapid-l.projectile.l` | different | matched | Cleared | 187 | — |
| `parasoul.vs-filia.p1.rapid-l.projectile.r` | different | matched | Cleared | 187 | — |
| `parasoul.vs-filia.p1.rapid-l.projectile.l` | different | matched | Cleared | 187 | — |
| `parasoul.vs-filia.p2.rapid-l.projectile.r` | different | matched | Cleared | 187 | — |
| `parasoul.vs-filia.p2.rapid-l.projectile.l` | different | matched | Cleared | 187 | — |
| `peacock.vs-peacock.p1.s-peacocklaser.super.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p1.s-peacocklaser.super.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser.super.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser.super.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser.super.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser.super.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser.super.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser.super.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p1.s-peacocklaser-min.meter.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p1.s-peacocklaser-min.meter.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser-min.meter.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser-min.meter.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser-min.meter.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser-min.meter.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser-min.meter.r` | different | matched | Cleared | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser-min.meter.l` | different | matched | Cleared | 124 | — |
| `peacock.vs-peacock.p1.s-peacocklaser-below.meter.r` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-peacock.p1.s-peacocklaser-below.meter.l` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser-below.meter.r` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-peacock.p2.s-peacocklaser-below.meter.l` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser-below.meter.r` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-filia.p1.s-peacocklaser-below.meter.l` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser-below.meter.r` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-filia.p2.s-peacocklaser-below.meter.l` | different | unreached | Cleared, still open | 124 | — |
| `peacock.vs-peacock.p1.taunt-heavy-drop.projectile.r` | different | matched | Cleared | 385 | — |
| `peacock.vs-peacock.p1.taunt-heavy-drop.projectile.l` | different | matched | Cleared | 385 | — |
| `peacock.vs-peacock.p2.taunt-heavy-drop.projectile.r` | different | matched | Cleared | 385 | — |
| `peacock.vs-peacock.p2.taunt-heavy-drop.projectile.l` | different | matched | Cleared | 385 | — |
| `peacock.vs-filia.p1.taunt-heavy-drop.projectile.r` | different | matched | Cleared | 385 | — |
| `peacock.vs-filia.p1.taunt-heavy-drop.projectile.l` | different | matched | Cleared | 385 | — |
| `peacock.vs-filia.p2.taunt-heavy-drop.projectile.r` | different | matched | Cleared | 385 | — |
| `peacock.vs-filia.p2.taunt-heavy-drop.projectile.l` | different | matched | Cleared | 385 | — |
| `peacock.vs-peacock.p1.goodfellas.super.r` | different | matched | Cleared | 96 | — |
| `peacock.vs-peacock.p1.goodfellas.super.l` | different | matched | Cleared | 96 | — |
| `peacock.vs-peacock.p2.goodfellas.super.r` | different | matched | Cleared | 96 | — |
| `peacock.vs-peacock.p2.goodfellas.super.l` | different | matched | Cleared | 96 | — |
| `peacock.vs-filia.p1.goodfellas.super.r` | different | matched | Cleared | 96 | — |
| `peacock.vs-filia.p1.goodfellas.super.l` | different | matched | Cleared | 96 | — |
| `peacock.vs-filia.p2.goodfellas.super.r` | different | matched | Cleared | 96 | — |
| `peacock.vs-filia.p2.goodfellas.super.l` | different | matched | Cleared | 96 | — |
| `umbrella.vs-umbrella.p1.c-lp.block.r` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-umbrella.p1.c-lp.block.l` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-umbrella.p2.c-lp.block.r` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-umbrella.p2.c-lp.block.l` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-filia.p1.c-lp.block.r` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-filia.p1.c-lp.block.l` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-filia.p2.c-lp.block.r` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-filia.p2.c-lp.block.l` | different | unreached | Cleared, still open | 35 | — |
| `umbrella.vs-umbrella.p1.s-f-wp.block.r` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-umbrella.p1.s-f-wp.block.l` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-umbrella.p2.s-f-wp.block.r` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-umbrella.p2.s-f-wp.block.l` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-filia.p1.s-f-wp.block.r` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-filia.p1.s-f-wp.block.l` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-filia.p2.s-f-wp.block.r` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-filia.p2.s-f-wp.block.l` | different | unreached | Cleared, still open | 52 | — |
| `umbrella.vs-umbrella.p1.c-mp.block.r` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-umbrella.p1.c-mp.block.l` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-umbrella.p2.c-mp.block.r` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-umbrella.p2.c-mp.block.l` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-filia.p1.c-mp.block.r` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-filia.p1.c-mp.block.l` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-filia.p2.c-mp.block.r` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-filia.p2.c-mp.block.l` | different | unreached | Cleared, still open | 55 | — |
| `umbrella.vs-umbrella.p1.s-mp.block.r` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-umbrella.p1.s-mp.block.l` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-umbrella.p2.s-mp.block.r` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-umbrella.p2.s-mp.block.l` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-filia.p1.s-mp.block.r` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-filia.p1.s-mp.block.l` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-filia.p2.s-mp.block.r` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-filia.p2.s-mp.block.l` | different | unreached | Cleared, still open | 59 | — |
| `umbrella.vs-umbrella.p1.s-hp.close.r` | different | matched | Cleared | 22 | — |
| `umbrella.vs-umbrella.p1.s-hp.close.l` | different | matched | Cleared | 22 | — |
| `umbrella.vs-umbrella.p2.s-hp.close.r` | different | matched | Cleared | 22 | — |
| `umbrella.vs-umbrella.p2.s-hp.close.l` | different | matched | Cleared | 22 | — |
| `umbrella.vs-umbrella.p1.s-hp.block.r` | different | unreached | Cleared, still open | 22 | — |
| `umbrella.vs-umbrella.p1.s-hp.block.l` | different | unreached | Cleared, still open | 22 | — |
| `umbrella.vs-umbrella.p2.s-hp.block.r` | different | unreached | Cleared, still open | 22 | — |
| `umbrella.vs-umbrella.p2.s-hp.block.l` | different | unreached | Cleared, still open | 22 | — |
| `umbrella.vs-filia.p1.s-hp.block.r` | different | unreached | Cleared, still open | 147 | — |
| `umbrella.vs-filia.p1.s-hp.block.l` | different | unreached | Cleared, still open | 147 | — |
| `umbrella.vs-filia.p2.s-hp.block.r` | different | unreached | Cleared, still open | 147 | — |
| `umbrella.vs-filia.p2.s-hp.block.l` | different | unreached | Cleared, still open | 147 | — |
| `umbrella.vs-umbrella.p1.forward-grab.throw.r` | different | matched | Cleared | 76 | — |
| `umbrella.vs-umbrella.p1.forward-grab.throw.l` | different | matched | Cleared | 76 | — |
| `umbrella.vs-umbrella.p2.forward-grab.throw.r` | different | matched | Cleared | 76 | — |
| `umbrella.vs-umbrella.p2.forward-grab.throw.l` | different | matched | Cleared | 76 | — |
| `umbrella.vs-filia.p1.forward-grab.throw.r` | different | matched | Cleared | 76 | — |
| `umbrella.vs-filia.p1.forward-grab.throw.l` | different | matched | Cleared | 76 | — |
| `umbrella.vs-filia.p2.forward-grab.throw.r` | different | matched | Cleared | 76 | — |
| `umbrella.vs-filia.p2.forward-grab.throw.l` | different | matched | Cleared | 76 | — |
| `umbrella.vs-umbrella.p1.back-grab.throw.r` | different | matched | Cleared | 43 | — |
| `umbrella.vs-umbrella.p1.back-grab.throw.l` | different | matched | Cleared | 43 | — |
| `umbrella.vs-umbrella.p2.back-grab.throw.r` | different | matched | Cleared | 43 | — |
| `umbrella.vs-umbrella.p2.back-grab.throw.l` | different | matched | Cleared | 43 | — |
| `umbrella.vs-filia.p1.back-grab.throw.r` | different | matched | Cleared | 43 | — |
| `umbrella.vs-filia.p1.back-grab.throw.l` | different | matched | Cleared | 43 | — |
| `umbrella.vs-filia.p2.back-grab.throw.r` | different | matched | Cleared | 43 | — |
| `umbrella.vs-filia.p2.back-grab.throw.l` | different | matched | Cleared | 43 | — |
| `umbrella.vs-umbrella.p1.air-grab.throw.r` | different | matched | Cleared | 72 | — |
| `umbrella.vs-umbrella.p1.air-grab.throw.l` | different | matched | Cleared | 72 | — |
| `umbrella.vs-umbrella.p2.air-grab.throw.r` | different | matched | Cleared | 72 | — |
| `umbrella.vs-umbrella.p2.air-grab.throw.l` | different | matched | Cleared | 72 | — |
| `umbrella.vs-filia.p1.air-grab.throw.r` | different | matched | Cleared | 72 | — |
| `umbrella.vs-filia.p1.air-grab.throw.l` | different | matched | Cleared | 72 | — |
| `umbrella.vs-filia.p2.air-grab.throw.r` | different | matched | Cleared | 72 | — |
| `umbrella.vs-filia.p2.air-grab.throw.l` | different | matched | Cleared | 72 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb.super.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb.super.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb.super.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb.super.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p1.s-fallingbomb.super.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p1.s-fallingbomb.super.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p2.s-fallingbomb.super.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p2.s-fallingbomb.super.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm.super.r` | different | matched | Cleared | 265 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm.super.l` | different | matched | Cleared | 264 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm.super.r` | different | matched | Cleared | 264 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm.super.l` | different | matched | Cleared | 265 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm.super.r` | different | matched | Cleared | 239 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm.super.l` | different | matched | Cleared | 238 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm.super.r` | different | matched | Cleared | 238 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm.super.l` | different | matched | Cleared | 239 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh.super.r` | different | matched | Cleared | 134 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh.super.l` | different | matched | Cleared | 133 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh.super.r` | different | matched | Cleared | 133 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh.super.l` | different | matched | Cleared | 134 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh.super.r` | different | matched | Cleared | 115 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh.super.l` | different | matched | Cleared | 113 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh.super.r` | different | matched | Cleared | 113 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh.super.l` | different | matched | Cleared | 115 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh.super.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh.super.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh.super.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh.super.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh.super.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh.super.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh.super.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh.super.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p1.s-bitegrab.special.l` | different | matched | Cleared | 87 | — |
| `umbrella.vs-umbrella.p2.s-bitegrab.special.r` | different | matched | Cleared | 87 | — |
| `umbrella.vs-filia.p1.s-bitegrab.special.l` | different | matched | Cleared | 87 | — |
| `umbrella.vs-filia.p2.s-bitegrab.special.r` | different | matched | Cleared | 87 | — |
| `umbrella.vs-umbrella.p1.s-bitegrab.release.l` | different | matched | Cleared | 177 | — |
| `umbrella.vs-umbrella.p2.s-bitegrab.release.r` | different | matched | Cleared | 177 | — |
| `umbrella.vs-filia.p1.s-bitegrab.release.l` | different | matched | Cleared | 177 | — |
| `umbrella.vs-filia.p2.s-bitegrab.release.r` | different | matched | Cleared | 177 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb-min.meter.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb-min.meter.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb-min.meter.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb-min.meter.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p1.s-fallingbomb-min.meter.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p1.s-fallingbomb-min.meter.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p2.s-fallingbomb-min.meter.r` | different | matched | Cleared | 152 | — |
| `umbrella.vs-filia.p2.s-fallingbomb-min.meter.l` | different | matched | Cleared | 152 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-fallingbomb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-fallingbomb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-fallingbomb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-fallingbomb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-fallingbomb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-fallingbomb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-physical-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-physical-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-physical-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-physical-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-physical-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-physical-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-physical-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-physical-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm-min.meter.r` | different | matched | Cleared | 265 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm-min.meter.l` | different | matched | Cleared | 264 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm-min.meter.r` | different | matched | Cleared | 264 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm-min.meter.l` | different | matched | Cleared | 265 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm-min.meter.r` | different | matched | Cleared | 239 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm-min.meter.l` | different | matched | Cleared | 238 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm-min.meter.r` | different | matched | Cleared | 238 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm-min.meter.l` | different | matched | Cleared | 239 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lm-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lm-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lm-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lm-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh-min.meter.r` | different | matched | Cleared | 134 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh-min.meter.l` | different | matched | Cleared | 133 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh-min.meter.r` | different | matched | Cleared | 133 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh-min.meter.l` | different | matched | Cleared | 134 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh-min.meter.r` | different | matched | Cleared | 115 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh-min.meter.l` | different | matched | Cleared | 113 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh-min.meter.r` | different | matched | Cleared | 113 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh-min.meter.l` | different | matched | Cleared | 115 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-lh-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-lh-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-lh-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh-below.meter.r` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-lh-below.meter.l` | different | unreached | Cleared, still open | 7 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh-min.meter.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh-min.meter.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh-min.meter.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh-min.meter.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh-min.meter.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh-min.meter.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh-min.meter.r` | different | matched | Cleared | 112 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh-min.meter.l` | different | matched | Cleared | 112 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-retina-reflector-lens-mh-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p2.s-retina-reflector-lens-mh-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p1.s-retina-reflector-lens-mh-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-filia.p2.s-retina-reflector-lens-mh-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `umbrella.vs-umbrella.p1.s-mp-to-s-hp.cancel.r` | different | matched | Cleared | 48 | — |
| `umbrella.vs-umbrella.p1.s-mp-to-s-hp.cancel.l` | different | matched | Cleared | 48 | — |
| `umbrella.vs-umbrella.p2.s-mp-to-s-hp.cancel.r` | different | matched | Cleared | 48 | — |
| `umbrella.vs-umbrella.p2.s-mp-to-s-hp.cancel.l` | different | matched | Cleared | 48 | — |
| `umbrella.vs-umbrella.p1.wishmaker-late.release.r` | different | matched | Cleared | 182 | — |
| `umbrella.vs-umbrella.p1.wishmaker-late.release.l` | different | matched | Cleared | 182 | — |
| `umbrella.vs-umbrella.p2.wishmaker-late.release.r` | different | matched | Cleared | 182 | — |
| `umbrella.vs-umbrella.p2.wishmaker-late.release.l` | different | matched | Cleared | 182 | — |
| `umbrella.vs-filia.p1.wishmaker-late.release.r` | different | matched | Cleared | 182 | — |
| `umbrella.vs-filia.p1.wishmaker-late.release.l` | different | matched | Cleared | 182 | — |
| `umbrella.vs-filia.p2.wishmaker-late.release.r` | different | matched | Cleared | 182 | — |
| `umbrella.vs-filia.p2.wishmaker-late.release.l` | different | matched | Cleared | 182 | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend.super.r` | different | matched | Cleared | 178 | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend.super.l` | different | matched | Cleared | 178 | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend.super.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend.super.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend.super.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend.super.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend.super.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend.super.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-cerebella.p1.j-grabbag.special.r` | different | matched | Cleared | 15 | — |
| `cerebella.vs-cerebella.p1.j-grabbag.special.l` | different | matched | Cleared | 15 | — |
| `cerebella.vs-cerebella.p2.j-grabbag.special.r` | different | matched | Cleared | 15 | — |
| `cerebella.vs-cerebella.p2.j-grabbag.special.l` | different | matched | Cleared | 15 | — |
| `cerebella.vs-filia.p1.j-grabbag.special.r` | different | matched | Cleared | 15 | — |
| `cerebella.vs-filia.p1.j-grabbag.special.l` | different | matched | Cleared | 15 | — |
| `cerebella.vs-filia.p2.j-grabbag.special.r` | different | matched | Cleared | 15 | — |
| `cerebella.vs-filia.p2.j-grabbag.special.l` | different | matched | Cleared | 15 | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend-min.meter.r` | different | matched | Cleared | 178 | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend-min.meter.l` | different | matched | Cleared | 178 | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend-min.meter.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend-min.meter.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend-min.meter.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend-min.meter.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend-min.meter.r` | different | matched | Cleared | 177 | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend-min.meter.l` | different | matched | Cleared | 177 | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-cerebella.p1.s-girlsbestfriend-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-cerebella.p2.s-girlsbestfriend-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-filia.p1.s-girlsbestfriend-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `cerebella.vs-filia.p2.s-girlsbestfriend-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `painwheel.vs-painwheel.p1.c-lp.block.r` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-painwheel.p1.c-lp.block.l` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-painwheel.p2.c-lp.block.r` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-painwheel.p2.c-lp.block.l` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-filia.p1.c-lp.block.r` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-filia.p1.c-lp.block.l` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-filia.p2.c-lp.block.r` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-filia.p2.c-lp.block.l` | different | unreached | Cleared, still open | 42 | — |
| `painwheel.vs-painwheel.p1.s-lp.block.r` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-painwheel.p1.s-lp.block.l` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-painwheel.p2.s-lp.block.r` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-painwheel.p2.s-lp.block.l` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-filia.p1.s-lp.block.r` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-filia.p1.s-lp.block.l` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-filia.p2.s-lp.block.r` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-filia.p2.s-lp.block.l` | different | unreached | Cleared, still open | 36 | — |
| `painwheel.vs-painwheel.p1.s-mp.block.r` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-painwheel.p1.s-mp.block.l` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-painwheel.p2.s-mp.block.r` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-painwheel.p2.s-mp.block.l` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-filia.p1.s-mp.block.r` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-filia.p1.s-mp.block.l` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-filia.p2.s-mp.block.r` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-filia.p2.s-mp.block.l` | different | unreached | Cleared, still open | 60 | — |
| `painwheel.vs-painwheel.p1.s-mk.block.r` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-painwheel.p1.s-mk.block.l` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-painwheel.p2.s-mk.block.r` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-painwheel.p2.s-mk.block.l` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-filia.p1.s-mk.block.r` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-filia.p1.s-mk.block.l` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-filia.p2.s-mk.block.r` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-filia.p2.s-mk.block.l` | different | unreached | Cleared, still open | 76 | — |
| `painwheel.vs-painwheel.p1.c-hp.block.r` | different | unreached | Cleared, still open | 145 | — |
| `painwheel.vs-painwheel.p1.c-hp.block.l` | different | unreached | Cleared, still open | 145 | — |
| `painwheel.vs-painwheel.p2.c-hp.block.r` | different | unreached | Cleared, still open | 145 | — |
| `painwheel.vs-painwheel.p2.c-hp.block.l` | different | unreached | Cleared, still open | 145 | — |
| `painwheel.vs-filia.p1.c-hp.block.r` | different | unreached | Cleared, still open | 144 | — |
| `painwheel.vs-filia.p1.c-hp.block.l` | different | unreached | Cleared, still open | 144 | — |
| `painwheel.vs-filia.p2.c-hp.block.r` | different | unreached | Cleared, still open | 144 | — |
| `painwheel.vs-filia.p2.c-hp.block.l` | different | unreached | Cleared, still open | 144 | — |
| `painwheel.vs-painwheel.p1.s-hp.block.r` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-painwheel.p1.s-hp.block.l` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-painwheel.p2.s-hp.block.r` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-painwheel.p2.s-hp.block.l` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-filia.p1.s-hp.block.r` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-filia.p1.s-hp.block.l` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-filia.p2.s-hp.block.r` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-filia.p2.s-hp.block.l` | different | unreached | Cleared, still open | 57 | — |
| `painwheel.vs-painwheel.p1.c-hk.block.r` | different | unreached | Cleared, still open | 139 | — |
| `painwheel.vs-painwheel.p1.c-hk.block.l` | different | unreached | Cleared, still open | 139 | — |
| `painwheel.vs-painwheel.p2.c-hk.block.r` | different | unreached | Cleared, still open | 139 | — |
| `painwheel.vs-painwheel.p2.c-hk.block.l` | different | unreached | Cleared, still open | 139 | — |
| `painwheel.vs-filia.p1.c-hk.block.r` | different | different | Later | 133 | 149 |
| `painwheel.vs-filia.p1.c-hk.block.l` | different | different | Later | 133 | 149 |
| `painwheel.vs-filia.p2.c-hk.block.r` | different | different | Later | 133 | 149 |
| `painwheel.vs-filia.p2.c-hk.block.l` | different | different | Later | 133 | 149 |
| `painwheel.vs-painwheel.p1.s-hatredinstall.super.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p1.s-hatredinstall.super.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p2.s-hatredinstall.super.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p2.s-hatredinstall.super.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p1.s-hatredinstall.super.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p1.s-hatredinstall.super.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p2.s-hatredinstall.super.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p2.s-hatredinstall.super.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p1.s-hatredinstall-min.meter.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p1.s-hatredinstall-min.meter.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p2.s-hatredinstall-min.meter.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-painwheel.p2.s-hatredinstall-min.meter.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p1.s-hatredinstall-min.meter.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p1.s-hatredinstall-min.meter.l` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p2.s-hatredinstall-min.meter.r` | different | matched | Cleared | 146 | — |
| `painwheel.vs-filia.p2.s-hatredinstall-min.meter.l` | different | matched | Cleared | 146 | — |
| `valentine.vs-valentine.p1.s-dioscalpels.super.r` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p1.s-dioscalpels.super.l` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p2.s-dioscalpels.super.r` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p2.s-dioscalpels.super.l` | different | matched | Cleared | 79 | — |
| `valentine.vs-filia.p1.s-dioscalpels.super.r` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p1.s-dioscalpels.super.l` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p2.s-dioscalpels.super.r` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p2.s-dioscalpels.super.l` | different | matched | Cleared | 78 | — |
| `valentine.vs-valentine.p1.s-operation-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p1.s-operation-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p2.s-operation-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p2.s-operation-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-filia.p1.s-operation-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-filia.p1.s-operation-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-filia.p2.s-operation-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-filia.p2.s-operation-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p1.s-dioscalpels-min.meter.r` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p1.s-dioscalpels-min.meter.l` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p2.s-dioscalpels-min.meter.r` | different | matched | Cleared | 79 | — |
| `valentine.vs-valentine.p2.s-dioscalpels-min.meter.l` | different | matched | Cleared | 79 | — |
| `valentine.vs-filia.p1.s-dioscalpels-min.meter.r` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p1.s-dioscalpels-min.meter.l` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p2.s-dioscalpels-min.meter.r` | different | matched | Cleared | 78 | — |
| `valentine.vs-filia.p2.s-dioscalpels-min.meter.l` | different | matched | Cleared | 78 | — |
| `valentine.vs-valentine.p1.s-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p1.s-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p2.s-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p2.s-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-filia.p1.s-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-filia.p1.s-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-filia.p2.s-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-filia.p2.s-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `valentine.vs-valentine.p1.j-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-valentine.p1.j-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-valentine.p2.j-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-valentine.p2.j-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-filia.p1.j-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-filia.p1.j-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-filia.p2.j-dioscalpels-below.meter.r` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-filia.p2.j-dioscalpels-below.meter.l` | different | unreached | Cleared, still open | 14 | — |
| `valentine.vs-valentine.p1.s-flatline-below.meter.r` | different | different | Later | 6 | 78 |
| `valentine.vs-valentine.p1.s-flatline-below.meter.l` | different | different | Later | 6 | 78 |
| `valentine.vs-valentine.p2.s-flatline-below.meter.r` | different | different | Later | 6 | 78 |
| `valentine.vs-valentine.p2.s-flatline-below.meter.l` | different | different | Later | 6 | 78 |
| `valentine.vs-filia.p1.s-flatline-below.meter.r` | different | different | Later | 6 | 78 |
| `valentine.vs-filia.p1.s-flatline-below.meter.l` | different | different | Later | 6 | 78 |
| `valentine.vs-filia.p2.s-flatline-below.meter.r` | different | different | Later | 6 | 78 |
| `valentine.vs-filia.p2.s-flatline-below.meter.l` | different | different | Later | 6 | 78 |
| `valentine.vs-valentine.p1.j-flatline-below.meter.r` | different | different | Later | 14 | 86 |
| `valentine.vs-valentine.p1.j-flatline-below.meter.l` | different | different | Later | 14 | 86 |
| `valentine.vs-valentine.p2.j-flatline-below.meter.r` | different | different | Later | 14 | 86 |
| `valentine.vs-valentine.p2.j-flatline-below.meter.l` | different | different | Later | 14 | 86 |
| `valentine.vs-filia.p1.j-flatline-below.meter.r` | different | different | Later | 14 | 86 |
| `valentine.vs-filia.p1.j-flatline-below.meter.l` | different | different | Later | 14 | 86 |
| `valentine.vs-filia.p2.j-flatline-below.meter.r` | different | different | Later | 14 | 86 |
| `valentine.vs-filia.p2.j-flatline-below.meter.l` | different | different | Later | 14 | 86 |
| `double.vs-double.p1.j-hk.close.r` | different | matched | Cleared | 39 | — |
| `double.vs-double.p1.j-hk.close.l` | different | matched | Cleared | 39 | — |
| `double.vs-double.p2.j-hk.close.r` | different | matched | Cleared | 39 | — |
| `double.vs-double.p2.j-hk.close.l` | different | matched | Cleared | 39 | — |
| `double.vs-filia.p1.j-hk.close.r` | different | matched | Cleared | 41 | — |
| `double.vs-filia.p1.j-hk.close.l` | different | matched | Cleared | 41 | — |
| `double.vs-filia.p2.j-hk.close.r` | different | matched | Cleared | 41 | — |
| `double.vs-filia.p2.j-hk.close.l` | different | matched | Cleared | 41 | — |
| `double.vs-double.p1.j-hk.block.r` | different | matched | Cleared | 57 | — |
| `double.vs-double.p1.j-hk.block.l` | different | matched | Cleared | 57 | — |
| `double.vs-double.p2.j-hk.block.r` | different | matched | Cleared | 58 | — |
| `double.vs-double.p2.j-hk.block.l` | different | matched | Cleared | 58 | — |
| `double.vs-filia.p2.j-hk.block.r` | different | matched | Cleared | 58 | — |
| `double.vs-filia.p2.j-hk.block.l` | different | matched | Cleared | 58 | — |
| `double.vs-double.p1.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 53 | — |
| `double.vs-double.p1.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 53 | — |
| `double.vs-double.p2.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 53 | — |
| `double.vs-double.p2.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 53 | — |
| `double.vs-filia.p1.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 53 | — |
| `double.vs-filia.p1.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 53 | — |
| `double.vs-filia.p2.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 53 | — |
| `double.vs-filia.p2.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 53 | — |
| `squigly.vs-squigly.p1.c-hp.block.r` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-squigly.p1.c-hp.block.l` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-squigly.p2.c-hp.block.r` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-squigly.p2.c-hp.block.l` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-filia.p1.c-hp.block.r` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-filia.p1.c-hp.block.l` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-filia.p2.c-hp.block.r` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-filia.p2.c-hp.block.l` | different | unreached | Cleared, still open | 94 | — |
| `squigly.vs-squigly.p1.s-flameball.super.r` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p1.s-flameball.super.l` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p2.s-flameball.super.r` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p2.s-flameball.super.l` | different | matched | Cleared | 155 | — |
| `squigly.vs-filia.p1.s-flameball.super.r` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p1.s-flameball.super.l` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p2.s-flameball.super.r` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p2.s-flameball.super.l` | different | matched | Cleared | 153 | — |
| `squigly.vs-squigly.p1.whipstance-m.special.r` | different | matched | Cleared | 44 | — |
| `squigly.vs-squigly.p1.whipstance-m.special.l` | different | matched | Cleared | 44 | — |
| `squigly.vs-squigly.p2.whipstance-m.special.r` | different | matched | Cleared | 44 | — |
| `squigly.vs-squigly.p2.whipstance-m.special.l` | different | matched | Cleared | 44 | — |
| `squigly.vs-filia.p1.whipstance-m.special.r` | different | matched | Cleared | 41 | — |
| `squigly.vs-filia.p1.whipstance-m.special.l` | different | matched | Cleared | 41 | — |
| `squigly.vs-filia.p2.whipstance-m.special.r` | different | matched | Cleared | 41 | — |
| `squigly.vs-filia.p2.whipstance-m.special.l` | different | matched | Cleared | 41 | — |
| `squigly.vs-squigly.p1.whipstance-m.release.r` | different | matched | Cleared | 134 | — |
| `squigly.vs-squigly.p1.whipstance-m.release.l` | different | matched | Cleared | 134 | — |
| `squigly.vs-squigly.p2.whipstance-m.release.r` | different | matched | Cleared | 134 | — |
| `squigly.vs-squigly.p2.whipstance-m.release.l` | different | matched | Cleared | 134 | — |
| `squigly.vs-filia.p1.whipstance-m.release.r` | different | matched | Cleared | 131 | — |
| `squigly.vs-filia.p1.whipstance-m.release.l` | different | matched | Cleared | 131 | — |
| `squigly.vs-filia.p2.whipstance-m.release.r` | different | matched | Cleared | 131 | — |
| `squigly.vs-filia.p2.whipstance-m.release.l` | different | matched | Cleared | 131 | — |
| `squigly.vs-squigly.p1.s-opera-m-h-3buttons-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-opera-m-h-3buttons-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-m-h-3buttons-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-m-h-3buttons-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-m-h-3buttons-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-m-h-3buttons-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-m-h-3buttons-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-m-h-3buttons-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-opera-l-m-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-opera-l-m-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-l-m-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-l-m-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-l-m-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-l-m-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-l-m-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-l-m-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-opera-l-h-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-opera-l-h-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-l-h-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p2.s-opera-l-h-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-l-h-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p1.s-opera-l-h-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-l-h-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-filia.p2.s-opera-l-h-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `squigly.vs-squigly.p1.s-flameball-min.meter.r` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p1.s-flameball-min.meter.l` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p2.s-flameball-min.meter.r` | different | matched | Cleared | 155 | — |
| `squigly.vs-squigly.p2.s-flameball-min.meter.l` | different | matched | Cleared | 155 | — |
| `squigly.vs-filia.p1.s-flameball-min.meter.r` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p1.s-flameball-min.meter.l` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p2.s-flameball-min.meter.r` | different | matched | Cleared | 153 | — |
| `squigly.vs-filia.p2.s-flameball-min.meter.l` | different | matched | Cleared | 153 | — |
| `squigly.vs-squigly.p1.s-flameball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-squigly.p1.s-flameball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-squigly.p2.s-flameball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-squigly.p2.s-flameball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-filia.p1.s-flameball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-filia.p1.s-flameball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-filia.p2.s-flameball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `squigly.vs-filia.p2.s-flameball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-bigband.p1.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `bigband.vs-bigband.p1.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `bigband.vs-bigband.p2.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `bigband.vs-bigband.p2.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `bigband.vs-filia.p1.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `bigband.vs-filia.p1.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `bigband.vs-filia.p2.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `bigband.vs-filia.p2.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `bigband.vs-bigband.p1.s-jazzcombo.super.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p1.s-jazzcombo.super.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p2.s-jazzcombo.super.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p2.s-jazzcombo.super.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p1.s-jazzcombo.super.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p1.s-jazzcombo.super.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p2.s-jazzcombo.super.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p2.s-jazzcombo.super.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p1.s-jazzcombo-min.meter.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p1.s-jazzcombo-min.meter.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p2.s-jazzcombo-min.meter.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p2.s-jazzcombo-min.meter.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p1.s-jazzcombo-min.meter.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p1.s-jazzcombo-min.meter.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p2.s-jazzcombo-min.meter.r` | different | matched | Cleared | 90 | — |
| `bigband.vs-filia.p2.s-jazzcombo-min.meter.l` | different | matched | Cleared | 90 | — |
| `bigband.vs-bigband.p1.s-jazzcombo-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-bigband.p1.s-jazzcombo-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-bigband.p2.s-jazzcombo-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-bigband.p2.s-jazzcombo-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-filia.p1.s-jazzcombo-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-filia.p1.s-jazzcombo-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-filia.p2.s-jazzcombo-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-filia.p2.s-jazzcombo-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 46 | — |
| `bigband.vs-bigband.p1.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 46 | — |
| `bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 46 | — |
| `bigband.vs-bigband.p2.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 46 | — |
| `bigband.vs-filia.p1.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 46 | — |
| `bigband.vs-filia.p1.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 46 | — |
| `bigband.vs-filia.p2.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 46 | — |
| `bigband.vs-filia.p2.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 46 | — |
| `fukua.vs-fukua.p1.s-superfireball.super.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p1.s-superfireball.super.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p2.s-superfireball.super.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p2.s-superfireball.super.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p1.s-superfireball.super.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p1.s-superfireball.super.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p2.s-superfireball.super.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p2.s-superfireball.super.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p1.s-blackpol.super.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p1.s-blackpol.super.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p2.s-blackpol.super.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p2.s-blackpol.super.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p1.s-blackpol.super.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p1.s-blackpol.super.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p2.s-blackpol.super.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p2.s-blackpol.super.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p1.j-fireball-l.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-fireball-l.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-l.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-l.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-l.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-l.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-l.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-l.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-fireball-m.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-fireball-m.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-m.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-m.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-m.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-m.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-m.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-m.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-fireball-h.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-fireball-h.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-h.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-fireball-h.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-h.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-fireball-h.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-h.special.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-fireball-h.special.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.s-shadowclone-l.special.r` | different | matched | Cleared | 43 | — |
| `fukua.vs-fukua.p1.s-shadowclone-l.special.l` | different | matched | Cleared | 43 | — |
| `fukua.vs-fukua.p2.s-shadowclone-l.special.r` | different | matched | Cleared | 43 | — |
| `fukua.vs-fukua.p2.s-shadowclone-l.special.l` | different | matched | Cleared | 43 | — |
| `fukua.vs-filia.p1.s-shadowclone-l.special.r` | different | matched | Cleared | 43 | — |
| `fukua.vs-filia.p1.s-shadowclone-l.special.l` | different | matched | Cleared | 43 | — |
| `fukua.vs-filia.p2.s-shadowclone-l.special.r` | different | matched | Cleared | 43 | — |
| `fukua.vs-filia.p2.s-shadowclone-l.special.l` | different | matched | Cleared | 43 | — |
| `fukua.vs-fukua.p1.s-shadowclone-l.release.r` | different | matched | Cleared | 132 | — |
| `fukua.vs-fukua.p1.s-shadowclone-l.release.l` | different | matched | Cleared | 132 | — |
| `fukua.vs-fukua.p2.s-shadowclone-l.release.r` | different | matched | Cleared | 132 | — |
| `fukua.vs-fukua.p2.s-shadowclone-l.release.l` | different | matched | Cleared | 132 | — |
| `fukua.vs-filia.p1.s-shadowclone-l.release.r` | different | matched | Cleared | 132 | — |
| `fukua.vs-filia.p1.s-shadowclone-l.release.l` | different | matched | Cleared | 132 | — |
| `fukua.vs-filia.p2.s-shadowclone-l.release.r` | different | matched | Cleared | 132 | — |
| `fukua.vs-filia.p2.s-shadowclone-l.release.l` | different | matched | Cleared | 132 | — |
| `fukua.vs-fukua.p1.s-shadowclone-m.special.r` | different | matched | Cleared | 54 | — |
| `fukua.vs-fukua.p1.s-shadowclone-m.special.l` | different | matched | Cleared | 54 | — |
| `fukua.vs-fukua.p2.s-shadowclone-m.special.r` | different | matched | Cleared | 54 | — |
| `fukua.vs-fukua.p2.s-shadowclone-m.special.l` | different | matched | Cleared | 54 | — |
| `fukua.vs-filia.p1.s-shadowclone-m.special.r` | different | matched | Cleared | 54 | — |
| `fukua.vs-filia.p1.s-shadowclone-m.special.l` | different | matched | Cleared | 54 | — |
| `fukua.vs-filia.p2.s-shadowclone-m.special.r` | different | matched | Cleared | 54 | — |
| `fukua.vs-filia.p2.s-shadowclone-m.special.l` | different | matched | Cleared | 54 | — |
| `fukua.vs-fukua.p1.s-shadowclone-m.release.r` | different | matched | Cleared | 144 | — |
| `fukua.vs-fukua.p1.s-shadowclone-m.release.l` | different | matched | Cleared | 144 | — |
| `fukua.vs-fukua.p2.s-shadowclone-m.release.r` | different | matched | Cleared | 144 | — |
| `fukua.vs-fukua.p2.s-shadowclone-m.release.l` | different | matched | Cleared | 144 | — |
| `fukua.vs-filia.p1.s-shadowclone-m.release.r` | different | matched | Cleared | 144 | — |
| `fukua.vs-filia.p1.s-shadowclone-m.release.l` | different | matched | Cleared | 144 | — |
| `fukua.vs-filia.p2.s-shadowclone-m.release.r` | different | matched | Cleared | 144 | — |
| `fukua.vs-filia.p2.s-shadowclone-m.release.l` | different | matched | Cleared | 144 | — |
| `fukua.vs-fukua.p1.s-shadowclone-h.release.r` | different | matched | Cleared | 145 | — |
| `fukua.vs-fukua.p1.s-shadowclone-h.release.l` | different | matched | Cleared | 145 | — |
| `fukua.vs-fukua.p2.s-shadowclone-h.release.r` | different | matched | Cleared | 145 | — |
| `fukua.vs-fukua.p2.s-shadowclone-h.release.l` | different | matched | Cleared | 145 | — |
| `fukua.vs-filia.p1.s-shadowclone-h.release.r` | different | matched | Cleared | 145 | — |
| `fukua.vs-filia.p1.s-shadowclone-h.release.l` | different | matched | Cleared | 145 | — |
| `fukua.vs-filia.p2.s-shadowclone-h.release.r` | different | matched | Cleared | 145 | — |
| `fukua.vs-filia.p2.s-shadowclone-h.release.l` | different | matched | Cleared | 145 | — |
| `fukua.vs-fukua.p1.j-superfireball-l-h-3buttons-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-superfireball-l-h-3buttons-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-l-h-3buttons-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-l-h-3buttons-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-l-h-3buttons-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-l-h-3buttons-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-l-h-3buttons-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-l-h-3buttons-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-superfireball-l-m-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-superfireball-l-m-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-l-m-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-l-m-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-l-m-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-l-m-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-l-m-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-l-m-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-superfireball-m-h-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.j-superfireball-m-h-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-m-h-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p2.j-superfireball-m-h-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-m-h-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p1.j-superfireball-m-h-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-m-h-below.meter.r` | different | matched | Cleared | 14 | — |
| `fukua.vs-filia.p2.j-superfireball-m-h-below.meter.l` | different | matched | Cleared | 14 | — |
| `fukua.vs-fukua.p1.s-superfireball-min.meter.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p1.s-superfireball-min.meter.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p2.s-superfireball-min.meter.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p2.s-superfireball-min.meter.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p1.s-superfireball-min.meter.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p1.s-superfireball-min.meter.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p2.s-superfireball-min.meter.r` | different | matched | Cleared | 59 | — |
| `fukua.vs-filia.p2.s-superfireball-min.meter.l` | different | matched | Cleared | 59 | — |
| `fukua.vs-fukua.p1.s-superfireball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-fukua.p1.s-superfireball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-fukua.p2.s-superfireball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-fukua.p2.s-superfireball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-filia.p1.s-superfireball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-filia.p1.s-superfireball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-filia.p2.s-superfireball-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-filia.p2.s-superfireball-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `fukua.vs-fukua.p1.s-blackpol-min.meter.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p1.s-blackpol-min.meter.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p2.s-blackpol-min.meter.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p2.s-blackpol-min.meter.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p1.s-blackpol-min.meter.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p1.s-blackpol-min.meter.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p2.s-blackpol-min.meter.r` | different | matched | Cleared | 109 | — |
| `fukua.vs-filia.p2.s-blackpol-min.meter.l` | different | matched | Cleared | 109 | — |
| `fukua.vs-fukua.p1.s-blackpol-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-fukua.p1.s-blackpol-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-fukua.p2.s-blackpol-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-fukua.p2.s-blackpol-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-filia.p1.s-blackpol-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-filia.p1.s-blackpol-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-filia.p2.s-blackpol-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `fukua.vs-filia.p2.s-blackpol-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `eliza.vs-eliza.p1.s-lp.block.r` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-eliza.p1.s-lp.block.l` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-eliza.p2.s-lp.block.r` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-eliza.p2.s-lp.block.l` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-filia.p1.s-lp.block.r` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-filia.p1.s-lp.block.l` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-filia.p2.s-lp.block.r` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-filia.p2.s-lp.block.l` | different | unreached | Cleared, still open | 34 | — |
| `eliza.vs-eliza.p1.s-blooddp-h.special.r` | different | matched | Cleared | 22 | — |
| `eliza.vs-eliza.p1.s-blooddp-h.special.l` | different | matched | Cleared | 22 | — |
| `eliza.vs-eliza.p2.s-blooddp-h.special.r` | different | matched | Cleared | 22 | — |
| `eliza.vs-eliza.p2.s-blooddp-h.special.l` | different | matched | Cleared | 22 | — |
| `eliza.vs-filia.p1.s-blooddp-h.special.r` | different | matched | Cleared | 22 | — |
| `eliza.vs-filia.p1.s-blooddp-h.special.l` | different | matched | Cleared | 22 | — |
| `eliza.vs-filia.p2.s-blooddp-h.special.r` | different | matched | Cleared | 22 | — |
| `eliza.vs-filia.p2.s-blooddp-h.special.l` | different | matched | Cleared | 22 | — |
| `eliza.vs-eliza.p1.s-blooddp-h.release.r` | different | matched | Cleared | 112 | — |
| `eliza.vs-eliza.p1.s-blooddp-h.release.l` | different | matched | Cleared | 112 | — |
| `eliza.vs-eliza.p2.s-blooddp-h.release.r` | different | matched | Cleared | 112 | — |
| `eliza.vs-eliza.p2.s-blooddp-h.release.l` | different | matched | Cleared | 112 | — |
| `eliza.vs-filia.p1.s-blooddp-h.release.r` | different | matched | Cleared | 112 | — |
| `eliza.vs-filia.p1.s-blooddp-h.release.l` | different | matched | Cleared | 112 | — |
| `eliza.vs-filia.p2.s-blooddp-h.release.r` | different | matched | Cleared | 112 | — |
| `eliza.vs-filia.p2.s-blooddp-h.release.l` | different | matched | Cleared | 112 | — |
| `eliza.vs-eliza.p1.s-servantsummon-h.special.r` | different | matched | Cleared | 43 | — |
| `eliza.vs-eliza.p1.s-servantsummon-h.special.l` | different | matched | Cleared | 43 | — |
| `eliza.vs-eliza.p2.s-servantsummon-h.special.r` | different | matched | Cleared | 43 | — |
| `eliza.vs-eliza.p2.s-servantsummon-h.special.l` | different | matched | Cleared | 43 | — |
| `eliza.vs-filia.p1.s-servantsummon-h.special.r` | different | matched | Cleared | 43 | — |
| `eliza.vs-filia.p1.s-servantsummon-h.special.l` | different | matched | Cleared | 43 | — |
| `eliza.vs-filia.p2.s-servantsummon-h.special.r` | different | matched | Cleared | 43 | — |
| `eliza.vs-filia.p2.s-servantsummon-h.special.l` | different | matched | Cleared | 43 | — |
| `eliza.vs-eliza.p1.s-servantsummon-h.release.r` | different | matched | Cleared | 133 | — |
| `eliza.vs-eliza.p1.s-servantsummon-h.release.l` | different | matched | Cleared | 133 | — |
| `eliza.vs-eliza.p2.s-servantsummon-h.release.r` | different | matched | Cleared | 133 | — |
| `eliza.vs-eliza.p2.s-servantsummon-h.release.l` | different | matched | Cleared | 133 | — |
| `eliza.vs-filia.p1.s-servantsummon-h.release.r` | different | matched | Cleared | 133 | — |
| `eliza.vs-filia.p1.s-servantsummon-h.release.l` | different | matched | Cleared | 133 | — |
| `eliza.vs-filia.p2.s-servantsummon-h.release.r` | different | matched | Cleared | 133 | — |
| `eliza.vs-filia.p2.s-servantsummon-h.release.l` | different | matched | Cleared | 133 | — |
| `beowulf.vs-beowulf.p1.j-lp.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.j-lp.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.j-lp.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.j-lp.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.j-lk.block.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p1.j-lk.block.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p2.j-lk.block.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p2.j-lk.block.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p1.j-mp.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.j-mp.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.j-mp.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.j-mp.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.j-mk.block.r` | different | different | Later | 38 | 58 |
| `beowulf.vs-beowulf.p1.j-mk.block.l` | different | different | Later | 38 | 58 |
| `beowulf.vs-beowulf.p2.j-mk.block.r` | different | different | Later | 38 | 58 |
| `beowulf.vs-beowulf.p2.j-mk.block.l` | different | different | Later | 38 | 58 |
| `beowulf.vs-beowulf.p1.j-hp.block.r` | different | matched | Cleared | 42 | — |
| `beowulf.vs-beowulf.p1.j-hp.block.l` | different | matched | Cleared | 42 | — |
| `beowulf.vs-beowulf.p2.j-hp.block.r` | different | matched | Cleared | 42 | — |
| `beowulf.vs-beowulf.p2.j-hp.block.l` | different | matched | Cleared | 42 | — |
| `beowulf.vs-beowulf.p1.j-d-hk.close.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p1.j-d-hk.close.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p2.j-d-hk.close.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p2.j-d-hk.close.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-filia.p1.j-d-hk.close.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-filia.p1.j-d-hk.close.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-filia.p2.j-d-hk.close.r` | different | matched | Cleared | 31 | — |
| `beowulf.vs-filia.p2.j-d-hk.close.l` | different | matched | Cleared | 31 | — |
| `beowulf.vs-beowulf.p1.j-d-hk.block.r` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p1.j-d-hk.block.l` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p2.j-d-hk.block.r` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p2.j-d-hk.block.l` | different | matched | Cleared | 29 | — |
| `beowulf.vs-filia.p1.j-d-hk.block.r` | different | unreached | Cleared, still open | 29 | — |
| `beowulf.vs-filia.p1.j-d-hk.block.l` | different | unreached | Cleared, still open | 29 | — |
| `beowulf.vs-filia.p2.j-d-hk.block.r` | different | unreached | Cleared, still open | 29 | — |
| `beowulf.vs-filia.p2.j-d-hk.block.l` | different | unreached | Cleared, still open | 29 | — |
| `beowulf.vs-beowulf.p1.j-hk.block.r` | different | matched | Cleared | 45 | — |
| `beowulf.vs-beowulf.p1.j-hk.block.l` | different | matched | Cleared | 45 | — |
| `beowulf.vs-beowulf.p2.j-hk.block.r` | different | matched | Cleared | 45 | — |
| `beowulf.vs-beowulf.p2.j-hk.block.l` | different | matched | Cleared | 45 | — |
| `beowulf.vs-beowulf.p1.c-lp.block.r` | different | matched | Cleared | 20 | — |
| `beowulf.vs-beowulf.p1.c-lp.block.l` | different | matched | Cleared | 20 | — |
| `beowulf.vs-beowulf.p2.c-lp.block.r` | different | matched | Cleared | 20 | — |
| `beowulf.vs-beowulf.p2.c-lp.block.l` | different | matched | Cleared | 20 | — |
| `beowulf.vs-beowulf.p1.s-lp.block.r` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p1.s-lp.block.l` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p2.s-lp.block.r` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p2.s-lp.block.l` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p1.c-lk.block.r` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p1.c-lk.block.l` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p2.c-lk.block.r` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p2.c-lk.block.l` | different | matched | Cleared | 21 | — |
| `beowulf.vs-beowulf.p1.s-lk.block.r` | different | matched | Cleared | 25 | — |
| `beowulf.vs-beowulf.p1.s-lk.block.l` | different | matched | Cleared | 25 | — |
| `beowulf.vs-beowulf.p2.s-lk.block.r` | different | matched | Cleared | 25 | — |
| `beowulf.vs-beowulf.p2.s-lk.block.l` | different | matched | Cleared | 25 | — |
| `beowulf.vs-beowulf.p1.c-mp.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.c-mp.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.c-mp.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.c-mp.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.s-mp.block.r` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p1.s-mp.block.l` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p2.s-mp.block.r` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p2.s-mp.block.l` | different | matched | Cleared | 29 | — |
| `beowulf.vs-beowulf.p1.c-mk.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.c-mk.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.c-mk.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.c-mk.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.s-mk.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.s-mk.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.s-mk.block.r` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p2.s-mk.block.l` | different | matched | Cleared | 30 | — |
| `beowulf.vs-beowulf.p1.c-hp.block.r` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p1.c-hp.block.l` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p2.c-hp.block.r` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p2.c-hp.block.l` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p1.s-hp.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.s-hp.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.s-hp.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.s-hp.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.c-hk.block.r` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p1.c-hk.block.l` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p2.c-hk.block.r` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p2.c-hk.block.l` | different | matched | Cleared | 36 | — |
| `beowulf.vs-beowulf.p1.s-hk.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.s-hk.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.s-hk.block.r` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p2.s-hk.block.l` | different | matched | Cleared | 39 | — |
| `beowulf.vs-beowulf.p1.s-organicarm.super.r` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p1.s-organicarm.super.l` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p2.s-organicarm.super.r` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p2.s-organicarm.super.l` | different | different | Later | 82 | 134 |
| `beowulf.vs-filia.p1.s-organicarm.super.r` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p1.s-organicarm.super.l` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p2.s-organicarm.super.r` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p2.s-organicarm.super.l` | different | different | Later | 132 | 134 |
| `beowulf.vs-beowulf.p1.s-chairtoss-l.special.r` | different | matched | Cleared | 37 | — |
| `beowulf.vs-beowulf.p1.s-chairtoss-l.special.l` | different | matched | Cleared | 37 | — |
| `beowulf.vs-beowulf.p2.s-chairtoss-l.special.r` | different | matched | Cleared | 37 | — |
| `beowulf.vs-beowulf.p2.s-chairtoss-l.special.l` | different | matched | Cleared | 37 | — |
| `beowulf.vs-beowulf.p1.s-chairtoss-l.release.r` | different | matched | Cleared | 127 | — |
| `beowulf.vs-beowulf.p1.s-chairtoss-l.release.l` | different | matched | Cleared | 127 | — |
| `beowulf.vs-beowulf.p2.s-chairtoss-l.release.r` | different | matched | Cleared | 127 | — |
| `beowulf.vs-beowulf.p2.s-chairtoss-l.release.l` | different | matched | Cleared | 127 | — |
| `beowulf.vs-beowulf.p1.s-organicarm-min.meter.r` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p1.s-organicarm-min.meter.l` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p2.s-organicarm-min.meter.r` | different | different | Later | 82 | 134 |
| `beowulf.vs-beowulf.p2.s-organicarm-min.meter.l` | different | different | Later | 82 | 134 |
| `beowulf.vs-filia.p1.s-organicarm-min.meter.r` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p1.s-organicarm-min.meter.l` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p2.s-organicarm-min.meter.r` | different | different | Later | 131 | 134 |
| `beowulf.vs-filia.p2.s-organicarm-min.meter.l` | different | different | Later | 132 | 134 |
| `beowulf.vs-beowulf.p1.j-d-hk-descent-block.contact.r` | different | matched | Cleared | 52 | — |
| `beowulf.vs-beowulf.p1.j-d-hk-descent-block.contact.l` | different | matched | Cleared | 52 | — |
| `beowulf.vs-beowulf.p2.j-d-hk-descent-block.contact.r` | different | matched | Cleared | 52 | — |
| `beowulf.vs-beowulf.p2.j-d-hk-descent-block.contact.l` | different | matched | Cleared | 52 | — |
| `robofortune.vs-robofortune.p1.j-lp.close.r` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p1.j-lp.close.l` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p2.j-lp.close.r` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p2.j-lp.close.l` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p1.j-lk.close.r` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p1.j-lk.close.l` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p2.j-lk.close.r` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p2.j-lk.close.l` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p1.j-mp.close.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.j-mp.close.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.j-mp.close.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.j-mp.close.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.j-mk.close.r` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p1.j-mk.close.l` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p2.j-mk.close.r` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p2.j-mk.close.l` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p1.j-hp.close.r` | different | matched | Cleared | 36 | — |
| `robofortune.vs-robofortune.p1.j-hp.close.l` | different | matched | Cleared | 36 | — |
| `robofortune.vs-robofortune.p2.j-hp.close.r` | different | matched | Cleared | 36 | — |
| `robofortune.vs-robofortune.p2.j-hp.close.l` | different | matched | Cleared | 36 | — |
| `robofortune.vs-robofortune.p1.c-mk.close.r` | different | matched | Cleared | 17 | — |
| `robofortune.vs-robofortune.p1.c-mk.close.l` | different | matched | Cleared | 17 | — |
| `robofortune.vs-robofortune.p2.c-mk.close.r` | different | matched | Cleared | 17 | — |
| `robofortune.vs-robofortune.p2.c-mk.close.l` | different | matched | Cleared | 17 | — |
| `robofortune.vs-robofortune.p1.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.c-hp.close.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.c-hp.close.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.c-hk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-robofortune.p1.c-hk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-robofortune.p2.c-hk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-robofortune.p2.c-hk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-filia.p1.c-hk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-filia.p1.c-hk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-filia.p2.c-hk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-filia.p2.c-hk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `robofortune.vs-robofortune.p1.s-hk.close.r` | different | different | Later | 26 | 45 |
| `robofortune.vs-robofortune.p1.s-hk.close.l` | different | different | Later | 26 | 45 |
| `robofortune.vs-robofortune.p2.s-hk.close.r` | different | different | Later | 26 | 45 |
| `robofortune.vs-robofortune.p2.s-hk.close.l` | different | different | Later | 26 | 45 |
| `robofortune.vs-robofortune.p1.s-superlaser.super.r` | different | matched | Cleared | 143 | — |
| `robofortune.vs-robofortune.p1.s-superlaser.super.l` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-robofortune.p2.s-superlaser.super.r` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-robofortune.p2.s-superlaser.super.l` | different | matched | Cleared | 143 | — |
| `robofortune.vs-filia.p1.s-superlaser.super.r` | different | matched | Cleared | 143 | — |
| `robofortune.vs-filia.p1.s-superlaser.super.l` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-filia.p2.s-superlaser.super.r` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-filia.p2.s-superlaser.super.l` | different | matched | Cleared | 143 | — |
| `robofortune.vs-robofortune.p1.s-laser-l.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.s-laser-l.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.s-laser-l.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.s-laser-l.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p1.s-laser-l.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p1.s-laser-l.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p2.s-laser-l.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p2.s-laser-l.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.s-laser-l.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p1.s-laser-l.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p2.s-laser-l.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p2.s-laser-l.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p1.s-laser-l.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p1.s-laser-l.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p2.s-laser-l.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p2.s-laser-l.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p1.s-laser-m.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.s-laser-m.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.s-laser-m.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.s-laser-m.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p1.s-laser-m.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p1.s-laser-m.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p2.s-laser-m.special.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p2.s-laser-m.special.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.s-laser-m.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p1.s-laser-m.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p2.s-laser-m.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p2.s-laser-m.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p1.s-laser-m.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p1.s-laser-m.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p2.s-laser-m.release.r` | different | matched | Cleared | 114 | — |
| `robofortune.vs-filia.p2.s-laser-m.release.l` | different | matched | Cleared | 114 | — |
| `robofortune.vs-robofortune.p1.s-laser-h.special.r` | different | matched | Cleared | 31 | — |
| `robofortune.vs-robofortune.p1.s-laser-h.special.l` | different | matched | Cleared | 31 | — |
| `robofortune.vs-robofortune.p2.s-laser-h.special.r` | different | matched | Cleared | 31 | — |
| `robofortune.vs-robofortune.p2.s-laser-h.special.l` | different | matched | Cleared | 31 | — |
| `robofortune.vs-filia.p1.s-laser-h.special.r` | different | matched | Cleared | 31 | — |
| `robofortune.vs-filia.p1.s-laser-h.special.l` | different | matched | Cleared | 31 | — |
| `robofortune.vs-filia.p2.s-laser-h.special.r` | different | matched | Cleared | 31 | — |
| `robofortune.vs-filia.p2.s-laser-h.special.l` | different | matched | Cleared | 31 | — |
| `robofortune.vs-robofortune.p1.s-laser-h.release.r` | different | matched | Cleared | 121 | — |
| `robofortune.vs-robofortune.p1.s-laser-h.release.l` | different | matched | Cleared | 121 | — |
| `robofortune.vs-robofortune.p2.s-laser-h.release.r` | different | matched | Cleared | 121 | — |
| `robofortune.vs-robofortune.p2.s-laser-h.release.l` | different | matched | Cleared | 121 | — |
| `robofortune.vs-filia.p1.s-laser-h.release.r` | different | matched | Cleared | 121 | — |
| `robofortune.vs-filia.p1.s-laser-h.release.l` | different | matched | Cleared | 121 | — |
| `robofortune.vs-filia.p2.s-laser-h.release.r` | different | matched | Cleared | 121 | — |
| `robofortune.vs-filia.p2.s-laser-h.release.l` | different | matched | Cleared | 121 | — |
| `robofortune.vs-robofortune.p1.s-superlaser-min.meter.r` | different | matched | Cleared | 143 | — |
| `robofortune.vs-robofortune.p1.s-superlaser-min.meter.l` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-robofortune.p2.s-superlaser-min.meter.r` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-robofortune.p2.s-superlaser-min.meter.l` | different | matched | Cleared | 143 | — |
| `robofortune.vs-filia.p1.s-superlaser-min.meter.r` | different | matched | Cleared | 143 | — |
| `robofortune.vs-filia.p1.s-superlaser-min.meter.l` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-filia.p2.s-superlaser-min.meter.r` | different | unreached | Cleared, still open | 143 | — |
| `robofortune.vs-filia.p2.s-superlaser-min.meter.l` | different | matched | Cleared | 143 | — |
| `robofortune.vs-robofortune.p1.s-superlaser-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p1.s-superlaser-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p2.s-superlaser-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p2.s-superlaser-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p1.s-superlaser-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p1.s-superlaser-below.meter.l` | different | unsupported | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p2.s-superlaser-below.meter.r` | different | unsupported | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p2.s-superlaser-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p1.s-ironclaw-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p1.s-ironclaw-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p2.s-ironclaw-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p2.s-ironclaw-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p1.s-ironclaw-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p1.s-ironclaw-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p2.s-ironclaw-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-filia.p2.s-ironclaw-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `robofortune.vs-robofortune.p1.s-mk-to-s-hk.cancel.r` | different | different | Later | 52 | 71 |
| `robofortune.vs-robofortune.p1.s-mk-to-s-hk.cancel.l` | different | different | Later | 52 | 71 |
| `robofortune.vs-robofortune.p2.s-mk-to-s-hk.cancel.r` | different | different | Later | 52 | 71 |
| `robofortune.vs-robofortune.p2.s-mk-to-s-hk.cancel.l` | different | different | Later | 52 | 71 |
| `robofortune.vs-robofortune.p1.c-lk-to-c-mk.cancel.r` | different | matched | Cleared | 33 | — |
| `robofortune.vs-robofortune.p1.c-lk-to-c-mk.cancel.l` | different | matched | Cleared | 33 | — |
| `robofortune.vs-robofortune.p2.c-lk-to-c-mk.cancel.r` | different | matched | Cleared | 33 | — |
| `robofortune.vs-robofortune.p2.c-lk-to-c-mk.cancel.l` | different | matched | Cleared | 33 | — |
| `robofortune.vs-robofortune.p1.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 39 | — |
| `robofortune.vs-robofortune.p1.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 39 | — |
| `robofortune.vs-robofortune.p2.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 39 | — |
| `robofortune.vs-robofortune.p2.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 39 | — |
| `robofortune.vs-robofortune.p1.c-mk-to-c-hk.cancel.r` | different | unreached | Cleared, still open | 17 | — |
| `robofortune.vs-robofortune.p1.c-mk-to-c-hk.cancel.l` | different | unreached | Cleared, still open | 17 | — |
| `robofortune.vs-robofortune.p2.c-mk-to-c-hk.cancel.r` | different | unreached | Cleared, still open | 17 | — |
| `robofortune.vs-robofortune.p2.c-mk-to-c-hk.cancel.l` | different | unreached | Cleared, still open | 17 | — |
| `robofortune.vs-robofortune.p1.j-lp-to-j-mp.cancel.r` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p1.j-lp-to-j-mp.cancel.l` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p2.j-lp-to-j-mp.cancel.r` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p2.j-lp-to-j-mp.cancel.l` | different | matched | Cleared | 19 | — |
| `robofortune.vs-robofortune.p1.j-lk-to-j-mk.cancel.r` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p1.j-lk-to-j-mk.cancel.l` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p2.j-lk-to-j-mk.cancel.r` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p2.j-lk-to-j-mk.cancel.l` | different | matched | Cleared | 20 | — |
| `robofortune.vs-robofortune.p1.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p1.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 24 | — |
| `robofortune.vs-robofortune.p2.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 24 | — |
| `robofortune.vs-filia.p1.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `robofortune.vs-filia.p1.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
| `robofortune.vs-filia.p2.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `robofortune.vs-filia.p2.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
| `robofortune.vs-robofortune.p1.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p1.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p2.j-mk-to-j-hk.cancel.r` | different | matched | Cleared | 22 | — |
| `robofortune.vs-robofortune.p2.j-mk-to-j-hk.cancel.l` | different | matched | Cleared | 22 | — |
| `annie.vs-annie.p1.s-f-hp.block.r` | different | unreached | Cleared, still open | 161 | — |
| `annie.vs-annie.p1.s-f-hp.block.l` | different | unreached | Cleared, still open | 161 | — |
| `annie.vs-annie.p2.s-f-hp.block.r` | different | unreached | Cleared, still open | 161 | — |
| `annie.vs-annie.p2.s-f-hp.block.l` | different | unreached | Cleared, still open | 161 | — |
| `annie.vs-filia.p1.s-f-hp.block.r` | different | unreached | Cleared, still open | 160 | — |
| `annie.vs-filia.p1.s-f-hp.block.l` | different | unreached | Cleared, still open | 160 | — |
| `annie.vs-filia.p2.s-f-hp.block.r` | different | unreached | Cleared, still open | 160 | — |
| `annie.vs-filia.p2.s-f-hp.block.l` | different | unreached | Cleared, still open | 160 | — |
| `annie.vs-annie.p1.s-hp.block.r` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-annie.p1.s-hp.block.l` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-annie.p2.s-hp.block.r` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-annie.p2.s-hp.block.l` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-filia.p1.s-hp.block.r` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-filia.p1.s-hp.block.l` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-filia.p2.s-hp.block.r` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-filia.p2.s-hp.block.l` | different | unreached | Cleared, still open | 67 | — |
| `annie.vs-annie.p1.s-hk.block.r` | different | unreached | Cleared, still open | 70 | — |
| `annie.vs-annie.p1.s-hk.block.l` | different | unreached | Cleared, still open | 70 | — |
| `annie.vs-annie.p2.s-hk.block.r` | different | unreached | Cleared, still open | 70 | — |
| `annie.vs-annie.p2.s-hk.block.l` | different | unreached | Cleared, still open | 70 | — |
| `annie.vs-filia.p1.s-hk.block.r` | different | different | Later | 70 | 75 |
| `annie.vs-filia.p1.s-hk.block.l` | different | different | Later | 70 | 75 |
| `annie.vs-filia.p2.s-hk.block.r` | different | different | Later | 70 | 75 |
| `annie.vs-filia.p2.s-hk.block.l` | different | different | Later | 70 | 75 |
| `annie.vs-annie.p1.j-saganbeam.super.r` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p1.j-saganbeam.super.l` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p2.j-saganbeam.super.r` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p2.j-saganbeam.super.l` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p1.j-saganbeam.super.r` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p1.j-saganbeam.super.l` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p2.j-saganbeam.super.r` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p2.j-saganbeam.super.l` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p1.s-saganbeam-hct.super.r` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p1.s-saganbeam-hct.super.l` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p2.s-saganbeam-hct.super.r` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p2.s-saganbeam-hct.super.l` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p1.s-saganbeam-hct.super.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p1.s-saganbeam-hct.super.l` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-saganbeam-hct.super.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-saganbeam-hct.super.l` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p1.s-pillarofcreation.super.r` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p1.s-pillarofcreation.super.l` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p2.s-pillarofcreation.super.r` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p2.s-pillarofcreation.super.l` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p1.s-pillarofcreation.super.r` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p1.s-pillarofcreation.super.l` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p2.s-pillarofcreation.super.r` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p2.s-pillarofcreation.super.l` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p1.s-gravityslingshot.super.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-gravityslingshot.super.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-gravityslingshot.super.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-gravityslingshot.super.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-gravityslingshot.super.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-gravityslingshot.super.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-gravityslingshot.super.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-gravityslingshot.super.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-saganbeam.super.r` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p1.s-saganbeam.super.l` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p2.s-saganbeam.super.r` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p2.s-saganbeam.super.l` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p1.s-saganbeam.super.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p1.s-saganbeam.super.l` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-saganbeam.super.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-saganbeam.super.l` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p1.s-starpower.super.r` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p1.s-starpower.super.l` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p2.s-starpower.super.r` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p2.s-starpower.super.l` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p1.s-starpower.super.r` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p1.s-starpower.super.l` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p2.s-starpower.super.r` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p2.s-starpower.super.l` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p1.s-starpowerdeactivate.special.r` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-annie.p1.s-starpowerdeactivate.special.l` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-annie.p2.s-starpowerdeactivate.special.r` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-annie.p2.s-starpowerdeactivate.special.l` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-filia.p1.s-starpowerdeactivate.special.r` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-filia.p1.s-starpowerdeactivate.special.l` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-filia.p2.s-starpowerdeactivate.special.r` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-filia.p2.s-starpowerdeactivate.special.l` | different | unreached | Cleared, still open | 48 | — |
| `annie.vs-annie.p1.s-crescentcut-h-hct.special.r` | different | matched | Cleared | 100 | — |
| `annie.vs-annie.p1.s-crescentcut-h-hct.special.l` | different | matched | Cleared | 100 | — |
| `annie.vs-annie.p2.s-crescentcut-h-hct.special.r` | different | matched | Cleared | 100 | — |
| `annie.vs-annie.p2.s-crescentcut-h-hct.special.l` | different | matched | Cleared | 100 | — |
| `annie.vs-filia.p1.s-crescentcut-h-hct.special.r` | different | matched | Cleared | 99 | — |
| `annie.vs-filia.p1.s-crescentcut-h-hct.special.l` | different | matched | Cleared | 99 | — |
| `annie.vs-filia.p2.s-crescentcut-h-hct.special.r` | different | matched | Cleared | 99 | — |
| `annie.vs-filia.p2.s-crescentcut-h-hct.special.l` | different | matched | Cleared | 99 | — |
| `annie.vs-annie.p1.s-crescentcut-h-hct.release.r` | different | matched | Cleared | 180 | — |
| `annie.vs-annie.p1.s-crescentcut-h-hct.release.l` | different | matched | Cleared | 180 | — |
| `annie.vs-annie.p2.s-crescentcut-h-hct.release.r` | different | matched | Cleared | 180 | — |
| `annie.vs-annie.p2.s-crescentcut-h-hct.release.l` | different | matched | Cleared | 180 | — |
| `annie.vs-filia.p1.s-crescentcut-h-hct.release.r` | different | matched | Cleared | 179 | — |
| `annie.vs-filia.p1.s-crescentcut-h-hct.release.l` | different | matched | Cleared | 179 | — |
| `annie.vs-filia.p2.s-crescentcut-h-hct.release.r` | different | matched | Cleared | 179 | — |
| `annie.vs-filia.p2.s-crescentcut-h-hct.release.l` | different | matched | Cleared | 179 | — |
| `annie.vs-annie.p1.s-crescentcut-m-hct.special.r` | different | matched | Cleared | 73 | — |
| `annie.vs-annie.p1.s-crescentcut-m-hct.special.l` | different | matched | Cleared | 73 | — |
| `annie.vs-annie.p2.s-crescentcut-m-hct.special.r` | different | matched | Cleared | 73 | — |
| `annie.vs-annie.p2.s-crescentcut-m-hct.special.l` | different | matched | Cleared | 73 | — |
| `annie.vs-filia.p1.s-crescentcut-m-hct.special.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p1.s-crescentcut-m-hct.special.l` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-crescentcut-m-hct.special.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-crescentcut-m-hct.special.l` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p1.s-crescentcut-m-hct.release.r` | different | matched | Cleared | 163 | — |
| `annie.vs-annie.p1.s-crescentcut-m-hct.release.l` | different | matched | Cleared | 163 | — |
| `annie.vs-annie.p2.s-crescentcut-m-hct.release.r` | different | matched | Cleared | 163 | — |
| `annie.vs-annie.p2.s-crescentcut-m-hct.release.l` | different | matched | Cleared | 163 | — |
| `annie.vs-filia.p1.s-crescentcut-m-hct.release.r` | different | matched | Cleared | 162 | — |
| `annie.vs-filia.p1.s-crescentcut-m-hct.release.l` | different | matched | Cleared | 162 | — |
| `annie.vs-filia.p2.s-crescentcut-m-hct.release.r` | different | matched | Cleared | 162 | — |
| `annie.vs-filia.p2.s-crescentcut-m-hct.release.l` | different | matched | Cleared | 162 | — |
| `annie.vs-annie.p1.s-crescentcut-h.special.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-crescentcut-h.special.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-crescentcut-h.special.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-crescentcut-h.special.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-crescentcut-h.special.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-crescentcut-h.special.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-crescentcut-h.special.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-crescentcut-h.special.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-crescentcut-h.release.r` | different | matched | Cleared | 177 | — |
| `annie.vs-annie.p1.s-crescentcut-h.release.l` | different | matched | Cleared | 177 | — |
| `annie.vs-annie.p2.s-crescentcut-h.release.r` | different | matched | Cleared | 177 | — |
| `annie.vs-annie.p2.s-crescentcut-h.release.l` | different | matched | Cleared | 177 | — |
| `annie.vs-filia.p1.s-crescentcut-h.release.r` | different | matched | Cleared | 176 | — |
| `annie.vs-filia.p1.s-crescentcut-h.release.l` | different | matched | Cleared | 176 | — |
| `annie.vs-filia.p2.s-crescentcut-h.release.r` | different | matched | Cleared | 176 | — |
| `annie.vs-filia.p2.s-crescentcut-h.release.l` | different | matched | Cleared | 176 | — |
| `annie.vs-annie.p1.s-crescentcut-m.special.r` | different | matched | Cleared | 71 | — |
| `annie.vs-annie.p1.s-crescentcut-m.special.l` | different | matched | Cleared | 71 | — |
| `annie.vs-annie.p2.s-crescentcut-m.special.r` | different | matched | Cleared | 71 | — |
| `annie.vs-annie.p2.s-crescentcut-m.special.l` | different | matched | Cleared | 71 | — |
| `annie.vs-filia.p1.s-crescentcut-m.special.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p1.s-crescentcut-m.special.l` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-crescentcut-m.special.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-crescentcut-m.special.l` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p1.s-crescentcut-m.release.r` | different | matched | Cleared | 160 | — |
| `annie.vs-annie.p1.s-crescentcut-m.release.l` | different | matched | Cleared | 160 | — |
| `annie.vs-annie.p2.s-crescentcut-m.release.r` | different | matched | Cleared | 160 | — |
| `annie.vs-annie.p2.s-crescentcut-m.release.l` | different | matched | Cleared | 160 | — |
| `annie.vs-filia.p1.s-crescentcut-m.release.r` | different | matched | Cleared | 160 | — |
| `annie.vs-filia.p1.s-crescentcut-m.release.l` | different | matched | Cleared | 159 | — |
| `annie.vs-filia.p2.s-crescentcut-m.release.r` | different | matched | Cleared | 159 | — |
| `annie.vs-filia.p2.s-crescentcut-m.release.l` | different | matched | Cleared | 160 | — |
| `annie.vs-annie.p1.s-northknuckle-h.special.r` | different | matched | Cleared | 42 | — |
| `annie.vs-annie.p1.s-northknuckle-h.special.l` | different | matched | Cleared | 42 | — |
| `annie.vs-annie.p2.s-northknuckle-h.special.r` | different | matched | Cleared | 42 | — |
| `annie.vs-annie.p2.s-northknuckle-h.special.l` | different | matched | Cleared | 42 | — |
| `annie.vs-filia.p1.s-northknuckle-h.special.r` | different | matched | Cleared | 43 | — |
| `annie.vs-filia.p1.s-northknuckle-h.special.l` | different | matched | Cleared | 43 | — |
| `annie.vs-filia.p2.s-northknuckle-h.special.r` | different | matched | Cleared | 43 | — |
| `annie.vs-filia.p2.s-northknuckle-h.special.l` | different | matched | Cleared | 43 | — |
| `annie.vs-annie.p1.s-northknuckle-h.release.r` | different | matched | Cleared | 128 | — |
| `annie.vs-annie.p1.s-northknuckle-h.release.l` | different | matched | Cleared | 127 | — |
| `annie.vs-annie.p2.s-northknuckle-h.release.r` | different | matched | Cleared | 127 | — |
| `annie.vs-annie.p2.s-northknuckle-h.release.l` | different | matched | Cleared | 128 | — |
| `annie.vs-filia.p1.s-northknuckle-h.release.r` | different | matched | Cleared | 128 | — |
| `annie.vs-filia.p1.s-northknuckle-h.release.l` | different | matched | Cleared | 128 | — |
| `annie.vs-filia.p2.s-northknuckle-h.release.r` | different | matched | Cleared | 128 | — |
| `annie.vs-filia.p2.s-northknuckle-h.release.l` | different | matched | Cleared | 128 | — |
| `annie.vs-annie.p1.j-saganbeam-min.meter.r` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p1.j-saganbeam-min.meter.l` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p2.j-saganbeam-min.meter.r` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p2.j-saganbeam-min.meter.l` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p1.j-saganbeam-min.meter.r` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p1.j-saganbeam-min.meter.l` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p2.j-saganbeam-min.meter.r` | different | matched | Cleared | 79 | — |
| `annie.vs-filia.p2.j-saganbeam-min.meter.l` | different | matched | Cleared | 79 | — |
| `annie.vs-annie.p1.j-saganbeam-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p1.j-saganbeam-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.j-saganbeam-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.j-saganbeam-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.j-saganbeam-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.j-saganbeam-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.j-saganbeam-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.j-saganbeam-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p1.s-saganbeam-hct-min.meter.r` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p1.s-saganbeam-hct-min.meter.l` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p2.s-saganbeam-hct-min.meter.r` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p2.s-saganbeam-hct-min.meter.l` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p1.s-saganbeam-hct-min.meter.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p1.s-saganbeam-hct-min.meter.l` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-saganbeam-hct-min.meter.r` | different | matched | Cleared | 72 | — |
| `annie.vs-filia.p2.s-saganbeam-hct-min.meter.l` | different | matched | Cleared | 72 | — |
| `annie.vs-annie.p1.s-saganbeam-hct-below.meter.r` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-annie.p1.s-saganbeam-hct-below.meter.l` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-annie.p2.s-saganbeam-hct-below.meter.r` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-annie.p2.s-saganbeam-hct-below.meter.l` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-filia.p1.s-saganbeam-hct-below.meter.r` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-filia.p1.s-saganbeam-hct-below.meter.l` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-filia.p2.s-saganbeam-hct-below.meter.r` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-filia.p2.s-saganbeam-hct-below.meter.l` | different | unreached | Cleared, still open | 8 | — |
| `annie.vs-annie.p1.s-pillarofcreation-min.meter.r` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p1.s-pillarofcreation-min.meter.l` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p2.s-pillarofcreation-min.meter.r` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p2.s-pillarofcreation-min.meter.l` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p1.s-pillarofcreation-min.meter.r` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p1.s-pillarofcreation-min.meter.l` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p2.s-pillarofcreation-min.meter.r` | different | matched | Cleared | 74 | — |
| `annie.vs-filia.p2.s-pillarofcreation-min.meter.l` | different | matched | Cleared | 74 | — |
| `annie.vs-annie.p1.s-pillarofcreation-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p1.s-pillarofcreation-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.s-pillarofcreation-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.s-pillarofcreation-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.s-pillarofcreation-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.s-pillarofcreation-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.s-pillarofcreation-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.s-pillarofcreation-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p1.s-gravityslingshot-min.meter.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-gravityslingshot-min.meter.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-gravityslingshot-min.meter.r` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p2.s-gravityslingshot-min.meter.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-gravityslingshot-min.meter.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p1.s-gravityslingshot-min.meter.l` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-gravityslingshot-min.meter.r` | different | matched | Cleared | 97 | — |
| `annie.vs-filia.p2.s-gravityslingshot-min.meter.l` | different | matched | Cleared | 97 | — |
| `annie.vs-annie.p1.s-gravityslingshot-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-gravityslingshot-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-gravityslingshot-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-gravityslingshot-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-gravityslingshot-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-gravityslingshot-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-gravityslingshot-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-gravityslingshot-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-saganbeam-min.meter.r` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p1.s-saganbeam-min.meter.l` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p2.s-saganbeam-min.meter.r` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p2.s-saganbeam-min.meter.l` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p1.s-saganbeam-min.meter.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p1.s-saganbeam-min.meter.l` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-saganbeam-min.meter.r` | different | matched | Cleared | 70 | — |
| `annie.vs-filia.p2.s-saganbeam-min.meter.l` | different | matched | Cleared | 70 | — |
| `annie.vs-annie.p1.s-saganbeam-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-saganbeam-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-saganbeam-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-saganbeam-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-saganbeam-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-saganbeam-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-saganbeam-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-saganbeam-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-meteorright-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-meteorright-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-meteorright-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p2.s-meteorright-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-meteorright-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p1.s-meteorright-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-meteorright-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-filia.p2.s-meteorright-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `annie.vs-annie.p1.s-starpower-min.meter.r` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p1.s-starpower-min.meter.l` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p2.s-starpower-min.meter.r` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p2.s-starpower-min.meter.l` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p1.s-starpower-min.meter.r` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p1.s-starpower-min.meter.l` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p2.s-starpower-min.meter.r` | different | matched | Cleared | 48 | — |
| `annie.vs-filia.p2.s-starpower-min.meter.l` | different | matched | Cleared | 48 | — |
| `annie.vs-annie.p1.s-starpower-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p1.s-starpower-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.s-starpower-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-annie.p2.s-starpower-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.s-starpower-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p1.s-starpower-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.s-starpower-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `annie.vs-filia.p2.s-starpower-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `blackdahlia.vs-blackdahlia.p1.c-lp.block.r` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-blackdahlia.p1.c-lp.block.l` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-blackdahlia.p2.c-lp.block.r` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-blackdahlia.p2.c-lp.block.l` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-filia.p1.c-lp.block.r` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-filia.p1.c-lp.block.l` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-filia.p2.c-lp.block.r` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-filia.p2.c-lp.block.l` | different | matched | Cleared | 37 | — |
| `blackdahlia.vs-blackdahlia.p1.c-lk.block.r` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-blackdahlia.p1.c-lk.block.l` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-blackdahlia.p2.c-lk.block.r` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-blackdahlia.p2.c-lk.block.l` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-filia.p1.c-lk.block.r` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-filia.p1.c-lk.block.l` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-filia.p2.c-lk.block.r` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-filia.p2.c-lk.block.l` | different | unreached | Cleared, still open | 52 | — |
| `blackdahlia.vs-blackdahlia.p1.s-mp.block.r` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-blackdahlia.p1.s-mp.block.l` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-blackdahlia.p2.s-mp.block.r` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-blackdahlia.p2.s-mp.block.l` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-filia.p1.s-mp.block.r` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-filia.p1.s-mp.block.l` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-filia.p2.s-mp.block.r` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-filia.p2.s-mp.block.l` | different | unreached | Cleared, still open | 78 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.whiff.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.whiff.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.whiff.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.whiff.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p1.c-mk.whiff.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p1.c-mk.whiff.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p2.c-mk.whiff.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p2.c-mk.whiff.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.close.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.close.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.close.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.close.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p1.c-mk.close.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p1.c-mk.close.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p2.c-mk.close.r` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-filia.p2.c-mk.close.l` | different | matched | Cleared | 24 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-filia.p1.c-mk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-filia.p1.c-mk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-filia.p2.c-mk.block.r` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-filia.p2.c-mk.block.l` | different | unreached | Cleared, still open | 5 | — |
| `blackdahlia.vs-blackdahlia.p1.c-hp.close.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p1.c-hp.close.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p2.c-hp.close.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p2.c-hp.close.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p1.c-hp.close.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p1.c-hp.close.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p2.c-hp.close.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p2.c-hp.close.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p1.c-hp.block.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p1.c-hp.block.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p2.c-hp.block.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p2.c-hp.block.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p1.c-hp.block.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p1.c-hp.block.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p2.c-hp.block.r` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-filia.p2.c-hp.block.l` | different | matched | Cleared | 21 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons.super.r` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons.super.l` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons.super.r` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons.super.l` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons.super.r` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons.super.l` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons.super.r` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons.super.l` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh.super.r` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh.super.l` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh.super.r` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh.super.l` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh.super.r` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh.super.l` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh.super.r` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh.super.l` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload.super.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload.super.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload.super.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload.super.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p1.s-superreload.super.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p1.s-superreload.super.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p2.s-superreload.super.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p2.s-superreload.super.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade.super.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade.super.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade.super.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade.super.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade.super.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade.super.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade.super.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade.super.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-l.special.r` | different | matched | Cleared | 87 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-l.special.l` | different | matched | Cleared | 87 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-l.special.r` | different | matched | Cleared | 87 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-l.special.l` | different | matched | Cleared | 87 | — |
| `blackdahlia.vs-filia.p1.s-gunshot-l.special.r` | different | matched | Cleared | 83 | — |
| `blackdahlia.vs-filia.p1.s-gunshot-l.special.l` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-filia.p2.s-gunshot-l.special.r` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-filia.p2.s-gunshot-l.special.l` | different | matched | Cleared | 83 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-l.release.r` | different | matched | Cleared | 177 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-l.release.l` | different | matched | Cleared | 177 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-l.release.r` | different | matched | Cleared | 177 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-l.release.l` | different | matched | Cleared | 177 | — |
| `blackdahlia.vs-filia.p1.s-gunshot-l.release.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p1.s-gunshot-l.release.l` | different | matched | Cleared | 172 | — |
| `blackdahlia.vs-filia.p2.s-gunshot-l.release.r` | different | matched | Cleared | 172 | — |
| `blackdahlia.vs-filia.p2.s-gunshot-l.release.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-m.special.r` | different | matched | Cleared | 91 | — |
| `blackdahlia.vs-blackdahlia.p1.s-gunshot-m.special.l` | different | matched | Cleared | 91 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-m.special.r` | different | matched | Cleared | 91 | — |
| `blackdahlia.vs-blackdahlia.p2.s-gunshot-m.special.l` | different | matched | Cleared | 91 | — |
| `blackdahlia.vs-filia.p1.s-gunshot-m.special.l` | different | matched | Cleared | 97 | — |
| `blackdahlia.vs-filia.p2.s-gunshot-m.special.r` | different | matched | Cleared | 97 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-lp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-lp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-lp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-lp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-lp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-lp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-lp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-lp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-lp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-lp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-lp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-lp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-lp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-lp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-lp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-lp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-mp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-mp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-mp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-mp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-mp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-mp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-mp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-mp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-mp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-mp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-mp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-mp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-mp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-mp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-mp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-mp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-hp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-hp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-hp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-hp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-hp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-reload-hp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-hp.special.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-reload-hp.special.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-hp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-reload-hp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-hp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p2.s-reload-hp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-hp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p1.s-reload-hp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-hp.release.r` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-filia.p2.s-reload-hp.release.l` | different | matched | Cleared | 119 | — |
| `blackdahlia.vs-blackdahlia.p1.s-supertoss-friendlyfire-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-supertoss-friendlyfire-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-supertoss-friendlyfire-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-supertoss-friendlyfire-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-supertoss-friendlyfire-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-supertoss-friendlyfire-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-supertoss-friendlyfire-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-supertoss-friendlyfire-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-supertoss-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-supertoss-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-supertoss-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-supertoss-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-supertoss-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-supertoss-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-supertoss-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-supertoss-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons-min.meter.r` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons-min.meter.l` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons-min.meter.r` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons-min.meter.l` | different | matched | Cleared | 77 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons-min.meter.r` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons-min.meter.l` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons-min.meter.r` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons-min.meter.l` | different | matched | Cleared | 75 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-mh-3buttons-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-mh-3buttons-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-mh-3buttons-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-mh-3buttons-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lm-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lm-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lm-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lm-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lm-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lm-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lm-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lm-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh-min.meter.r` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh-min.meter.l` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh-min.meter.r` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh-min.meter.l` | different | matched | Cleared | 82 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh-min.meter.r` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh-min.meter.l` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh-min.meter.r` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh-min.meter.l` | different | matched | Cleared | 81 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbarrelkick-lh-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbarrelkick-lh-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p1.s-superbarrelkick-lh-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh-below.meter.r` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-filia.p2.s-superbarrelkick-lh-below.meter.l` | different | matched | Cleared | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload-min.meter.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload-min.meter.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload-min.meter.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload-min.meter.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p1.s-superreload-min.meter.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p1.s-superreload-min.meter.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p2.s-superreload-min.meter.r` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-filia.p2.s-superreload-min.meter.l` | different | matched | Cleared | 108 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superreload-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superreload-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-superreload-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p1.s-superreload-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-superreload-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-filia.p2.s-superreload-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade-min.meter.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade-min.meter.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade-min.meter.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade-min.meter.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade-min.meter.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade-min.meter.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade-min.meter.r` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade-min.meter.l` | different | matched | Cleared | 173 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade-below.meter.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.s-superbunnybrigade-below.meter.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade-below.meter.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p2.s-superbunnybrigade-below.meter.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade-below.meter.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p1.s-superbunnybrigade-below.meter.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade-below.meter.r` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-filia.p2.s-superbunnybrigade-below.meter.l` | different | matched | Cleared | 29 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-blackdahlia.p1.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-blackdahlia.p2.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-filia.p1.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-filia.p1.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-filia.p2.c-mp-to-c-hp.cancel.r` | different | matched | Cleared | 44 | — |
| `blackdahlia.vs-filia.p2.c-mp-to-c-hp.cancel.l` | different | matched | Cleared | 44 | — |
| `marie.vs-marie.p1.j-hp.whiff.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hp.whiff.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.whiff.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.whiff.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.whiff.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.whiff.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.whiff.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.whiff.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hp.close.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hp.close.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.close.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.close.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.close.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.close.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.close.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.close.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hp.block.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hp.block.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.block.r` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p2.j-hp.block.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.block.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p1.j-hp.block.l` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.block.r` | different | matched | Cleared | 31 | — |
| `marie.vs-filia.p2.j-hp.block.l` | different | matched | Cleared | 31 | — |
| `marie.vs-marie.p1.j-hk.close.r` | different | different | Same tick, fields changed | 35 | 35 |
| `marie.vs-marie.p1.j-hk.close.l` | different | different | Same tick, fields changed | 35 | 35 |
| `marie.vs-marie.p2.j-hk.close.r` | different | different | Same tick, fields changed | 35 | 35 |
| `marie.vs-marie.p2.j-hk.close.l` | different | different | Same tick, fields changed | 35 | 35 |
| `marie.vs-marie.p1.air-grab.throw.r` | different | matched | Cleared | 155 | — |
| `marie.vs-marie.p1.air-grab.throw.l` | different | matched | Cleared | 155 | — |
| `marie.vs-marie.p2.air-grab.throw.r` | different | matched | Cleared | 155 | — |
| `marie.vs-marie.p2.air-grab.throw.l` | different | matched | Cleared | 155 | — |
| `marie.vs-filia.p1.air-grab.throw.r` | different | matched | Cleared | 156 | — |
| `marie.vs-filia.p1.air-grab.throw.l` | different | matched | Cleared | 156 | — |
| `marie.vs-filia.p2.air-grab.throw.r` | different | matched | Cleared | 156 | — |
| `marie.vs-filia.p2.air-grab.throw.l` | different | matched | Cleared | 156 | — |
| `marie.vs-marie.p1.j-skeletonorb.super.r` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p1.j-skeletonorb.super.l` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p2.j-skeletonorb.super.r` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p2.j-skeletonorb.super.l` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p1.j-skeletonorb.super.r` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p1.j-skeletonorb.super.l` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p2.j-skeletonorb.super.r` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p2.j-skeletonorb.super.l` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p1.s-skeletonorb.super.r` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p1.s-skeletonorb.super.l` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p2.s-skeletonorb.super.r` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p2.s-skeletonorb.super.l` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p1.s-skeletonorb.super.r` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p1.s-skeletonorb.super.l` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p2.s-skeletonorb.super.r` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p2.s-skeletonorb.super.l` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p1.j-giganlaser-h.special.r` | different | matched | Cleared | 115 | — |
| `marie.vs-marie.p1.j-giganlaser-h.special.l` | different | matched | Cleared | 115 | — |
| `marie.vs-marie.p2.j-giganlaser-h.special.r` | different | matched | Cleared | 115 | — |
| `marie.vs-marie.p2.j-giganlaser-h.special.l` | different | matched | Cleared | 115 | — |
| `marie.vs-filia.p1.j-giganlaser-h.special.r` | different | matched | Cleared | 115 | — |
| `marie.vs-filia.p1.j-giganlaser-h.special.l` | different | matched | Cleared | 115 | — |
| `marie.vs-filia.p2.j-giganlaser-h.special.r` | different | matched | Cleared | 115 | — |
| `marie.vs-filia.p2.j-giganlaser-h.special.l` | different | matched | Cleared | 115 | — |
| `marie.vs-marie.p1.j-giganlaser-m.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p1.j-giganlaser-m.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p2.j-giganlaser-m.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p2.j-giganlaser-m.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p1.j-giganlaser-m.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p1.j-giganlaser-m.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p2.j-giganlaser-m.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p2.j-giganlaser-m.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p1.j-giganpunch-m.special.r` | different | matched | Cleared | 86 | — |
| `marie.vs-marie.p1.j-giganpunch-m.special.l` | different | matched | Cleared | 86 | — |
| `marie.vs-marie.p2.j-giganpunch-m.special.r` | different | matched | Cleared | 86 | — |
| `marie.vs-marie.p2.j-giganpunch-m.special.l` | different | matched | Cleared | 86 | — |
| `marie.vs-filia.p1.j-giganpunch-m.special.r` | different | matched | Cleared | 86 | — |
| `marie.vs-filia.p1.j-giganpunch-m.special.l` | different | matched | Cleared | 86 | — |
| `marie.vs-filia.p2.j-giganpunch-m.special.r` | different | matched | Cleared | 86 | — |
| `marie.vs-filia.p2.j-giganpunch-m.special.l` | different | matched | Cleared | 86 | — |
| `marie.vs-marie.p1.s-giganpunch-m.special.r` | different | matched | Cleared | 78 | — |
| `marie.vs-marie.p1.s-giganpunch-m.special.l` | different | matched | Cleared | 78 | — |
| `marie.vs-marie.p2.s-giganpunch-m.special.r` | different | matched | Cleared | 78 | — |
| `marie.vs-marie.p2.s-giganpunch-m.special.l` | different | matched | Cleared | 78 | — |
| `marie.vs-filia.p1.s-giganpunch-m.special.r` | different | matched | Cleared | 78 | — |
| `marie.vs-filia.p1.s-giganpunch-m.special.l` | different | matched | Cleared | 78 | — |
| `marie.vs-filia.p2.s-giganpunch-m.special.r` | different | matched | Cleared | 78 | — |
| `marie.vs-filia.p2.s-giganpunch-m.special.l` | different | matched | Cleared | 78 | — |
| `marie.vs-marie.p1.s-giganpunch-m.release.r` | different | matched | Cleared | 163 | — |
| `marie.vs-marie.p1.s-giganpunch-m.release.l` | different | matched | Cleared | 163 | — |
| `marie.vs-marie.p2.s-giganpunch-m.release.r` | different | matched | Cleared | 163 | — |
| `marie.vs-marie.p2.s-giganpunch-m.release.l` | different | matched | Cleared | 163 | — |
| `marie.vs-filia.p1.s-giganpunch-m.release.r` | different | matched | Cleared | 163 | — |
| `marie.vs-filia.p1.s-giganpunch-m.release.l` | different | matched | Cleared | 163 | — |
| `marie.vs-filia.p2.s-giganpunch-m.release.r` | different | matched | Cleared | 163 | — |
| `marie.vs-filia.p2.s-giganpunch-m.release.l` | different | matched | Cleared | 163 | — |
| `marie.vs-marie.p1.s-giganlaser-h.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p1.s-giganlaser-h.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p2.s-giganlaser-h.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p2.s-giganlaser-h.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p1.s-giganlaser-h.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p1.s-giganlaser-h.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p2.s-giganlaser-h.special.r` | different | matched | Cleared | 83 | — |
| `marie.vs-filia.p2.s-giganlaser-h.special.l` | different | matched | Cleared | 83 | — |
| `marie.vs-marie.p1.s-giganlaser-h.release.r` | different | matched | Cleared | 173 | — |
| `marie.vs-marie.p1.s-giganlaser-h.release.l` | different | matched | Cleared | 173 | — |
| `marie.vs-marie.p2.s-giganlaser-h.release.r` | different | matched | Cleared | 173 | — |
| `marie.vs-marie.p2.s-giganlaser-h.release.l` | different | matched | Cleared | 173 | — |
| `marie.vs-filia.p1.s-giganlaser-h.release.r` | different | matched | Cleared | 173 | — |
| `marie.vs-filia.p1.s-giganlaser-h.release.l` | different | matched | Cleared | 173 | — |
| `marie.vs-filia.p2.s-giganlaser-h.release.r` | different | matched | Cleared | 173 | — |
| `marie.vs-filia.p2.s-giganlaser-h.release.l` | different | matched | Cleared | 173 | — |
| `marie.vs-marie.p1.s-giganlaser-m.special.r` | different | matched | Cleared | 87 | — |
| `marie.vs-marie.p1.s-giganlaser-m.special.l` | different | matched | Cleared | 87 | — |
| `marie.vs-marie.p2.s-giganlaser-m.special.r` | different | matched | Cleared | 87 | — |
| `marie.vs-marie.p2.s-giganlaser-m.special.l` | different | matched | Cleared | 87 | — |
| `marie.vs-filia.p1.s-giganlaser-m.special.r` | different | matched | Cleared | 87 | — |
| `marie.vs-filia.p1.s-giganlaser-m.special.l` | different | matched | Cleared | 87 | — |
| `marie.vs-filia.p2.s-giganlaser-m.special.r` | different | matched | Cleared | 87 | — |
| `marie.vs-filia.p2.s-giganlaser-m.special.l` | different | matched | Cleared | 87 | — |
| `marie.vs-marie.p1.s-giganlaser-m.release.r` | different | matched | Cleared | 165 | — |
| `marie.vs-marie.p1.s-giganlaser-m.release.l` | different | matched | Cleared | 165 | — |
| `marie.vs-marie.p2.s-giganlaser-m.release.r` | different | matched | Cleared | 165 | — |
| `marie.vs-marie.p2.s-giganlaser-m.release.l` | different | matched | Cleared | 165 | — |
| `marie.vs-filia.p1.s-giganlaser-m.release.r` | different | matched | Cleared | 165 | — |
| `marie.vs-filia.p1.s-giganlaser-m.release.l` | different | matched | Cleared | 165 | — |
| `marie.vs-filia.p2.s-giganlaser-m.release.r` | different | matched | Cleared | 165 | — |
| `marie.vs-filia.p2.s-giganlaser-m.release.l` | different | matched | Cleared | 165 | — |
| `marie.vs-marie.p1.j-skeletonorb-min.meter.r` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p1.j-skeletonorb-min.meter.l` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p2.j-skeletonorb-min.meter.r` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p2.j-skeletonorb-min.meter.l` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p1.j-skeletonorb-min.meter.r` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p1.j-skeletonorb-min.meter.l` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p2.j-skeletonorb-min.meter.r` | different | matched | Cleared | 22 | — |
| `marie.vs-filia.p2.j-skeletonorb-min.meter.l` | different | matched | Cleared | 22 | — |
| `marie.vs-marie.p1.j-skeletonorb-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `marie.vs-marie.p1.j-skeletonorb-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `marie.vs-marie.p2.j-skeletonorb-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `marie.vs-marie.p2.j-skeletonorb-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `marie.vs-filia.p1.j-skeletonorb-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `marie.vs-filia.p1.j-skeletonorb-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `marie.vs-filia.p2.j-skeletonorb-below.meter.r` | unsupported | matched | Grade changed | — | — |
| `marie.vs-filia.p2.j-skeletonorb-below.meter.l` | unsupported | matched | Grade changed | — | — |
| `marie.vs-marie.p1.s-giantfist-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.s-giantfist-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-giantfist-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-giantfist-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-giantfist-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-giantfist-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-giantfist-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-giantfist-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.s-skeletonorb-min.meter.r` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p1.s-skeletonorb-min.meter.l` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p2.s-skeletonorb-min.meter.r` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p2.s-skeletonorb-min.meter.l` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p1.s-skeletonorb-min.meter.r` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p1.s-skeletonorb-min.meter.l` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p2.s-skeletonorb-min.meter.r` | different | matched | Cleared | 14 | — |
| `marie.vs-filia.p2.s-skeletonorb-min.meter.l` | different | matched | Cleared | 14 | — |
| `marie.vs-marie.p1.s-skeletonorb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.s-skeletonorb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-skeletonorb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-skeletonorb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-skeletonorb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-skeletonorb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-skeletonorb-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-skeletonorb-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.s-supergrab-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.s-supergrab-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-supergrab-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p2.s-supergrab-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-supergrab-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p1.s-supergrab-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-supergrab-below.meter.r` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-filia.p2.s-supergrab-below.meter.l` | different | unreached | Cleared, still open | 6 | — |
| `marie.vs-marie.p1.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `marie.vs-marie.p1.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
| `marie.vs-marie.p2.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `marie.vs-marie.p2.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
| `marie.vs-filia.p1.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `marie.vs-filia.p1.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
| `marie.vs-filia.p2.j-mp-to-j-hp.cancel.r` | different | matched | Cleared | 54 | — |
| `marie.vs-filia.p2.j-mp-to-j-hp.cancel.l` | different | matched | Cleared | 54 | — |
