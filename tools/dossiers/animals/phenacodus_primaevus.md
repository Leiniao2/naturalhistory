# Phenacodus primaevus

## 1. Identity
Phenacodus primaevus Cope 1873; "Condylarthra", Phenacodontidae: early hoofed mammal. Look-alike: a long-tailed, long-bodied small ungulate between a tapir and a dog in build.

## 2. Age
Late Paleocene to middle Eocene, ~57-48 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
~1.5 m long, up to 56 kg, slight build (Wikipedia). sizeCm 150: OK.

## 4. Sexes and life stages
Unknown. Adult.

## 5. Body plan and proportions (AMNH mount / Cope's skeleton figure)
- Arched back, strong lumbar region, long powerful tapering tail (~0.4 of length), comparatively feeble forequarters (Wikipedia, after Osborn).
- Five toes, digitigrade, small hooves, middle toe largest.
- Head moderately long, low, with a tapering snout.
- Restorations (Harder, Horsfall): trunk depth ~ leg length, back arched, head moderately long with a blunt muzzle.
- Model: tail was a bushy club (tail_bush 0.45) -> long heavy tapering tail (r 0.08); trunk deepened 0.16 -> 0.21 and widened 0.14 -> 0.18, arch 0.06, hip 0.6 -> 0.67; thicker legs; short thick neck; blunt wedge head (snout 0.62).
- **Face landmarks:** Harder/Horsfall restorations and skull; pig/tapir-like ungulate muzzle as soft-tissue analogue: moderately long blunt muzzle, upper lip over the jaw, small moist nose; eyes mid-head under a brow; upright pointed ears ~0.26 head units. Photos: refs/01_Phenacodus, lf/pig/03.

## 6. Surface
Short coat; bake only.

## 7. Colour (inferred)
Olive-brown with darker back, pale belly.

## 8. Posture and movement
Walker; mapStyle Ground. mapHip 0.40 -> 0.32, mapLegFront 0.23, mapLegRear 0.62 (from FBX).

## 9. Physiology and ecology
Browser and fruit-eater of open woodland.

## 10. References
- https://en.wikipedia.org/wiki/Phenacodus (size, toes, back, tail)
- Commons File:Phenacodus.jpg (Heinrich Harder c.1920 restoration, side/3-4; striped coat, long tail)
- Commons File:Phenacodus_Horsfall.jpg (R. Bruce Horsfall restoration, side; 2nd source)
- Only two images could be fetched (Commons HTTP 429); no skeleton photo, front or top view; repeated in the before/after photo row.
- No top view found; inferred from the skeleton.

## 11. Data problems
None.

## Model log
- 2026-12-14 face rework: set eyes + brow, cheeks, jowls, upper-lip flews, nose pad + slit nostrils, flat muzzle sides, cupped pointed ears 0.26; score 1 -> 2
- 2026-12-28 re-audit (b24). Refs now (Wikipedia article images): Phenacodus_AMNH mount
  (side; arched back highest over the loins, hips above the withers, short stout limbs),
  Phenacodus_primaevus_skeleton (skull close-up: long low skull, deep mandible with a strong
  angle, mid-skull orbit), PSM_V27 Cope skeleton figure, Knight_Phenacodus (side/three-quarter,
  barred coat), Phenacodus_NT (N. Tamura, side: tapir-like head, deep body, thick tail).
  r0 scores: proportions 1 (legs/length 0.098, sagging body), silhouette 1 (wedge tail),
  anatomy 1, face 1. Rebuilt on nh_loft_ungulate (lofted trunk/neck/head/limbs): trunk
  0.75 m shoulder-to-rump with the back rising to the loins (withers ~0.52, loins ~0.58 m),
  belly 0.24 m (0.41 of height), head 0.195 m pitched 28 deg with a jaw angle (deep mandible
  at t 0.3-0.45), blunt deep muzzle, small rounded ears, set eyes; legs thicker (x1.2-1.3),
  three small hooves per foot (digits II-IV); tapering tail base r 0.065, ~0.55 m; faint dark
  bars on the back (inferred). detail skin -> fur. Tris 15027 -> 13480.
  Face scores 1-2: tapir/horse-like generalized ungulate face after the Tamura restoration;
  the real soft tissue is unknown. Data: mapHip 0.32 -> 0.41 (belly 0.239 / height 0.578).
  Unverified in-game.
