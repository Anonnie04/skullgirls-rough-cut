# Big Band default-suite fixture context

The sealed C63 default suite stopped at `A parried strike must not apply its normal damage`. Its fixtures reset the match and then relocated the live players. That left the initial camera and facing context associated with the previous starting layout. The same issue later blocked command entry with `expected=160 got=121`.

The fixture-only candidate declares the intended starts before `reset_practice()` in `parries`, `manual_parries`, `commands`, `combat`, `grabs` and `chain`. It removes the equivalent later position assignments. All 69 existing `check(...)` assertions are byte-for-byte unchanged, including damage, meter, stop, recovery, rendering, throws, teams and rollback checks. Runtime source is unchanged.

The original context test executes the actual initializer prefix `00496C4B..00496D47`, after its independent container cleanup and through facing, relation clearing and float/integer origin publication. It then calls the complete original camera-box routine `00497730`. All 26 actor checks across the 13 declared layouts pass. This is bounded original-function evidence, not a claim to execute the entire constructor. The separate C63 parry trace repeats 124 native parry contacts and 44 projectile reaction controls with zero mismatches.

The private candidate copies the raw C63 source, test, library and support-object snapshot from `build/roster-c63-source`, aggregate `b282c2c98f7909669326592a82046ebce3ec8120437eb4e3248965140497e8f5`. It uses the C63 MSVC Release flags. The complete default invocation exits zero and prints all eight automatic parry rows, four successful throw releases and both launcher-chain results before its final success line. Normal parry-setting controls deal 300 damage and seven source-stop ticks; the successful parry modes deal zero damage and 15 source-stop ticks in both physical directions.

Evidence:

- Candidate patch: `build/agent-bigband/default-c63a/patch.diff`, SHA-256 `dedf273b8355069f0cc2c6ddb354ccac41ecc7b5405ecaae5200b78144d1dd4a`.
- Candidate binary: `build/agent-bigband/default-c63a/bin/bigband-moves-test.exe`, SHA-256 `334caa3a21bc5e7730477f438b28b99e9371fd7f00a3ce8ac5ca9be8ad178bd0`.
- Full default log: `build/agent-bigband/default-c63c-run.log`, SHA-256 `eba1971907d2325e0159517e8946ba1aea4927cf907028c4bf4ea609ea94bcaa`.
- Native setup context: `build/agent-bigband/default-c63-context.json`, SHA-256 `9f0e87e495445e9f9445fd13931e732d1bfb6bce5a4d9f4c923d6f472db5c897`.
- Native parry/reaction controls: `build/agent-bigband/parries-c63-native.json`; input trace is `parries-c63.trace` in the same directory.
- Private copied-file and assertion identity manifest: `build/agent-bigband/default-c63a/pins.json`.

```powershell
build/agent-bigband/default-c63a/bin/bigband-moves-test.exe runtime/data02
python -B tests/bigband_fixture_context_test.py --out build/agent-bigband/context-replay.json
```

The first private compile after the broader fixture change exited without a diagnostic and left an empty object. The one retry produced the pinned binary and passed the complete suite. No failed compile or intermediate partial run is counted as a full default pass.

The integration owner must repeat the default suite after applying the candidate to the final shared build. These fixture corrections preserve the separate 48-case armor evidence and do not complete Big Band's remaining move inventory, parry windows, live team interactions or audiovisual acceptance requirements.
