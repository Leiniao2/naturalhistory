# Saltasaurus loricatus

## 1. Identity
- Saltasaurus loricatus Bonaparte & Powell 1980; Saltasauridae, Titanosauria. A small armoured
  titanosaur, the first sauropod known to have osteoderms. Look-alikes: Neuquensaurus,
  Rocasaurus.

## 2. Age
- Lecho Formation, Salta, Argentina, early Maastrichtian, ~70-68 Ma (Wikipedia). Game
  Cretaceous: OK.

## 3. Size
- Estimates disagree: 6 m (Powell); 8.5 m, 2.5 t (Paul 2010); 12.8 m, 6.87 t (Henderson);
  Commons size chart 10 m. Game sizeCm 1200 (Henderson-like) left as is; listed for the user.

## 4. Sexes and life stages
- Unknown. Model: adult. Eggs/nesting: Auca Mahuevo (titanosaur eggs).

## 5. Body plan and proportions (Saltasaurus_dinosaur.png side restoration, Saltasaurus_TD.png,
   Saltasaurus_size.png silhouette, Saltasaurus_environment.jpg)
- Relatively short neck of shortened vertebrae, raised ~30-40 deg in restorations; small,
  short broad-snouted titanosaur skull.
- Extremely wide belly (Wikipedia), wide-gauge stance, short stout limbs with short hands
  and feet; no manus claw (titanosaur).
- Tail ~0.45 of length in restorations, thinning to a slim end.
- Model (FBX, builder units): L 1.933, H 0.648, W/L 0.20 (barrel 1.84 m wide on a ~9.6 m
  build), hip joint 0.36.
- No front or top view found: width inferred from "extremely wide" belly and other titanosaurs.

## 6. Surface
- Osteoderms: oval plates up to ~12 cm long (keeled or spiked, possibly in rows along the back)
  set in a continuous mosaic of ~7 mm ossicles (Wikipedia). Geometry: ~70 low oval plates in
  four loose rows each side over the back, flanks and tail base; ossicles = skin tubercles +
  baked scales.

## 7. Colour
- Unknown: sandy brown, darker plates, pale belly (kept).

## 8. Posture and movement
- Graviportal walker, could not run. mapHip 0.5 -> 0.55 (hip joint 0.36 / model height 0.648).
  mapLegFront 0.31 / mapLegRear 0.53: mean foot y as a fraction of length from the snout,
  measured on the exported FBX.

## 9. Physiology and ecology
- Herbivore; cylindrical teeth with spatulate tips.

## 10. References
- https://commons.wikimedia.org/wiki/File:Saltasaurus_dinosaur.png (side restoration, plates)
- https://commons.wikimedia.org/wiki/File:Saltasaurus_TD.png (two individuals, side/rearing)
- https://commons.wikimedia.org/wiki/File:Saltasaurus_environment.jpg (three-quarter, herd)
- https://commons.wikimedia.org/wiki/File:Saltasaurus_size.png (silhouette, proportions)
- https://en.wikipedia.org/wiki/Saltasaurus
- No front view, no top view found.
- https://public.websites.umich.edu/~wilsonja/Titanosauria/Locomotion.html and Wilson & Carrano
  1999 (Paleobiology 25): wide-gauge trackways; titanosaur femora angled outward, knee condyles
  bevelled, proximal femur deflected medially.
- Commons Opisthocoelicaudia mount (Warsaw), three-quarter front: outward-angled limbs of a
  saltasaurid relative.

## 11. Data problems
- sizeCm 1200: sources disagree (8.5 vs 12.8 m); not changed.
- mapHip 0.5 -> 0.55; mapLegFront/mapLegRear added.

## Model log
- 2026-12-14: rebuilt on nh_sauropod (was nh_cre_dino: short thick conical tail, low neck).
  Wide barrel, raised neck, long thin tail, scattered oval plates added in the species
  script. Verdict good. In Unity the previous export (r2, shorter tail) was shown; the final
  tail change was not yet imported at check time.
- 2026-12-14 (leg splay): nh_sauropod got an opt-in Leg.splay; the legs splay outward per
  joint (hind 0/0.08/0.17/0.21/0.23/0.24 m, fore 0/0.09/0.19/0.25/0.28/0.29 m, top -> sole):
  femur/humerus ~12 deg out, shin/forearm ~5 deg. Width/length 0.196 -> 0.228. Plates now come
  through the builder's crisp hook (same mesh). mapLegFront 0.313, mapLegRear 0.529 -> 0.532,
  mapHip 0.555: species.json 0.31/0.53/0.55 unchanged. Verified in Unity (quarter view).
