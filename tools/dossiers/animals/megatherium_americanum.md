# Megatherium americanum (Giant Ground Sloth)

## 1. Identity
- Megatherium americanum Cuvier, 1796; giant ground sloth; Xenarthra, Pilosa, Megatheriidae.
- Elephant-sized ground sloth of Pleistocene South America. Closest living look-alikes: tree sloths (face, claws), anteaters (hand posture).

## 2. Age
- Pleistocene (c. 2 Ma? earliest records Early-Middle Pleistocene) to ~12,000 years ago (end-Pleistocene extinction) - Wikipedia "Megatherium".
- Game: firstAge/lastAge Quaternary / Quaternary - matches.

## 3. Size
- Length ~6 m incl. tail; mass ~3,700-4,000 kg (Wikipedia, citing Fariña et al.). sizeCm 600 - matches (no change).
- Quadrupedal hip height roughly 1.8-2 m (inferred from mounts / restoration ratio height/length ~0.35-0.45 with tail).

## 4. Sexes and life stages
- No well-documented dimorphism in shape. Model: generic adult.

## 5. Body plan and proportions (sphenaphinae restoration side; EB1911 quadrupedal skeleton; Paris MNHN mount from behind)
- height:length ~0.41 (restoration, head raised) - model 0.47 (head/tail included; acceptable).
- Belly clearance / height: restoration ~0.27, skeleton bone line ~0.5 -> model 0.36.
- Head ~0.12-0.13 of total length (restoration); skull small, narrow, short snout, very deep mandible with ventral flange, prehensile upper lip (Bargo 2001).
- Head carried at about shoulder level when quadrupedal (EB1911 skeleton, restoration) - old model hung it below the chest line.
- Pelvis: ilia flare enormously; from behind the pelvis is ~1.9x the width of the rear rib cage (Paris mount photo). Hips highest point; back slopes gently to shoulders.
- Hind limbs short, extremely massive, femur broad and flat; foot pedolateral (stood on outer edge), big calcaneal heel, digit III claw curled in.
- Forelimbs long, relatively slender; three clawed middle digits; knuckle/outer-edge walking with claws folded in.
- Tail thick, muscular, conical, ~25-30% of total length.
- Eyes small, mid-side; ears small.

## 6. Surface
- Coat inferred (traditional thick fur; possibly sparse at this size - debated, Wikipedia). Geometry: shaggy locks displacement only, fine detail in normal map ("skin" detail).

## 7. Colour
- Unknown (inferred): brown coat with paler tips, darker face and lower legs, grey bare lips/soles, horn-coloured claws.

## 8. Posture and movement
- Slow quadrupedal walk; could rear bipedally to browse, tail as prop. mapStyle Ground, mapLegs 2? (mapLegs 2 = existing map setting, untouched), mapHip 0.36, colonySize 1 (solitary) - plausible.

## 9. Physiology and ecology
- Browsing herbivore of open woodland/steppe/pampas; possibly occasional scavenging (debated).

## 10. References
- refs: Wikimedia Commons "Megatherium americanum by sphenaphinae.png" - life restoration, SIDE (best side profile).
- "EB1911 Megatherium - Skeleton.jpg" - quadrupedal skeleton, THREE-QUARTER/side.
- "Megatherium model at Heureka (front).jpg" - life model, FRONT (bipedal pose).
- "Megatherium model at Heureka (side).jpg" - life model, three-quarter front of head/forelimb.
- "Megatherium americanum back.JPG" (MNHN Paris) - skeleton from BEHIND/above: pelvis width (used for top view).
- "Megatherium americanum complete.JPG" (MNHN Paris) - mount from above-side.
- "Megatherium americanum Skeleton NHM.JPG", "...skeleton at the Natural History Museum, London.jpg" - rearing mount, side.
- Wikipedia https://en.wikipedia.org/wiki/Megatherium - size, mass, extinction date, pedolateral foot.
- No true dorsal (top-down) life view found (searched Commons and web); top inferred from the Paris rear view + skeleton.

## 11. Data problems
- None found: sizeCm 600, ages, habitats, description consistent with sources.

## Face (face rework 2026-12-14)
- References: Heureka life model FRONT (head-on) and three-quarter SIDE photos (Commons "Megatherium model at Heureka (front/side).jpg");
  skulls from the side (MNHN-style mounted skull "Megatherium americanum skull 3/4", NHM London mount, Megatherium skull
  drawings with mandible and dorsal/ventral views on Commons); sphenaphinae restoration (dark eye patch, paler muzzle);
  closest living relative for soft tissue: three-toed sloth (Bradypus) face photos. No head-on photo of a skull found.
- Landmarks: long low cranium, eye small and high on the side under the low cranial roof, about half the head length
  behind the nose; snout narrows in width more than depth to a blunt bare dark nose pad with comma nostrils opening
  forward; prehensile upper lip overhangs a short lower lip; very deep mandible with a convex ventral margin under the
  tooth row; long flat cheek (zygomatic arch + descending process under the masseter); ears small, hidden in fur.
- Old model: bead eyes stuck on the skull top, bead nostrils, no mouth line, a sagging jaw pouch, face scored 0-1.
- New (species script only): own head primitives (cranium/occiput, narrower snout 0.64 W:D, nose pad, overhanging upper
  lip, short lower lip, deep jaw + flange, cheek/masseter), carved eye sockets and mouth crease, small glossy eyes
  (r 0.012) high on the side, comma-slit nostrils, short fur on muzzle and round the eyes, bare grey lips, dark nose,
  dark eye mask; voxel 0.011 -> 0.0085 with the face spared from decimation. Face scored 2 front and side.

## Re-audit 2026-12-28 (body refinement, "still too crude")
- Refs re-fetched: Commons sphenaphinae side restoration, Knight drawing (quarter), DB restoration (front, rearing),
  NT restoration (head profile), NHM London mount (side), foot and hip-bone photos.
- Found: trunk built from separate chest/barrel/pelvis/flank/shoulder balls read as a segmented, lumpy body from
  above and the side; coarse coat noise painted dark blotches; hands were heavy blob fists with white tusk-like claws
  pointing forward; a ring crease where the skull met a thin neck; colour too dark and uniform.
- Changed (species script only): trunk lofted from 9 cross-sections (y, half-width, half-depth) through ~33 dense
  overlapping ellipsoids - chest 0.15-0.19 half-width, pelvis 0.355 x hip_w (= ~1.9x the chest, MNHN rear view);
  own fore_limb: long narrow hand on its outer edge with three claws (II-IV) hooking back under the palm, dark horn;
  neck end thicker + nape/throat fill; own paint (warm brown, pale tips, fine vertical streaks, no blotches);
  finer hanging-lock strand pattern; snout W:D 0.64->0.74; larger small ears; normal-map detail skin -> fur.
- Round 6: rounded shoulder caps (the arm tube ends stood out as flat posts from the front) and hips moved inside
  the pelvis contour (thighs were side slabs). Tris 19776 -> 19772 (LOD0), hero 49k.
