# Movement visibility and portrait border

## Cerebella visibility

The reported disappearance did not recur in the fresh local Training session;
the user also confirmed that it was no longer happening. Added render checks
exercise forward/backward walking, forward/backward dashing, neutral/forward
jumps, crouching and recovery to standing, in both facings. Every sampled
simulation tick must retain a drawable pose, and every distinct pose/facing
must paint nontransparent pixels through both GDI+ and Direct3D on Windows.
This extends the earlier coverage, which checked rendered pixels only for an
idle pose. It does not establish a cause for the earlier transient report.

## Portrait border

`InGame.gbs` orders the meter arcs before the metallic `P1/P2_Background`
controls. Its `SuperBallFull` glow comes before `PortraitBg`. The host had put
the colored arc over the metal and the glow over the portrait, obscuring the
edge shown in the supplied screenshot.

The painter now follows those original layer relationships and draws the metal
and portrait backing through their native scene nodes, including P2's authored
coordinates and atlas sampling. This also avoids filtering the border twice
through the legacy resized-tile cache. The 43-frame RGB animation is retained.
The scene reader now retains the RPSG horizontal/vertical texture-flip flags;
both P2's metallic frame and portrait backing explicitly use horizontal flips.
The scene renderer applies those flags to their authored control bounds.

Pixel regressions compare both portrait rims with the native scene layers at
all seven RGB keyframes. These checks and the CPU/Direct3D movement visibility
checks pass. Before/after HUD renders are under
`output/cerebella-visibility-audit` and remain local.

Final validation: the x86 Release build succeeded and all 50 CTest checks passed
in 196.88 seconds. The runtime preview matches the verified executable with
SHA-256 `8D1799568F8B82704A4A983E5716736494CA981D6F827D1D00A5FE4FF608FDCF`.
