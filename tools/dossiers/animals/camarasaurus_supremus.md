# Camarasaurus supremus

## 1. Identity
- Camarasaurus supremus Cope 1877; Camarasauridae, Macronaria. The commonest Morrison
  sauropod; C. supremus is its largest species. Look-alikes: C. lentus, Europasaurus (dwarf).

## 2. Age
- Morrison Formation (Brushy Basin Member), Kimmeridgian-Tithonian, ~155-143 Ma (Wikipedia).
  Game Jurassic: OK.

## 3. Size
- 18 m, 24 t (Paul 2024); ~23 m, 42.3 t (Foster 2020). Bivens 2022 skeletal: 17.14 m along
  the centra. Game sizeCm 1800: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Camarasaurus_TD.png; Bivens C. supremus skeletal multiview)
- Short, deep trunk (chest front to rear thigh ~0.34 of horizontal length); slightly taller
  at the shoulders than the hips (humerus ~77 % of femur; tibia ~60 % of femur).
- Neck of 12 cervicals with long overlapping cervical ribs, raised ~45-55 deg in skeletals,
  bending forward at the head; head inclined down ~15 deg in some studies.
- Skull proportionally large, short and boxy; enlarged external nares make an arched
  forehead; 13-14 spoon-shaped teeth per side above, 13 below.
- Tail ~0.45 of horizontal length, tapering to a thin end near the ground.
- Thumb claw on the manus; three outward pes claws.

## 6. Surface
- Pebbly skin (inferred). Geometry: forehead arch, jaw, neck-base folds, mouth groove.

## 7. Colour
- Unknown: grey-brown, paler belly, faint darker bands (kept).

## 8. Posture and movement
- Slow walk; mid-height browser. mapHip 0.6 -> 0.5 (hip joint 0.50 / model height 0.99).
- mapLegFront 0.33 / mapLegRear 0.47: the legs' real positions along the body (fraction of length
  from the snout, measured on the exported FBX), so the map gait swings the legs, not the neck and tail
  (MapFeatureFlap.cginc _StrideLegPos; the default spacing put the pairs at 25 % / 75 %).

## 9. Physiology and ecology
- Coarse browser (robust spoon teeth), herds suspected from bonebeds.

## 10. References
- https://commons.wikimedia.org/wiki/File:Camarasaurus_TD.png (best side profile)
- https://commons.wikimedia.org/wiki/File:Camarasaurus_supremus_Skeletal_Multiview.png
- https://commons.wikimedia.org/wiki/File:AMNH_467_Camarasaurus_skull.jpg
- https://en.wikipedia.org/wiki/Camarasaurus

## 11. Data problems
- mapHip 0.6 -> 0.5 (fixed).

## Model log
- 2026-12-12: rebuilt on nh_sauropod (was nh_jur_quadruped: stubby short neck, cone tail,
  protruding teeth on a box). Verdict good, unverified in-game.
