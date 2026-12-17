# Argentinosaurus huinculensis

## 1. Identity
- Argentinosaurus huinculensis Bonaparte & Coria 1993; titanosaur (Lognkosauria?), Sauropoda.
  One of the heaviest land animals. Look-alikes: Patagotitan, Futalognkosaurus.

## 2. Age
- Huincul Formation, Neuquen. Wikipedia infobox currently says Albian ~106 Ma; the Huincul
  Formation is usually dated Cenomanian-Turonian (~97-93.5 Ma). Either way Cretaceous: game OK.

## 3. Size
- Length 30 m (Bonaparte & Coria 1994; Carpenter 2006), 30-35 m (Paul 1994), 35 m or more
  (Paul 2019), 39.7 m (Sellers et al. 2013). Mass 73 t (Mazzetta et al. 2004), 65-75 t (Paul
  2019), 75-80 t (Paul & Larramendi 2023). Dorsal vertebra 1.59 m tall; fibula 1.55 m; femur
  ~2.5 m (est.). Game sizeCm 3200: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Known only from vertebrae, ribs, fibula, femur shaft: restored after Patagotitan and other
  lognkosaurs (restorations Argentinosaurus_BW, Argentinosaurus_TD; Sellers et al. 2013 mount).
- Short, very deep and broad trunk; shoulders at or slightly above hip height; neck raised
  ~40-50 deg in restorations; belly clearance ~0.4 of back height; long tapering tail.
- Wide gauge; clawless column manus; 3 outward pes claws.

## 6. Surface
- Pebbly titanosaur skin (inferred). No osteoderms known for Argentinosaurus: the old model's
  back bumps were dropped.

## 7. Colour
- Unknown: grey with darker spots, paler belly (kept from the old model).

## 8. Posture and movement
- Very slow walk (7.2 km/h max, Sellers et al. 2013; ~5.7 km/h, 2025). mapHip 0.5 -> 0.4
  (hip joint 0.55 / model height 1.45 = 0.38).
- mapLegFront 0.38 / mapLegRear 0.51: the legs' real positions along the body (fraction of length
  from the snout, measured on the exported FBX), so the map gait swings the legs, not the neck and tail
  (MapFeatureFlap.cginc _StrideLegPos; the default spacing put the pairs at 25 % / 75 %).

## 9. Physiology and ecology
- Bulk browser of mid-Cretaceous Patagonian floodplains.

## 10. References
- https://commons.wikimedia.org/wiki/File:Argentinosaurus_BW.jpg (best side profile)
- https://commons.wikimedia.org/wiki/File:Argentinosaurus_TD.png
- https://commons.wikimedia.org/wiki/File:Argentinosaurus_skeleton_PLoS_ONE.png
- https://commons.wikimedia.org/wiki/File:Argentinosaurus_DSC_2943.jpg (mounted cast)
- https://en.wikipedia.org/wiki/Argentinosaurus

## 11. Data problems
- mapHip 0.5 -> 0.4 (fixed).

## Model log
- 2026-12-12: rebuilt on nh_sauropod (was nh_cre_dino). Verdict good, unverified in-game.
- 2026-12-14 (leg splay): wide-gauge stance through nh_sauropod's opt-in Leg.splay (Wilson &
  Carrano 1999), scaled from Saltasaurus segment by segment to this leg's joint heights: hind
  0/0.024/0.052/0.064/0.070/0.073, fore 0/0.025/0.047/0.063/0.072/0.075 (builder units, top -> sole);
  femur/humerus ~12 deg out, shin/forearm ~5 deg. Width/length 0.221 -> 0.243. FBX re-measured:
  front 0.382, rear 0.518, hip 0.380 (unchanged from before the splay): species.json 0.38/0.51/0.4
  left as is. Verified in Unity (quarter + top).
