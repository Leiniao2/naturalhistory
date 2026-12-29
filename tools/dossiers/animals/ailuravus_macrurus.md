# Ailuravus macrurus

## 1. Identity
- Ailuravus macrurus Weitzel 1949; Ischyromyidae/Ailuravinae, Rodentia. Primitive,
  squirrel-like rodent from Messel. Look-alike: a large tree squirrel (Ratufa giant squirrel).

## 2. Age
- Eocene, 48.6-37.2 Ma (Wikipedia; Messel, Lutetian ~47 Ma). Game Paleogene: OK.

## 3. Size
- Grube Messel fact sheet (grube-messel.de/upload/gm-ailuravus-macrurus.pdf): head to tail tip
  1 m, of which tail 60 cm, head-body 40 cm; skull ~9 cm; legs 1/3 longer than arms.
  Smithsonian (Messel article): skeleton "three feet long, including its bushy tail" (~91 cm).
  -> sizeCm 70 -> 100 (the mesh's longest side is nose-to-tail-tip).

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Messel skeleton photo; restoration File:Ailuravus.jpg)
- Tail 60% of total (1.5 x head-body), bushy (soft-tissue outline at Messel, grube-messel.de); a
  balance organ for slow, powerful climbing (not leaping).
- Skull 9/40 = 0.225 of head-body; arched nasal bridge, sagittal crest (hidden in life); strong jaws.
- Hindlimbs ~1/3 longer than forelimbs; sharp claws, reduced thumb.
- Head robust, ~0.2 of head+body; deep rodent skull with gnawing incisors.
- Body squirrel-like, moderately stout; short limbs with clawed five-toed feet; probably
  arboreal (Wikipedia).
- Face landmarks (red squirrel Sciurus vulgaris as the living face analogue; Messel skeletons): large dark eyes high on the side with a pale eye ring, short blunt muzzle, small nose pad with side nostrils, pale lips and chin, long dark whiskers, rounded upright ears.

## 6. Surface
- Fur (normal map); tail plume as geometry (flattened wide tube).

## 7. Colour
- Unknown. Restoration: orange-brown; kept brown back, pale belly, slightly darker tail
  (inferred, like squirrels).

## 8. Posture and movement
- Climbing/walking quadruped, tail held out and raised. Game Ground, mapLegs 2.
  Measured on the new FBX (raised tail makes it 0.69 tall): legs at 0.18 / 0.48 of length ->
  mapLegFront 0.18, mapLegRear 0.48 added; hip joint ~0.24 of height -> mapHip 0.2 -> 0.24.

## 9. Physiology and ecology
- Leaf-eater (Messel stomach contents per game text); forest. Game Herbivore: OK.

## 10. References
- File:Ailuravus_macrurus.JPG - Messel skeleton, lateral (side).
- File:Ailuravus.jpg - life restoration on a tree, three-quarter/front (second source).
- grube-messel.de fact sheet PDF (measurements, bushy tail, diet: Lauraceae and Polyspora leaves).
- iNaturalist research-grade Ratufa indica photos (face analogue): obs 13930417 (head-on face),
  obs 106002104 (side head), 102975878 / 66521951 (side body), 253420423 (side head).
- No top view found; inferred from squirrels. Photo row reuses both images (nothing else found).

## 11. Data problems
- mapHip 0.2 -> 0.24; mapLegFront/Rear added.
- 2026-12-28: sizeCm 70 -> 100 and description "about 70 cm" -> "about 1 m" (+9 translations),
  per grube-messel.de (1 m, tail 60 cm) and Smithsonian (3 ft). mapLegFront 0.18 -> 0.11,
  mapLegRear 0.48 -> 0.35 (feet measured on the new FBX, longer tail). Wikipedia has no size/diet figures to check the
  description's 70 cm and leaf diet; left as is.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): big set eyes (0.12) with a pale ring, shorter blunter muzzle (snout 0.45 -> 0.36), cheeks, nose pad + nostrils, pale chin, whiskers, cupped round ears 0.2 -> 0.3. Face 1 -> 2. Tris 9.5k -> 12.4k.
- 2026-12-28 re-audit (5 rounds): the raised S-tail made the old model's tail 0.48 of length and
  a smooth sausage; tail now 60% of total (TAIL_LEN 0.78 -> 1.08), carried nearly level with a
  slight lift at root and tip, widened plume with staggered soft hair lobes for a fluffy outline,
  darker tip. Head shortened (head_len 0.17 -> 0.14, skull ~0.23 of head-body), broader blunt
  Ratufa-like face (snout 0.36 -> 0.31, snout_r 0.3/0.22 -> 0.36/0.26, cheek 0.1 -> 0.2, eye
  0.12 -> 0.14, brownish nose pad), hips raised over shoulders (0.24/0.29). Neck/shoulder crease
  filled. Tris 12.4k -> 11.2k. Dark patch behind the ear in close-ups is the ear's cast shadow.
