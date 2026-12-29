# Desmostylus hesperus

## 1. Identity
- *Desmostylus hesperus* Marsh 1888; "Desmostylus". Order Desmostylia (Afrotheria/Tethytheria or Perissodactyla-allied, debated) — the only fully extinct order of marine mammals.
- A hippo-sized, amphibious/aquatic herbivore of shallow North Pacific coasts and estuaries.
- Closest living look-alike: hippopotamus body with a long, deep, tapir/horse-like head; no close living relative.

## 2. Age
- 23.03–11 Ma (Early–Late Miocene) per en.wikipedia (Desmostylus); game firstAge/lastAge Neogene/Neogene — OK.

## 3. Size
- Keton adult (Sakhalin) ~2.75 m long, ~1.05 m high, ~1.3 t; largest humerus suggests up to ~2.8 t (en.wikipedia).
- Game sizeCm 280 — OK (no change).

## 4. Sexes and life stages
- No documented dimorphism usable for the model. Modelled: adult.

## 5. Body plan and proportions (ROM mount, NMNS Tokyo mounts, Tamura 2021 restoration)
- Length:height ~2.6:1 (Keton 2.75/1.05); model 2.31/0.99 = 0.43 (restorations with a deep barrel read ~0.40–0.45).
- Barrel-shaped, deep trunk, widest at mid-belly; model width/length 0.41 incl. splayed hands.
- Short, thick neck; head long (~1/4 of total length) and deep, carried low, roughly horizontal.
- Skull: elongated, broadened rostrum, wide zygomatic arches; procumbent tusks — upper canines/incisors and lower incisors pointing forward; deep mandible.
- Limbs massive, short; "bow-legged like crocodiles and frogs" (GSJ museum: elbow/knee joints, Inuzuka reconstruction) — other mounts more upright; model uses an intermediate semi-sprawl (elbows/knees out).
- Hands and feet very broad with four digits (first vestigial), spread toes with blunt nails.
- Tail short. Eyes small, mid-high on the head; ears small (inferred).
- Belly clearance ~0.24 of height (model).

## 6. Surface
- Thick, mostly hairless skin (inferred from marine mammal analogues: hippo/sirenian). Wrinkles in normal map only.

## 7. Colour
- Inferred: dark grey-brown, slightly paler below (restorations vary: grey, pinkish, greenish). Tusks ivory.

## 8. Posture and movement
- Aquatic: swam actively or slowly; possibly walked in shallows; on land awkward sprawl. Map: Ground style, mapLegs 2, colonySize 2 (kept).
- mapHip: model belly/height ~0.21 → set 0.22 (was 0.35, matched the old, leggy model).

## 9. Physiology and ecology
- Herbivore: seagrass/algae (Clementz 2003) vs freshwater/estuarine plants (newer isotope work). Columnar "bundle of pillars" molars. Shallow (<30 m) coastal waters, Baja California–Washington, Japan, Sakhalin.

## 10. References
- refs_main/03 Desmostylus_3_NT.jpg (N. Tamura 2021 restoration) — side/three-quarter, best life view.
- refs_main/02 Desmostylus_BW.jpg (N. Tamura older restoration) — side.
- refs_main/01 Desmostylus2DB.jpg — side restoration (sprawled, very fat).
- refs_skel/01 Desmostylus_ROM.jpg (Royal Ontario Museum mount) — three-quarter skeleton.
- refs_skel/02 Skeleton_of_Desmostylus.JPG — front-quarter skeleton.
- refs_x/x2,x3 202303musnh_c_1F_2_018/023.jpg (National Museum of Nature and Science, Tokyo; two posture reconstructions) — front/front-quarter.
- refs_x/x4 Prehistoric_monster_-_Flickr_-_quinet.jpg (ROM) — three-quarter skeleton.
- refs_skull/* — skulls (lateral), tusks in both jaws.
- https://en.wikipedia.org/wiki/Desmostylus ; https://en.wikipedia.org/wiki/Desmostylia ; https://www.gsj.jp/Muse/QR/en/142.html (bow-legged posture).
- No top/dorsal view found (Commons category + web search); top inferred from mounts (barrel ribcage, narrower skull with wide zygomas).

## 11. Data problems
- mapHip 0.35 -> 0.22 (fixed; follows new model belly height).
- Description says "probably grazed seagrass and algae"; newer isotope work suggests freshwater/estuarine plants — disputed, left as is.

## Face
- References: N. Tamura 2021 restoration (side/three-quarter flesh head), Desmostylus skulls (lateral; NMNS Tokyo mounts front-quarter), Desmostylus skeletal diagram (Commons); no head-on life restoration found, so the front face uses the hippo (the usual flesh analogue in restorations; no close living relative) for flesh only.
- Landmarks: long, deep head (~1/4 body length) with closed jaws ~0.55 as deep as long; low flat-topped cranium; very wide, deep zygomatic arches behind/below the eyes; small eyes set high under a brow ridge at ~1/3 of head length; rostrum narrowest at ~2/3 and flaring into a broad, blunt, fleshy muzzle; nostrils on top near the tip; heavy upper-lip pads over a deep, spoon-shaped mandible; long mouth line; short procumbent tusks in both jaws; small rounded ears.
- Face rework (2026-12-14): head rebuilt in the species script as one egg-section loft (cranium, rostrum, muzzle, mandible) + zygomas, brows, cheeks, throat, lip pads, ears, a lip-edge ridge and a crisp mouth crease; nostril slits on top; upper tusks shortened 0.12 -> 0.085. Replaces the tube snout with a big round knob, the separate plank jaw and the bead eyes without brows. LOD0 13123 -> 13635 tris.

## Rework 2026-12-28 (model-iterate)
Refs (Commons thumbnails): "Desmostylus 3 NT" (N. Tamura 2021 life restoration, three-quarter side),
"Desmostylus ROM" (upright mount, front three-quarter), "Desmostylus Skull" (D. japonicus holotype skull),
"Desmostylus BW" (older sprawling restoration, not followed), "Desmostylus hesperus" (teeth plate). Living analog
for skin/face: hippopotamus (iNaturalist photos).
Changes: legs lengthened (leg_f/leg_h 0.27/0.29 -> 0.37/0.39 m) so the animal stands as on the ROM mount and
Tamura's restoration (more upright limbs, Matsui 2017) instead of a belly-dragging hippo (belly 0.20 -> 0.30 m,
mapHip 0.22 -> 0.28); head pitched down 12 -> 26 deg with a slightly longer, raised neck, and the muzzle
deepened (rows t 0.68-1.02 +8-25 mm on top) so it is a deep, blunt, drooping snout rather than a flat duck-bill;
brow raised, eye r 16 -> 19 mm. LOD0 13635 tris unchanged. Colour inferred (dark grey vs Tamura's pale grey).
