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
- **Face landmarks:** long low hornless skull, small eyes far back; straight nasal bridge ending in a blunt overhang above a deep retracted nasal notch with the nostril in it; heavy prehensile upper lip hanging over a short, set-back lower lip, pointed in the middle; deep rounded cheeks; downward tusk-like incisors; mid-sized rhino ears; refs: Bogdanov 'Indricotherium11' head, AMNH skull (Granger & Gregory), rhino head mount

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
- 2026-12-13 face rework: small eyes set in carved orbits with lid caps under a brow, side nostrils on the snout tip, fused prehensile upper-lip roll and mouth line, cupped pointed ears; still reads generic (face 0/1 -> 1/1): long rhinocerotoid face lacks the deep nasal notch and the overhanging lip mass of restorations
- 2026-12-14 face pass 2: nasal overhang + notch carved round the set-back nostril (new nostril_back), heavy hooked upper lip over a set-back lower lip, deep cheeks, incisors moved under the lip; max_tris 20000 -> 16000 (LOD0 23.1k -> ~19.8k); face 1 -> 2
- 2026-12-28 model-iterate (batch 28), 4 rounds. Refs (Wikipedia media): Bogdanov restoration (side),
  P. transouralicum skull cast (front), skull illustration (side), AMNH skull (three-quarter), herd paintings
  (Wikipedia, side/three-quarter), Knight (three-quarter), AMNH foot. Changes: head_len 0.33 -> 0.40 (the skull
  is long and low; head now ~0.45 of the trunk as in Bogdanov's restoration); feet were boot-like pads wider
  than the shins (foot_r 0.095 -> 0.078, smaller toe lobes), now columnar like the restorations; nostrils were
  round black beads in the nasal notch that read as a second eye -> slits (side -> slit, 0.3 -> 0.24).
  Tris 19826 -> ~20.4k (hero). Longest side is still body length (h/L 0.66).
