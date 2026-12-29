# Taeniolabis taoensis

## 1. Identity
- Taeniolabis taoensis (Cope 1882); Taeniolabididae, Multituberculata. The largest
  multituberculate. Look-alike: a beaver/wombat with a short blocky head and a thin tail.

## 2. Age
- Early Paleocene (Danian, ~65-64 Ma; Puercan), Nacimiento Fm. NM, also Saskatchewan and
  Colorado (Wikipedia). Game Paleogene: OK.

## 3. Size
- Mass up to 34 kg, average ~22.7 kg, "about the size of a modern beaver"; skull ~16 cm
  (Wikipedia). Length ~80 cm is consistent (beaver ~75-90 cm with tail). Game sizeCm 80: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (N. Tamura restoration; skull photos; head sketch)
- Head big and blocky, ~1/5 of body length; deep skull with wide zygomatic arches; short
  wide blunt snout; a pair of large, procumbent gnawing lower and upper incisors (only the tips
  show in life).
- Body heavy, barrel-shaped; legs short and stout, plantigrade, five-toed with claws.
- Tail thin, ~0.3 of total length (restoration).
- Eyes mid-side of head; small rounded ears.
- Face landmarks (Taeniolabis skull: short, deep and broad with huge zygomatic arches; beaver / marmot as the living face analogue): small eyes set in, broad cheeks, blunt muzzle with whisker pads, small nose with side nostrils, two big chisel incisors showing under the lip, small rounded ears.

## 6. Surface
- Short fur (normal map).

## 7. Colour
- Unknown. Restoration: tawny brown, paler belly (inferred).

## 8. Posture and movement
- Quadrupedal walker, possibly a digger. Game Ground, mapLegs 2.
  Measured on the new FBX: legs at 0.27 / 0.66 of length -> mapLegFront 0.27, mapLegRear
  0.66 added; hip/shoulder joint ~0.44-0.50 -> mapHip 0.18 -> 0.45.

## 9. Physiology and ecology
- Herbivore (tough plants, seeds); forest/plain. Game Herbivore: OK.

## 10. References
- File:Taeniolabis_NT_small.jpg - N. Tamura life restoration, side (best side view).
- File:Taeniolabis.jpg - head sketch, three-quarter (second artist).
- File:Taeniolabis_taoensis.jpg - skull and jaw, lateral (museum).
- File:Taeniolabis_taoensis.png - skull dorsal/ventral (top view of the skull).
- No body top or front view found; inferred from the skull width and beavers/wombats.

## 11. Data problems
- mapHip 0.18 -> 0.45; mapLegFront/Rear added. Description OK.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes, broad cheeks, puffy whisker pads + whiskers, smoother skull roof (sculpt), small dark nose pad + nostrils, chisel incisors side by side, cupped round ears 0.14 -> 0.2. Face 1 -> 2. Tris 11.5k -> 16.0k.

## Re-audit 2026-12-28 (model-iterate, 2 rounds)
- Refs fetched: Commons Taeniolabis_NT_small.jpg (N. Tamura, side), Taeniolabis.jpg (head sketch, 3/4),
  Taeniolabis_taoensis.jpg (skull, lateral + dorsal). Face analogue: beaver/capybara/marmot (blunt rodent-like face).
- Old: a huge balloon head (head_len 0.31, width 0.58) merged with a thick neck into one front hump, long projecting
  incisors, short thick tail, low body.
- New: head 0.31->0.26 with width 0.58->0.43 and a slightly longer muzzle (0.45->0.50), cheeks 0.14->0.10, eye
  0.075->0.085, neck slimmer and a little longer/raised (r 0.15->0.125), incisors 0.17->0.12, body raised (shoulder
  0.42->0.46, hip 0.45->0.48; belly clearance/height 0.19->0.25), tail longer and thinner (0.45/0.042 -> 0.55/0.036)
  as in the Tamura restoration.
- Left: small cupped ears are builder shells (bake slightly dark); legs builder pillars.
- LOD0 15971 -> 15652 tris. Unverified in-game.
