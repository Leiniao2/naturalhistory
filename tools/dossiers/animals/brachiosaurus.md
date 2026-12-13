# Brachiosaurus altithorax (species id: brachiosaurus)

## 1. Identity
- Brachiosaurus altithorax Riggs 1903; Brachiosauridae, Sauropoda. The giraffe-like sauropod
  with forelimbs longer than the hind limbs. Look-alike: Giraffatitan brancai (Tanzania).

## 2. Age
- Morrison Formation (Salt Wash-Brushy Basin members), Late Jurassic, Kimmeridgian-Tithonian,
  ~154-153 Ma (Wikipedia). Game Jurassic: OK.

## 3. Size
- 18-22 m long (Wikipedia); Bivens 2022 skeletal 24.8 m along the centra. Mass 28.3-46.9 t,
  up to 56-58 t (Benson et al.). Humerus ~2.16 m (est.), femur 2.03 m. Head height ~9.4 m to
  12-13 m depending on neck posture. Game sizeCm 2200: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Brachiosaurus_altithorax_side_profile.png; Bivens skeletal)
- Withers ~6 m, the back sloping down to the hips (hip top ~0.8 of the withers).
- Trunk short: chest front to rear of thigh ~0.78 x withers height (side profile 160/205 px).
- Forelimb ~0.85 x withers height; belly clearance ~0.45 of the withers.
- Neck ~9.5 m, raised steeply (restorations 55-90 deg; S-curve flattening at the head);
  head ~0.7-0.8 m (Felch Quarry skull 70 cm), deep at the orbits, broad snout, arched nasal
  crest in front of and above the eyes, nostrils at its top.
- Tail relatively long for a brachiosaurid (20-25 % longer than Giraffatitan), held clear.
- Thumb claw on the manus; three outward claws on the pes.

## 6. Surface
- Pebbly sauropod skin (inferred). Geometry: crest, neck-base folds, muscle masses.

## 7. Colour
- Unknown (inferred): grey-green, darker mottled back, faint bands, pale belly/throat, a warm
  flush on the crest (kept from the old model).

## 8. Posture and movement
- Slow walk; high browser. mapHip 0.35 kept (hip joint 0.46 / height 1.47 = 0.31; 0.35 keeps
  the stride line under the chest).
- mapLegFront 0.38 / mapLegRear 0.52: the legs' real positions along the body (fraction of length
  from the snout, measured on the exported FBX), so the map gait swings the legs, not the neck and tail
  (MapFeatureFlap.cginc _StrideLegPos; the default spacing put the pairs at 25 % / 75 %).

## 9. Physiology and ecology
- High browser of conifers in Morrison floodplains.

## 10. References
- https://commons.wikimedia.org/wiki/File:Brachiosaurus_altithorax_side_profile.png (best side profile)
- https://commons.wikimedia.org/wiki/File:Brachiosaurus_altithorax_Skeletal.png (Bivens 2022)
- https://commons.wikimedia.org/wiki/File:Brachiosaurus_BW.jpg, Brachiosaurus_DB.jpg
- https://en.wikipedia.org/wiki/Brachiosaurus

## 11. Data problems
- None.

## Model log
- 2026-12-12: rebuilt on nh_sauropod (the old custom script had goggle-ball eyes, a thin
  giraffe neck, height = length, a short cone tail). Verdict good, unverified in-game.
