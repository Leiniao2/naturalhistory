# Palaeolagus haydeni

## 1. Identity
- Palaeolagus haydeni Leidy 1856; Leporidae (stem), Lagomorpha. An early rabbit, one of the
  commonest White River (Badlands) mammals. Look-alike: a cottontail/pika cross.

## 2. Age
- Late Eocene - Oligocene, ~35-23 Ma (Wikipedia). Game Paleogene-Paleogene: OK.

## 3. Size
- ~25 cm long (Wikipedia). Game sizeCm 25: OK.

## 4. Sexes and life stages
- No known dimorphism. Model: adult.

## 5. Body plan and proportions
- Rabbit build: compact egg-shaped trunk, back highest over the hips, almost no neck, blunt head
  with large lateral eyes, rabbit incisors.
- Hind limbs proportionally shorter than modern rabbits; probably scampered/ran rather than
  hopped (Wikipedia; app.pan.pl APP 52:447 limb study; Frontiers Ecol. Evol. 2021 lagomorph
  locomotion). Ears shorter than a modern rabbit's (inferred; ears unknown).
- Model r4: height/length 0.47 (incl. ears/tail), crouched with long hind feet flat, fore legs
  short, ears 0.72 head units.
- Face landmarks (cottontail / European rabbit as the living face analogue; Palaeolagus skull and restoration): big dark eyes high on the side, small pinkish Y-shaped nose with slit nostrils over a split upper lip, puffy whisker pads, pale chin, tall ears (shorter than a modern rabbit's).

## 6. Surface
- Fur (inferred). Geometry: body, legs, ears; fur in the normal map.

## 7. Colour
- Unknown; grey-brown agouti, pale belly, pale scut (inferred from cottontails).

## 8. Posture and movement
- Ground scurrier, small groups. mapStyle Ground, mapLegs 2, colonySize 4: OK.

## 9. Physiology and ecology
- Herbivore, hypsodont rooted cheek teeth; open woodland and plains.

## 10. References
- https://en.wikipedia.org/wiki/Palaeolagus - File:Paleolagus.jpg (mount/fossil, side),
  File:Palaeolagus_NT_small.jpg (N. Tamura restoration, side/three-quarter),
  File:Palaeolagus_haydeni_skull.jpg (skull, lateral).
- Commons: Palaeolagus haydeni LACM specimen; Perot skull.
- No top view found; no front view found: inferred from living cottontails (Sylvilagus).

## 11. Data problems
- None found.

## Model log
- 2026-12-13: r0 was a dog-like long-legged stilt body with a pointed snout. Rebuilt as a
  crouched rabbit: shorter trunk (length 0.36->0.30), lower shoulder/hip (0.27/0.33 ->
  0.205/0.265), deeper wider trunk, long flat hind feet, short neck, blunter snout, bigger
  eyes, smooth egg back (extra shell over the 3-point back tube kink). Tris 8280 -> 9280.
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes with lids and a pale ring, small nose with nostrils, split-lip cleft (sculpt), whisker pads + whiskers, pale chin, cupped pointed ears. Face 1 -> 2. Tris 9.3k -> 12.6k.

## Re-audit 2026-12-28 (model-iterate, 7 rounds)
- Refs fetched: Commons Palaeolagus_NT_small.jpg (N. Tamura restoration, side/3-4), Paleolagus.jpg (mount, side),
  Palaeoloagus_haydeni_skeleton.jpg and Palaeolagus_haydeni_LACM.jpg (articulated skeletons, side),
  Palaeolagus_haydeni_skull.jpg (lateral); 8 iNaturalist research-grade *Sylvilagus audubonii* photos (face
  front/side, crouch, hop) as the living look-alike.
- Old: long low guinea-pig body (length 0.30), head carried low in line with the back on a 0.035 neck, long rat-like
  muzzle with two black dot nostrils, ears set back on the shoulders and baked black (loose cupped-ear shells get a
  bad normal-map bake), long horizontal tail stub.
- New: trunk shortened 0.30->0.24 with deeper rump (hip 0.265->0.28, shoulder 0.205->0.225), head raised on a
  longer, steeper neck (0.035/35deg -> 0.085/58deg), muzzle shorter and broader (snout 0.36->0.25, width/height 1.25),
  smaller nostrils, chest bulge reduced, tall leaf-shaped ears (0.64 head length) fused into the head so they bake
  cleanly, scut turned up against the rump; normal map fur instead of skin (quality.json).
- Left: forelegs still mostly hidden under the chest; slight kink mid-back from the builder's 3-point back.
- LOD0 12604 -> 11981 tris. Unverified in-game.
