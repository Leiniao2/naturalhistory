# Bald eagle (Haliaeetus leucocephalus)

Model: `tools/blender/haliaeetus_leucocephalus.py` -> `Models/Species/BaldEagle` (flying pose is the main model).

## Reference
Wikimedia Commons photos (head portraits 01/03/04, flight 01 of fl set; juvenile head 08). Adult: dark chocolate body and wings, white head, neck and tail; deep hooked yellow bill with a yellow cere; pale yellow eye under a heavy flat brow that gives the frown; yellow feet. Wings broad and plank-like with 6-7 slotted primaries; flies with a flat wing. Female larger, same plumage; no dimorphism in look. Juveniles are mottled brown for 4-5 years (forms list not used: still clearly an eagle; low priority).

## Comparison (r1)
- Head was a flat ellipsoid on a neck tube (ball-head rule), with small separate brow blobs.
- Eye was a pinhead (iris 0.012, no ring) and did not read at all.
- Lower bill was a loose blob below the hook.
- Wings, slotted primaries, white wedge tail and colours already matched.

## Rounds
- **r2**: head rebuilt as a lofted wedge (`head_loft`, 7 stations from the neck to the cere). The crown is flat and widened at the top into a brow shelf, then narrows into the cere, deeper than wide; brow ridges are fused. Eye is `nh.eye` r 0.0145, with a pale yellow iris and no lid. Lower mandible lengthened under the hook (12 sides). LOD0 23164 tris (was 22344). Remaining: the frown could be stronger. Unverified in-game.
