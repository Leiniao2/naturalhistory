# Patagotitan mayorum

## 1. Identity
- Patagotitan mayorum Carballido et al. 2017; titanosaur (Lognkosauria), Sauropoda. A giant
  wide-gauge, long-necked plant-eater of mid-Cretaceous Patagonia.
- Closest look-alikes: Argentinosaurus, Dreadnoughtus, Notocolossus (no living analogue; skin
  and bulk by analogy with elephants).

## 2. Age
- Cerro Barcino Formation, Cerro Castaño Member, late Albian; dated ~101.6 Ma (Wikipedia,
  Carballido et al. 2017). Game: Cretaceous-Cretaceous. OK.

## 3. Size
- Length 37 m (Carballido et al. 2017), 31 m (Paul 2019, 2024). Mass 69 t (Carballido 2017;
  range 44-78 t), 50-55 t (Paul 2019), 55.7 t (Campione & Evans 2020), 57 t (Otero & Carballido
  2020). Femur ~2.38 m; humerus ~70 % of femur (Wikipedia).
- Game sizeCm 3700 -> 3100 (2026-12-12, approved by the user): 31 m follows Paul 2019 (The
  Princeton Field Guide to Dinosaurs, 2nd ed.; 31 m, 50-55 t) and Paul 2024 (3rd ed.; 31 m, 57 t);
  Carballido et al. 2017's 37 m / 69 t is the describers' first estimate. Mass in the description
  50-57 t (Paul 2019-2024; Campione & Evans 2020 55.7 t; Otero & Carballido 2020 57 t).

## 4. Sexes and life stages
- Six young-adult individuals known; no dimorphism known. Model: adult.

## 5. Body plan and proportions (Paul-style skeletal, side restorations on Commons)
- Trunk short (about 10 dorsal vertebrae): shoulder-hip ~0.19 of length; back height at the
  hips ~0.9 x the trunk length (restoration 2019: 200 px / 220 px).
- Neck ~11-12 m (~1.8-2 x trunk), raised; restorations range from ~40 deg to near vertical.
- Tail ~12 m (~2.2 x trunk), thick at the base, tapering, the tip near the ground.
- Belly clearance ~0.4 of back height. Torso depth ~0.6 of back height. Very broad barrel.
- Limbs columnar, wide gauge; forelimb about as long as the hind limb (long metacarpals); back
  roughly level.
- Manus: horseshoe of metacarpals, no phalanges or claws (titanosaurs). Pes: three large claws
  on digits I-III turned outward, IV-V reduced.
- Head unknown for Patagotitan; titanosaur skulls (Sarmientosaurus, Tapuiasaurus): ~1 m for a
  30 m animal, broad rounded snout, raised nasal region, orbits high in the rear half.

## 6. Surface
- Titanosaur skin impressions (embryos, Saltasaurus): small pebbly tubercles, larger rosettes.
  Osteoderms are known in lithostrotians; none reported for Patagotitan (restorations that show
  them are speculative). Geometry: muscle masses, neck-base folds; pebbles in the normal map.

## 7. Colour
- Unknown (inferred). Model keeps slate grey with a warm brown back, faint bands, paler belly.

## 8. Posture and movement
- Slow ambling walk; resting stance square. mapStyle Ground, mapLegs 2. mapHip = hip joint
  height / model height = 0.54 / 1.37 = 0.40 (was 0.5). mapLegFront 0.43 / mapLegRear 0.56
  (measured on the exported FBX: mean foot y as a fraction of length from the snout).

## 9. Physiology and ecology
- High browser/grazer of open floodplain woodland; herds or loose groups (several individuals
  died together).

## 10. References
- https://commons.wikimedia.org/wiki/File:Patagotitan_restoration_2019.png (best side profile)
- https://commons.wikimedia.org/wiki/File:Patagotitan_TD.png (skeletal-style life profile)
- https://commons.wikimedia.org/wiki/File:Patagotitan_at_dawn.png (scene)
- https://commons.wikimedia.org/wiki/File:AMNHTitanosaur.jpg (AMNH mounted cast)
- https://en.wikipedia.org/wiki/Patagotitan (sizes, age, limb ratios)

## 11. Data problems
- mapHip 0.5 -> 0.4 (fixed, matches the new model).
- sizeCm 3700 -> 3100 and the description "about 37 metres ... 55-60 tonnes" -> "about 31
  metres ... 50-57 tonnes" in English and all 9 translations (also tools/newspecies/cretaceous*.json
  and the portrait prompt). Balance (tools/balance-sim probe, Cretaceous, 5 per matchup): stats
  are hand-set 16/20/60/1 and the size-derived raw 21/26/77 did not change; it still wins every
  duel but the mosquito's (36/37 after vs 34/35 before, the pool grew with other sessions' data).

## Model log
- 2026-12-12: rebuilt on the new shared builder nh_sauropod.py (was nh_cre_dino tubes). See
  scratchpad log; verdict good, unverified in-game.
- 2026-12-14 (leg splay): wide-gauge stance through nh_sauropod's opt-in Leg.splay (Wilson &
  Carrano 1999), scaled from Saltasaurus segment by segment to this leg's joint heights: hind
  0/0.024/0.052/0.063/0.069/0.072, fore 0/0.022/0.042/0.058/0.066/0.070 (builder units, top -> sole);
  femur/humerus ~12 deg out, shin/forearm ~5 deg. Width/length 0.205 -> 0.228. FBX re-measured:
  front 0.431, rear 0.563, hip 0.395: species.json 0.43/0.56/0.4 unchanged. Verified in Unity
  (quarter + top).
