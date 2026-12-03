# Gameplay point queries (2026-12-03)

Implemented fighter-script operations 0x28 and 0x29 for transformed named
sprite-point X/Y offsets. Previously only the child-effect binder supported
these operations; the shared fighter evaluator silently ignored them.

The local executable export's FUN_0048c260 dispatches both operations to
FUN_004971f0. That helper combines the named point with the sprite origin,
scales each axis, truncates to an integer, mirrors X unless facing is exactly
+1, and negates Y. These are relative offsets, not absolute fighter positions.
The existing child implementation used a positive-facing check; this now uses
the native exact-one check through the same helper as fighter scripts.

Raw queries 0x2c/0x2d share the named-point lookup without the transform. All
four operations honor enabled numeric/team/boolean destinations. Missing tags
return zero under the existing host policy; unsupported destinations remain
untouched. Out-of-range or nonfinite transformed coordinates return zero to
avoid undefined integer conversion; this is a safety policy, not a claim of
native exceptional-input equivalence.

Regression tests cover fractional negative offsets, both standard facings,
nonstandard facing values, vertical conversion, owner/fighter consistency,
missing tags and destination permissions. This adds shared script functions;
it does not enable disabled capture moves or complete character parity.

Validation: full Windows Release build succeeded; all 37 CTest cases passed
(189.17 seconds, two tests at a time), including characters, story, local Versus,
controllers and rollback. The runtime preview was updated by the build. Linux
and exhaustive frame-by-frame native equivalence were not tested.
