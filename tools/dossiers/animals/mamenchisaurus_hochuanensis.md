# Mamenchisaurus hochuanensis

## 1. Identity
- Mamenchisaurus hochuanensis Young & Zhao 1972; Mamenchisauridae, Eusauropoda. A
  sauropod with an extremely long neck (19 cervicals). Look-alikes: Omeisaurus, M. youngi.

## 2. Age
- Upper Shaximiao Formation, Sichuan; Late Jurassic, probably Oxfordian (~160 Ma). Game
  Jurassic: OK.

## 3. Size
- 21-22 m long; neck 9.3 m. Mass: Young & Zhao 45 t; volumetric 14-18.2 t (Wikipedia).
  Game sizeCm 2200: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Mamenchisaurus_TD.png, M. youngi restoration, Field Museum mount)
- Neck ~42 % of length, nearly straight with an upward bend at the base (M. youngi study);
  head ~2.3-2.5 x hip height in restorations.
- Trunk short and deep (12 dorsals): hip height / trunk ~0.85; shoulders about as high as the
  hips. Tail medium (35 caudals, ~37 % of length).
- Skull unknown in the holotype; mamenchisaurid skulls deeper than diplodocids', spatulate
  teeth. Thumb claw; three outward pes claws.
- A tail club (four fused caudals) in ZDM0126, only possibly M. hochuanensis: not modelled.

## 6. Surface
- Pebbly skin (inferred). Geometry: neck-base folds, mouth groove.

## 7. Colour
- Unknown: rusty red-brown back with darker spots, tan flanks, cream belly (kept).

## 8. Posture and movement
- Slow walk; mid-to-high browser. mapHip 0.35 -> 0.3: keeps the stride line (0.31 of the
  1.05 height) below the upturned neck base while covering the legs below the belly.
- mapLegFront 0.48 / mapLegRear 0.6: the legs' real positions along the body (fraction of length
  from the snout, measured on the exported FBX), so the map gait swings the legs, not the neck and tail
  (MapFeatureFlap.cginc _StrideLegPos; the default spacing put the pairs at 25 % / 75 %).

## 9. Physiology and ecology
- Browser of Sichuan floodplain forests.

## 10. References
- https://commons.wikimedia.org/wiki/File:Mamenchisaurus_TD.png (best side profile)
- https://commons.wikimedia.org/wiki/File:Mamenchisaurus_youngi_steveoc_86.jpg
- https://commons.wikimedia.org/wiki/File:Mamench_DB.jpg
- https://en.wikipedia.org/wiki/Mamenchisaurus

## 11. Data problems
- mapHip 0.35 -> 0.3 (fixed).

## Model log
- 2026-12-12: rebuilt on nh_sauropod (was nh_jur_quadruped, 6.4 units long with a tiny body
  and stick legs). Verdict good, unverified in-game.
