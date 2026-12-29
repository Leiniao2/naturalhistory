# Coryphodon eocaenus

## 1. Identity
- Coryphodon eocaenus (Owen 1846); Pantodonta, Coryphodontidae. A heavy, semi-aquatic,
  hippo-like early mammal. Look-alike: hippopotamus (convergent).

## 2. Age
- Genus late Paleocene to middle Eocene, 57-46 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- Shoulder ~1 m, length ~2.25-2.5 m (Wikipedia gives 2.5 m for the genus); C. eocaenus ~340 kg,
  other species up to 700 kg (Uhen & Gingerich 1995). Game sizeCm 225: within range (kept).

## 4. Sexes and life stages
- Males had larger canine tusks (Wikipedia). Model: adult male with visible tusks.

## 5. Body plan and proportions (Osborn 1898 skeleton via Stromer 1910; AMNH mount photo;
  Horsfall 1912 and Knight restorations)
- Shoulder height / total length ~0.40-0.45; belly clearance ~0.3-0.4 of shoulder height;
  back rising slightly to the hips. Barrel trunk, broad (width/length ~0.35-0.4).
- Long upper limbs, short lower limbs; stout; five toes with small hooves, spreading.
- Big head (~0.2 of length), short broad muzzle, flat skull roof, no proboscis; tusk-like
  upper canines; short neck, head carried low. Short tail. Small eyes, small rounded ears.
- **Face landmarks:** FMNH skull + Knight restoration, hippo as analogue: broad short muzzle with upper-lip pads covering the canine roots, tusk tips just showing; nostrils at the front of the nasal; small eyes high on the side behind the muzzle; small rounded ears on top; broad flat skull roof with low crest. Photos: refs/06 Knight, lf3/hippo/02.

## 6. Surface
- Sparsely haired thick skin (inferred, normal map).

## 7. Colour
- Unknown; dark grey-brown with darker back (kept).

## 8. Posture and movement
- Slow walker, wades in swamps. mapLegs 2. Fixed: mapHip 0.2 -> 0.35, mapLegFront 0.31,
  mapLegRear 0.81 (measured from the new FBX; snout = 0).

## 9. Physiology and ecology
- Browsed soft water plants and leaves; tiny brain (90 g). Diet Herbivore: OK.

## 10. References
- Side: Horsfall 1912 restoration (commons File:Coryphodon_testis.jpg).
- Front / three-quarter: Charles R. Knight painting (File:Knight_Coryphodon.jpg).
- Skeleton lateral: File:Hutchinson_coryphodon.jpg (mount photo);
  File:Coryphodon_skeleton_from_Stromer_E_1910_Lehrbuch_der_Palaozoologie (Osborn 1898 drawing).
- Skull: File:Coryphodon_Field_Museum.jpg, File:Coryphodon_lobatus.jpg.
- Top: no top view found (width inferred from the skull and ribcage; hippo as analogue).
- Text: https://en.wikipedia.org/wiki/Coryphodon

## 11. Data problems
- mapHip/mapLeg fields fixed (above). sizeCm 225 vs Wikipedia 2.5 m: sources vary, kept.

## Model notes (2026-12-13)
- r0: narrow tube body (w/L 0.28), stub legs, tapir/anteater snout with nose pad, no tusks.
- Final: broad barrel (width 0.31, barrel fill), shoulder 0.62 -> 0.90 / hip 0.95, columnar
  legs (nh_pal_pillar), 5 toes, short broad muzzle without nose pad, larger canine tusks.

## Model log
- 2026-12-14 face rework: hippo-like face: lip pads, cheek fill (removed the muzzle step), nasal bridge, chin, crest; canines shortened 0.32 -> 0.17; slit nostrils; set eyes 0.1 high; cupped round ears 0.15; snout_r 0.36/0.29 -> 0.32/0.25; score 1 -> 2

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): Horsfall 1912 "Coryphodon testis" (side, best), Harder "Coryphodon"
  (three-quarter), Knight "Coryphodon" (front/three-quarter pair), skulls (lateral, dorsal). Hippo used
  for the face analogue.
- r0 scored face 1: a short blunt hippo face with oversized eyes (0.10) and huge nostril slits on top;
  dip in the back between shoulder and haunch masses.
- r1-r2: muzzle longer (snout 0.30 -> 0.55, tip r 0.25 -> 0.21, snout_flat 1.3 -> 1.15) and head carried
  lower (head_tilt -8), as Horsfall; eyes 0.10 -> 0.075; nostrils 0.36 -> 0.26, lower on the tip;
  back filled (arch 0.03 -> 0.06, hip 0.95 -> 0.93, length 0.92 -> 0.95). Tris 19.6k -> 18.9k.
  Unverified in-game.
