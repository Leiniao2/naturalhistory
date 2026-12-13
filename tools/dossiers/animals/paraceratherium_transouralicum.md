# Paraceratherium transouralicum

## 1. Identity
- Paraceratherium transouralicum (Pavlova 1922), syn. Indricotherium; Paraceratheriidae,
  Rhinocerotoidea. Giant hornless browsing rhino. Look-alikes: other indricotheres
  (Urtinotherium); living relatives rhinos and tapirs (lip, skin).

## 2. Age
- Early-late Oligocene, ~34-23 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- Shoulder 4.8 m, body length 7.4 m, 15-20 t (Wikipedia, after Fortelius & Kappelman 1993);
  some estimates 9.1-14.6 t. Skull ~1.3 m, neck 2-2.5 m, femur ~1.5 m. Game sizeCm 750: OK.

## 4. Sexes and life stages
- Some skulls with domed foreheads suggested sexual dimorphism (uncertain). Model: adult.

## 5. Body plan and proportions (Bogdanov restoration "Indricotherium11"; AMNH and
   Kazakhstan mounts)
- Trunk (withers to rump) ~1.25x shoulder height; belly clearance ~0.45 of shoulder height;
  back slopes down from the withers to the hips.
- Long neck held ~35-40 deg up; skull 0.27 of shoulder height, long and low.
- Long, pillar-like, near-straight legs (graviportal), three-toed (tridactyl) feet.
- Down-pointing tusk-like upper incisors; prehensile upper lip or short tapir-like proboscis.
- Ears: small in most restorations; large elephant-like ears proposed (controversial). Model
  uses moderate pointed ears.
- Tail short, to about the hocks.

## 6. Surface
- Thick, nearly hairless rhino-like skin with folds behind the shoulder and in front of the
  thigh (geometry: big folds; fine wrinkles: normal map).

## 7. Colour
- Unknown: grey, paler below (inferred from rhinos).

## 8. Posture and movement
- Slow walking browser. mapStyle Ground, mapLegs 2, mapHip 0.38: OK. Long neck -> set
  mapLegFront/mapLegRear from the FBX (see log).

## 9. Physiology and ecology
- Browsed tree leaves up to ~7 m; open woodlands of Central Asia.

## 10. References
- refs_ind/02 Indricotherium11.jpg (Bogdanov, side life restoration; best side profile)
- refs_ind/03 Paraceratherium AMNH (mount, oblique three-quarter)
- refs_skel/02 Paraceratherium mount, Kazakhstan (three-quarter, second angle)
- refs_skel/01 mount with person (front three-quarter: narrow trunk, pillar legs)
- refs/01 P. transouralicum skull with Granger (skull lateral)
- No top view found: width inferred from front views of mounts (trunk narrow for its height).
- https://en.wikipedia.org/wiki/Paraceratherium

## 11. Data problems
- None (sizeCm, ages, map fields agree). Added mapLegFront 0.42 / mapLegRear 0.84 (long neck; measured from the exported FBX: mean y of the ground-contact vertices of each leg pair).

## Model log
- 2026-12-12: trunk 0.92 -> 1.15 (withers-rump ~1.25x shoulder, was ~1.0), deeper chest,
  thicker haunch, more columnar hind legs (hock 0.15 -> 0.06), smooth fill from shoulder and
  haunch into the legs (removed the groove at knee/elbow), smaller ears, thicker tufted tail,
  lighter folds, voxel 0.016 -> 0.012. Tris 14.4k -> 20.4k. Verdict improved, 6 rounds.
