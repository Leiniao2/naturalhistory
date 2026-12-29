# Toxodon platensis - dossier

## 1. Identity
- *Toxodon platensis* Owen 1837, "Toxodon". Mammalia, Notoungulata, Toxodontidae. Game group Notoungulate: correct.
- Rhino-sized, barrel-bodied native South American hoofed mammal with a huge, deep head; no living kin.
- Closest living look-alikes: hippopotamus / rhinoceros body, hippo-like blunt broad muzzle (Horsfall 1913).

## 2. Age
- Pleistocene to latest Pleistocene/earliest Holocene (~2.6 Ma to ~12-16.5 ka) (en/es Wikipedia). Game Quaternary-Quaternary: OK.

## 3. Size
- Length ~2.7 m, mass ~1,000-1,200 kg (en Wikipedia). Hippo-sized (es Wikipedia).
- Lydekker 1894 skeleton: withers height / snout-rump length ~0.52 -> ~1.4-1.5 m at the withers.
- Game sizeCm 270: matches. No change.

## 4. Sexes and life stages
- No documented dimorphism in the body outline. Model: adult.

## 5. Body plan (Lydekker 1894 skeleton, checked on Museo de La Plata mount MLP2 (front-quarter) and Ghent/Senckenberg-style mount Em_Toxodon_platensis_1 (side); Horsfall 1913 life restoration)
- height : length ~0.52 (Lydekker), ~0.50 (Horsfall). Model 0.50.
- belly clearance / height ~0.30 (Lydekker), ~0.28 (Horsfall). Model 0.29.
- head ~0.22 of snout-rump length; skull + mandible about as deep as long, mandible deepest at the angle; skull broad across the cheek arches,
  muzzle broad and squared, narrower behind it (triangular from above: en/es Wikipedia).
- neck short and thick; head carried low (1912 mount posture; a 1994 study argues for a somewhat higher carriage - we use a moderate-low carriage as in Horsfall).
- hind limbs considerably longer than forelimbs (Wikipedia), but tall withers spines -> back about level, belly line rising to the rear.
- legs short, stout, held straight under the body (rhino-like, per newer limb analysis); three-toed feet, small hooves (es Wikipedia).
- tail short-moderate (~0.15-0.2 of length), hanging.
- eyes small, high on the side; ears small, rounded (restorations).
- Front view: MLP1 / MLP2 mounts (very wide barrel ribcage, width/length ~0.33). No full-body top view found (searched Wikimedia Commons and web;
  only skull/mandible dorsal views in papers, NHM Darwin cranium scan): top inferred from the ribcage width and the triangular skull.

## 6. Surface
- Thick, sparsely haired skin (inferred, as rhino/hippo; Horsfall shows a short coat). Normal map: skin.

## 7. Colour (inferred)
- Grey-brown, paler belly. Model grey-brown, countershaded.

## 8. Posture and movement
- Slow graviportal walk; small groups or solitary. mapStyle Ground, mapLegs 2 OK. mapHip 0.38 -> 0.34 (model belly line).

## 9. Physiology and ecology
- Ever-growing (hypselodont) bowed cheek teeth; flexible herbivore (browser to grazer by region). Savanna, plains, riverside.

## 10. References
- Side, skeleton: Lydekker 1894 / File:Toxodon_skeleton_2.png (best side profile)
- Side, mount: File:Em_-_Toxodon_platensis_-_1.jpg
- Front-quarter mounts: File:ToxodonMLP1.jpg (near front), File:ToxodonMLP2_(cropped).jpg (Museo de La Plata)
- Rear-quarter mount: File:Toxodon_skeleton_in_BA.JPG (Buenos Aires)
- Life restoration, side: Robert Bruce Horsfall 1913, File:Toxodon_platensis.jpg; pencil restoration File:Toxodon.jpg (side)
- Museum life model (front-quarter): File:Toxodon_platensis_model.jpg
- https://en.wikipedia.org/wiki/Toxodon , https://es.wikipedia.org/wiki/Toxodon , NHM Darwin cranium https://data.nhm.ac.uk/dataset/darwins-fossil-mammals
- Top: none found (see 5).

## 11. Data problems
- mapHip 0.38 -> 0.34 (fixed).
- sizeCm 270, ages, group, description: OK ("Darwin collected its skull" - he bought it from a farmer in Uruguay; acceptable wording).

## Face (face rework 2026-12-14)
- References: skull front/anterodorsal (File:Toxodon_platensis_skull_3.JPG), skull sides (File:Toxodon_skull.jpg, File:Toxodon_platensis_4354.jpg,
  Valencia cranium), Owen 1840 skull top view (File:Toxodon-Schaedel.jpg), Horsfall 1913 and pencil restorations (side), museum life model (front-quarter).
  No head-on life photo exists (extinct); the front is taken from the skull plus the restorations. Closest living look-alikes: hippo / rhino.
- Landmarks: skull broadest across the zygomatic arches (~1.4x the muzzle width), arches long and low; forehead broad and flat, profile
  nearly straight to a truncated, squared muzzle with a wide incisor arcade; nostrils terminal and high on the muzzle front; orbits small,
  high, set back over the end of the tooth row under a low rim; mandible very deep with a broad rounded angle; ears small (restorations).
- Old model: goggle eyes with a floating lid bar, lollipop ears on stalks, ball-shaped muzzle without nostrils or mouth, narrow tube head
  from the front (face 1). New: long low cheek arches + masseter bulk (wide head from the front), flat forehead plate, low brow ridges,
  small eyes (r 0.032, eye_t 0.40, eye_u 0.45), squared superellipsoid muzzle with nostril swellings and painted nostrils, overhanging
  upper lip over a receding chin, painted mouth line, small leaf ears angled out/back; max_tris 4500 -> 6000 (LOD0 12.9k -> 16.8k).

## Re-audit (2026-12-28, batch 19)
- Refs re-fetched (scratch b19/refs/wp_toxo, Wikipedia media lists): Toxodon_platensis.jpg (Horsfall 1913, side), Em_Toxodon_platensis_1 (mount, side), ToxodonMLP1 (mount, front-quarter), Toxodon_platensis_skull_3 (skull, front/dorsal), Valencia cranium (side), Toxodon_skeleton_in_BA (rear-quarter).
- r0 scores: proportions 2, silhouette 1 (head carried at withers height like a hippo; the mount and Horsfall carry it low, the head top ~0.7 of withers height and the muzzle near knee level), anatomy 1 (legs thin pillars, radius 0.095 for a 1-t animal; the mount's limbs and feet are much stouter), face 2, posture 1.
- Fixes: neck angle -12 -> -40 deg (0.28 -> 0.30 long), head pitch 36 -> 42; legs radius (0.095, 0.10) -> (0.118, 0.125), lower-leg taper 0.72 -> 0.80, feet 1.15x.
- r2: all items 2. LOD0 16760 tris (unchanged). Unverified in-game.
