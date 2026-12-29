# Barylambda faberi

## 1. Identity
- Barylambda faberi Patterson 1937; Pantodonta (Barylambdidae). A pony-sized, heavy herbivore
  that "probably resembled a large ground sloth": small head, bear-like legs, massive tail
  (Wikipedia). Look-alike: a ground sloth (convergent).

## 2. Age
- Mid Paleocene - early Eocene, ~60-50 Ma (Tiffanian-Wasatchian); Colorado, Wyoming
  (Wikipedia). Game Paleogene: OK.

## 3. Size
- ~2.5 m long, ~650 kg (Wikipedia). sizeCm 250: OK.

## 4. Sexes and life stages
- Well-developed canines only in males (Wikipedia). Model: adult, canines not shown.

## 5. Body plan and proportions (FMNH mount photos, two angles; Bogdanov restoration)
- Hindquarters at least as high as the shoulders; deep barrel trunk; belly ~0.3-0.35 of height.
- Small head (~0.12 of length), short neck.
- Heavy, five-toed plantigrade limbs; massive tail vertebrae, tail ~0.3 of length, thick at the
  base (may have reared on hind legs and tail).
- No top view found: width inferred from the mount (broad pelvis).
- **Face landmarks:** FMNH skull/mount and restoration; tapir/pig-like muzzle as analogue: small head, deep blunt muzzle with upper-lip mass and moist nose, small eyes under a brow, small rounded ears low on the back of the head. Photos: refs_Barylambda/03, lf3/tapir/01.

## 6. Surface
- Unknown; restored with sparse hair. Normal map only.

## 7. Colour
- Unknown; olive-brown kept.

## 8. Posture and movement
- Slow plantigrade walker. mapHip 0.24 -> 0.30 (belly / height of the rebuilt FBX);
  mapLegFront/Rear set 0.24 / 0.64 (long tail).

## 9. Physiology and ecology
- Browser; grinding molars without shearing blades.

## 10. References
- https://commons.wikimedia.org/wiki/File:Barylambda_faberi.jpg (life restoration, side; best)
- https://commons.wikimedia.org/wiki/File:Barylambda_faberi_skeleton.jpg (FMNH mount, 3/4)
- https://commons.wikimedia.org/wiki/File:FMNH_Barylamda.jpg (FMNH mount, side; second source)
- https://en.wikipedia.org/wiki/Barylambda
- No top or front view found.

## 11. Data problems
- None besides the map fields above.

## Model log
- 2026-12-13: longer legs (belly 0.235 -> 0.30 of height) built as smooth columns (species-
  script tubes), deeper trunk. Verdict good; unverified in-game.
- 2026-12-14 face rework: set eyes 0.08 + brow, cheeks, jowls, upper-lip masses, nose pad + slit nostrils, cupped round ears placed on the head sides (ear_pos) instead of a disc on top; score 1 -> 2

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media lists): Tamura "Barylambda faberi" restoration (side, best), FMNH mount photo
  (side), Field Museum annual-report mount plate (three-quarter rear). No top view: inferred.
- r0 scored silhouette 1, face 1: thin stiff tail sticking up and back like a cone, head carried high and
  level with a big pig-disc nose.
- r1-r3: tail thick-based and tapering, hanging toward the ground (r 0.11 -> 0.135, angle -28 -> -40,
  curl -14, length 0.78 -> 0.85) as in Tamura and the mount; neck 20 -> 6 deg, head_tilt -8 (head low);
  head_len 0.27 -> 0.25, snout 0.6 -> 0.55, tip r 0.24 -> 0.20; nose pad 0.7 -> 0.4, nostrils
  0.32 -> 0.22. mapHip 0.30 -> 0.34 (measured belly/height). Tris 15.7k -> 15.4k. Unverified in-game.
- Colour unknown (Tamura pale grey-buff; model kept olive-brown).
