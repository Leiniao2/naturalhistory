# Darwinius masillae

## 1. Identity
- Darwinius masillae Franzen et al. 2009 ("Ida"); Adapiformes, Cercamoniinae. Look-alike: a lemur.

## 2. Age
- Messel pit, Germany, middle Eocene ~47 Ma. Game Paleogene: OK.

## 3. Size
- Ida (juvenile): 58 cm total, head-body ~24 cm (Wikipedia). Game sizeCm 58: OK.

## 4. Sexes and life stages
- Type is a ~9-10 month old female. Model: Ida proportions.

## 5. Body plan and proportions (Ida slab, Franzen et al. 2009)
- Tail ~1.4x head-body; short rostrum, large forward eyes; grasping hands and feet with nails
  (no grooming claw, no toothcomb); hind legs longer than fore.
- **Face landmarks:** short pointed muzzle, very large forward-facing orbits with a postorbital bar, weak brow, dark wet nose (rhinarium) assumed as in lemurs, small lips, rounded mid-sized ears; refs: Lemur catta portraits (front, side), Darwinius skull CT and life reconstruction

## 6. Surface
- Fur outline preserved (soft fur).

## 7. Colour
- Unknown; grey-brown, pale underside (lemur-like, inferred).

## 8. Posture and movement
- Arboreal quadruped / climber. mapHip 0.42 -> 0.45, mapLegFront 0.13 / mapLegRear 0.4 added (from the exported FBX).

## 9. Physiology and ecology
- Last meal fruit and leaves.

## 10. References
- https://en.wikipedia.org/wiki/Darwinius ; Commons refs via refs.sh. No top view found
  (Ida slab is a dorsoventral view of the skeleton).

## 11. Data problems
- None. Model log: 2026-12-13 ferret-like -> lemur-like: longer legs (hind higher), snout
  0.45 -> 0.36, larger forward eyes, tail 1.0 held out behind; good.

## Model log
- 2026-12-13 face rework: lemur-like face (closest living analog Lemur catta; Messel skull): nh_pal_quad primate face with a longer pointed muzzle, big forward orange-brown eyes set in rimmed orbits with lids, light brow, dark rhinarium with side nostrils, mouth line, cupped round ears; face 0/0 -> 2/1.5; tris 8.8k -> 13.0k
- 2026-12-28 model-iterate (batch 28), 3 rounds. Refs added: Ida slab PMO 214.214 (lateral, Wikipedia),
  skull micro-CT (Franzen et al. 2009 PLoS ONE fig. 4; no life restoration in the paper - the Bocianowski /
  van Hulsen artworks are not on open sources), iNaturalist research-grade Eulemur fulvus photos (face front,
  three-quarter; plain-coated lemur used as the colour/face analog instead of ring-tailed Lemur catta).
  Changes: face recoloured as a brown-lemur dark mask over muzzle, orbits and crown (face_col); eyes 0.14 -> 0.12
  sunk deeper (eye_sink 0.5 -> 0.7), brow 0.35 -> 0.2; head narrower/lower (head_w 0.52 -> 0.48, head_h 0.46 -> 0.42);
  cupped ears; tail thicker and bushier (tail_r 0.036 -> 0.05) and carried in a low arch (angle 12 -> 28 deg),
  slimmer thighs (hind_r 0.054 -> 0.047, top view less bulbous); detail skin -> fur. Longest side still the body+tail
  length. Tris 12956 -> 12745. Face scores ~1.5: reads as a lemur, but the dark mask is inferred (colour unknown).
