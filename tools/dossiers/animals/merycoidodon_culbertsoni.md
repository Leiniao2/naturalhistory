# Merycoidodon culbertsoni

## 1. Identity
- Merycoidodon culbertsoni Leidy 1848; Merycoidodontidae (oreodonts), Artiodactyla. A sheep- to
  pig-sized short-legged plant-eater, the commonest mammal of the White River Badlands.
  Look-alikes: peccary / small pig body with a sheep-like grazing habit (no living descendants).

## 2. Age
- Late Eocene (Chadronian) to Oligocene (Orellan-Whitneyan), ~37-29 Ma (Wikipedia; PBDB).
  Wikipedia's "46-16 Ma" box is for the family. Game Paleogene-Paleogene: OK.

## 3. Size
- About 1.4 m long including tail (Wikipedia); skull ~21 cm (fossil-dealer and museum notes,
  e.g. ND DMR fact sheet); mass ~ 25-75 kg (estimates vary). Shoulder ~0.5 m (inferred from mounts).
  Game sizeCm 140: OK.

## 4. Sexes and life stages
- Males with larger canines (inferred, common in oreodonts). Model: adult.

## 5. Body plan and proportions (AMNH mount photo; ND DMR mount)
- Head big and deep, ~1/4 of head-body length; short face, very deep lower jaw with a big
  rounded angle, large orbit set high and mid-skull, preorbital pit; small canines.
- Trunk a long barrel, rump about level with or a little above the withers; neck short, carried
  up at ~30 deg; tail long and thin (~1/4 of total).
- Legs short but not stubby: belly clearance ~0.35-0.4 of shoulder height; semi-digitigrade,
  four functional toes (5th front vestigial), small hooves.
- Face landmarks (Merycoidodon skulls AMNH/WDC; pig / peccary and sheep as the living face analogues): short deep face, large orbits under a brow, deep lower jaw with a rounded angle (jowls), small pig-like nose pad with forward nostrils, lip line, pointed ears.

## 6. Surface
- Short hair (inferred). Normal map only.

## 7. Colour
- Unknown. Brown coat, darker back, paler belly (kept, inferred from peccaries/pigs).

## 8. Posture and movement
- Walk/trot, herd animal; mapStyle Ground, colonySize 4 OK. mapHip measured 0.33 (was 0.29).

## 9. Physiology and ecology
- Selenodont grazer/browser of open woodland and plains.

## 10. References
- https://en.wikipedia.org/wiki/Merycoidodon (size, toes, skull pit).
- https://www.dmr.nd.gov/dmr/sites/www/files/documents/paleontology/pdfs/prehistoric-life-map/Merycoidodon.pdf (sheep-sized, ~4 ft).
- Commons "Merycoidodon AMNH" mount (three-quarter, best skeleton view); Commons skulls (lateral).
- Rate-limited Commons: no top or front view found; width inferred from pig/peccary barrel.

## 11. Data problems
- None in species data. mapHip 0.29 -> 0.39, mapLegFront/Rear 0.34/0.82 (measured from FBX).

## Model (2026-12-13)
- r0: trunk long and narrow (width/length 0.22), thin stick legs, small capybara-like head, long tail.
- r4: wider barrel (0.27), pillar legs (fore_r 0.058/hind_r 0.07), longer legs (belly clearance 0.29 -> 0.39 of height, as the side mount),
  bigger deeper head (head_len 0.33, jaw_r 0.27), tail 0.34.
- r5: straight-profile wedge muzzle (muzzle="carnivore", snout 0.6) with a deep jaw (jaw_r 0.3), as the
  skulls and the Commons "Oreodonts" restoration; nose pad smaller. Commons "Oreodonts" drawing
  (three-quarter, life) added as second source.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes (0.075) under a brow, shorter face (snout 0.6 -> 0.5), jowls, pig-like nose disc with nostrils, lip line, cupped pointed ears. Face 1 -> 2. Tris 12.5k -> 15.3k.

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): Nobu Tamura "Merycoidodon_BW" life restoration (side, best), Commons
  "Oreodonts" drawing (three-quarter), Merycoidodon AMNH mount (three-quarter), skulls (lateral).
  No top or front photo: inferred from peccary / small deer.
- r0 scored face 1, posture 1: hippo/pig face (domed cranium head_h 0.46, tubular snout with a big round
  pig disc, bead eyes), head held high (neck 35 deg), tail short and drooping.
- r1-r6: neck 35 -> 22 deg, head_tilt -6 (head carried low, as Tamura); cranium lower and narrower
  (head_h 0.46 -> 0.34, head_w 0.40 -> 0.31), deep narrow muzzle (snout_r 0.33/0.17, snout_flat 0.75),
  stronger zygomatic cheek 0.15; set eyes 0.075 -> 0.095, brown iris, lids, brow 0.8; small dark nose
  with side nostrils (pig disc gone); pale muzzle; canines 0.12 -> 0.07 (only tips show); tail
  0.40 -> 0.55 hanging with a curl; fur noise halved. Height/length 0.54 -> 0.47, belly clearance
  0.39 -> 0.42 (Tamura 0.38-0.4). mapHip 0.39 -> 0.42 (measured).
- Still differs: front face is a smooth pear (no strong zygomatic flare), a little generic.
  Tris 15.3k -> 15.5k. Unverified in-game.
