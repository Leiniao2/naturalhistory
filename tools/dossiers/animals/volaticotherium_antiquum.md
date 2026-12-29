# Volaticotherium antiquum

1. **Identity**: Mammalia, Eutriconodonta (Volaticotherini/Argentoconodontidae; Wikipedia lists Triconodontidae); oldest known gliding mammal. Look-alike: a flying squirrel / sugar glider with an opossum-like head.
2. **Age**: Daohugou Beds, Inner Mongolia, ~164 +/- 4 Ma (Meng et al. 2006). Game Jurassic OK.
3. **Size**: Size chart (Commons Volaticotherium_Size_Chart.png, 5 cm grid): head-body ~12-13 cm, tail about as long -> ~25 cm total; ~70 g (Meng et al. 2006). sizeCm 30 slightly high but no clear single published total length; kept.
4. **Sexes**: unknown.
5. **Body plan**: squirrel-sized; long slender limbs; furred patagium from forelimbs to hindlimbs and the tail base, also between digits; long, flat tail as stabiliser; pointed snout, long canines, cusps for insects. Walking: quadrupedal, crouched, back softly arched, patagium slack along the flanks.
6. **Surface**: fur over body and membrane (hair impressions preserved) - normal map.
7. **Colour**: unknown; grey-brown fur, paler belly (inferred).
8. **Posture/movement**: climbs, glides between trees; game walk model + glide flightModel, mapGlide true. mapHip 0.18 -> 0.33 measured from the new walk FBX (tail no longer arched up, so the model is lower).
9. **Ecology**: insectivore-carnivore.
10. **References**: Commons Volaticotherium_Life_Reconstruction.png (side, perched), Blank_page_by_neoslashott.png (gliding restoration, dorsal), Volaticotherium-Paleozoological_Museum_of_China.jpg (holotype slab), Volaticotherium_Size_Chart.png (top silhouette + side); https://en.wikipedia.org/wiki/Volaticotherium. No front view found; inferred from flying squirrels.
11. **Data problems**: none clear (size 30 vs ~25 cm estimate noted, not changed).

## Model log
- r0: tail arched straight up like a cat/squirrel, long thin spidery legs, lizard-like low skull with bead eyes on top, fold barely visible.
- r1: tail carried level behind (stabiliser), body lower (LIFT 0.115 -> 0.096) with crouched legs and 5-fingered hands, patagium fold enlarged, eyes sunk, snout shortened.
- r2: rounder trunk (hh 0.04 -> 0.05) and arched back.
- r3: thicker furred tail, larger ears. Verdict good. tris walk 7855 -> 7872, glide 8216.

## 5b. Face landmarks
- **Face landmarks (2026-12-14):** Face (restorations; flying squirrel as look-alike): squirrel-like eutriconodont head; big dark eyes mid-side, ~0.11 of head length, under a soft brow; small rounded ears just behind the eye; short pointed muzzle with a small pinkish nose pad and side nostrils; lip line; pale chin; whiskers.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes with lids/brow, cupped round ears (fused blobs removed), nose pad + nostrils, lip line, pale chin, whiskers (walk model; nh_face_post).
- 2026-12-14 gliding model (Volaticotherium.fbx): the same face as the walking model (FACE_WALK mapped into the glide's frame by to_glide(); bead eyes dropped, fused ear blobs removed, cupped ears seated on the skull). Tris ~8.2k -> 10.6k.

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- References: Wikipedia media list - life reconstruction (perched, side), size chart (dorsal gliding silhouette +
  lateral walking silhouette with hand scale), holotype IVPP V14739 slab (PMC); iNaturalist Petaurus breviceps as a
  living gliding-mammal face analogue.
- Before: a lizard-like whip tail tapering from the hips to a point, a rectangular patagium in the glide model, paws
  splayed far out to the sides.
- After: a furred, flattened stabiliser tail of nearly even width (half-width 0.016 -> 0.032 mid-tail, rounded
  tip) as in the size-chart silhouettes; patagium outline with rounded wrist/ankle corners and a shallow concave
  trailing edge; walking paws brought in under the body (x 0.085/0.095 -> 0.072/0.08).
- Map: mapHip 0.33 -> 0.36 (builder's WALK_HIP fraction on the new model). quality.json: both models detail fur.
- Still differs: the walking pose remains low and long (weasel-like); fur colour unknown.
