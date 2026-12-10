# Character selection speech and Nom Nom Nom

Audited against the installed executable and archives on 2026-12-05.

## Selection speech

`Charselect.gbs` starts `CharSelectSnd_<character>_<player>` clips. Their
`UISound/charconfirm.a/b.*.txt` aliases select `AnnouncerCharSelect` and a
`SoundSlot`. The selected sound choice includes both the announcer recording
and a fifth forwarding operand naming the fighter's selection WAV by hash.
`FUN_004a3590` passes that operand to the UI sound callback for this event.

The audio adapter played the announcer recording and discarded the forwarding
operand. It now resolves that operand against the original `UISound` paths and
plays the fighter recording on the voices bus, with independent P1/P2 channels.
The selected native announcer bank supplies the recording path, including the
Japanese paths. A new pick replaces the previous quote for that player.
The Soviet bank still references Marie's obsolete pre-playable filename; when
a forwarded path is missing, the alias's canonical shipped confirmation is used.

The audio smoke test clears both sources before checking each playable fighter
and player across all seven announcer banks (252 confirmations). It also submits Ms. Fortune's actual bite
voice event in English and Japanese and checks processed audio samples.

## Ms. Fortune's head bite

The old persistent-head move reset cleared the active hit descriptor on every
move change. The authored `Bite` move installs its zero-damage contact descriptor
immediately before `Bite_Loop`, so the lunge never had a contact to resolve.
`FUN_0049cdf0` resets the contact counters but retains the descriptor until a
record clears or replaces it. The adapter now retains it too.

Capture initialization now supplies the victim's state and defaults, establishes
the live capture relation, and lets the first capture record initialize before
its links run. A blocked contact follows the original `Bite_Bounce` link.

The head's spawned bite animations now retain their spawner context and run as
combat entities while Fortune's body is idle. Child 27 writes bit 25 to its
spawner; the head's tick override consumes that pulse and authors the damage.
Four spawned animations each repeat twice (`af=2`), producing eight damage
pulses. No fixed damage or timer was added to the host.

The implicit captured-point operations `0x19/0x1a` in `FUN_0048c260` now query
the captured sprite through the checked named-point transform. Captured pose
changes refresh the point metadata used to position the bite animations.

Regression coverage enters the move through quarter-circle-back + HP in both
facings, in Training and Versus, and checks capture duration, eight damage
pulses, the head's spoken event, release, and blocked bounce. Core tests cover
the implicit victim-point query and missing-relation zero result. This audit
covers those paths; it does not establish full-match executable equivalence.

Validation: all 50 CTest checks pass after rerunning the corrected blocked-bounce
fixture. The full run passed the other 49 checks. The separate native audio
smoke test passes all 252 fresh confirmations and both bite voice languages.
The final x86 Release build refreshes `runtime/skullgirls-main-menu.exe`.
