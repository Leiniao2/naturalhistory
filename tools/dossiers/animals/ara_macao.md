# Scarlet macaw (Ara macao)

Model: `tools/blender/ara_macao.py` -> `Models/Species/ScarletMacaw` (in flight; the main model is the flier).

## Reference
Wikimedia Commons flight photos (refs_ara_macao_fl 01-04; the perched set came back empty, and the flight set covers the pose used). Scarlet body and head. Bare white face. Pale yellow eye. Huge ivory upper bill over a black lower one. Upper wing: red lesser coverts, a yellow greater-covert band tipped green, blue flight feathers. Underwing: red with golden-red flight feathers. Blue rump. Very long red tail with blue tips. Broad, long, pointed wings. Sexes alike; no form needed.

## Comparison (r1)
- Head was a ball ellipsoid fused onto the body.
- Eye: separate spheres.
- Wings were narrow (chord 0.22 at the root) compared with the photos.
- Bill was faceted (10 sides).

## Rounds
- **r2**: the head is a lofted shape (`head_loft`, 5 stations): a high crown dropping steeply to the bill base, deeper than wide. Fused body raised from max_tris 4500 to 7000. `nh.eye` with a pale yellow iris. Wing chord 0.22 -> 0.27, with 36 stations. Bill 16/12 sides. Tris 6870 -> about 11.3k. Remaining: the tail is a single thin ribbon in side view. Unverified in-game.
