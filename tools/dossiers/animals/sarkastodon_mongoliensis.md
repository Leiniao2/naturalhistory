# Sarkastodon mongoliensis

## 1. Identity
- Sarkastodon mongoliensis Granger 1938; Oxyaenidae (Oxyaenodonta). The largest oxyaenid, a
  heavy, bear-sized predator/scavenger with a short, broad skull. Look-alike: a big long-tailed
  cat-bear (Patriofelis-like); not related to bears or cats.

## 2. Age
- Middle Eocene (Lutetian-Bartonian), ~45-37 Ma; Irdin Manha Fm (Inner Mongolia), Hetaoyuan Fm
  (Henan) (Wikipedia). Game Paleogene: OK.

## 3. Size
- ~3 m total length incl. tail (Wikipedia); mass 800 kg (2008) vs ~254 kg (2023 estimate).
  Skull 35 cm long, 38 cm across the zygomata (holotype AMNH 26641). sizeCm 300: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Commons restorations SarkastodonDB/DB24 with 50 cm scale;
   Sarkastodon-bpk; Patriofelis as the closest well-known relative)
- Tail ~0.4 of total length, thick at the base (restorations; oxyaenid skeletons).
- Belly clearance ~0.4 of height; shoulder ~1 m (DB24 scale bar).
- Skull short and broad (length/width 0.92), deep mandible, large canines; cat-like short muzzle.
- Plantigrade/semi-plantigrade five-toed feet, stout limbs.
- No top or front view found; width inferred from the broad skull and bear-like build.
- **Face landmarks:** short broad bear-like skull (35 cm long, 38 cm across the cheekbones): wide flaring cheeks behind the eyes, a forehead stop, a broad blunt parallel-sided muzzle with a large nose leather, heavy upper lips over the canines; small forward-ish eyes; round ears high on the head corners; living analog brown bear; refs: AMNH skull figure, Bogdanov restoration, brown bear portraits

## 6. Surface
- Fur (inferred); short coat, normal-map only.

## 7. Colour
- Unknown; dark brown kept (restorations vary: tawny, spotted).

## 8. Posture and movement
- Walker; mapLegs 2. mapHip 0.29 -> 0.39 (belly / height on the rebuilt FBX);
  mapLegFront/Rear set 0.19 / 0.60 (long tail).

## 9. Physiology and ecology
- Bone-cracking enamel (zigzag Hunter-Schreger bands): predator/scavenger.

## 10. References
- https://commons.wikimedia.org/wiki/File:Sarkastodon_mongoliensisDB24.jpg (side, scale; best side)
- https://commons.wikimedia.org/wiki/File:Sarkastodon-bpk.jpg (3/4 life restoration, second artist)
- https://commons.wikimedia.org/wiki/File:SarkastodonDB.jpg, SarkastodonDB_2.jpg (head)
- https://commons.wikimedia.org/wiki/File:Sarkastodon_scull_AMNH.jpg (skull lateral + front)
- https://en.wikipedia.org/wiki/Sarkastodon
- No top view found.

## 11. Data problems
- mapHip and leg positions updated (above). Mass is disputed (254-800 kg): no data field.

## Model log
- 2026-12-13: long-bodied trunk (length .86 -> 1.0), long thick tail (0.34 -> 0.85), legs longer
  (belly 0.29 -> 0.39 of height) as smooth columns, head shortened and broadened (head_len .44 ->
  .40, snout .55 -> .24), smaller fangs. Remaining: the builder's face shapes keep the muzzle
  rounded/hippo-like from the front; a cat-like muzzle needs a head option in nh_pal_quad.
  Verdict improved; unverified in-game (Editor showed the old mesh).

## Follow-up 2026-12-13
- Muzzle rebuilt with nh_pal_quad muzzle="carnivore": short broad wedge (snout 0.36 head units, root/tip half-height 0.28/0.14, flat 1.0, tilt 12), dark nose; reads as a bear-like oxyaenid head from front and quarter (skull 35 x 38 cm, broad and short). Restored belly=1.05 / hump=0.04 that a stray comment had disabled.
- From the exported FBX: mapLegFront 0.19 -> 0.21, mapHip 0.39 -> 0.38.
- 2026-12-13 face rework: bear-like face: eyes set in carved orbits with lids under a brow, nose leather with side nostrils, lip line, cupped round ears turned forward; face 1/0 -> 1.5/1
- 2026-12-14 face pass 2: broad blunt muzzle (tip radius .14 -> .18), forehead stop, zygomatic cheeks, upper-lip flews, smaller nose leather, larger forward-turned round ears; face 1.5/1 -> 2

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): Nobu Tamura "Sarkastodon mongoliensis NT" life restoration (side, best),
  AMNH 26641 skull drawing (lateral + front), Patriofelis NT (related oxyaenid, side). No top view:
  inferred from wolverine / bear.
- r0 scored proportions 1, face 1: too tall and short (height/length 0.36 vs Tamura ~0.29), thin tail,
  domed hippo-like forehead, big disc ears, canines hanging below the chin.
- r1-r4: trunk lower and longer (shoulder 0.86 -> 0.78, hip 0.82 -> 0.76, length 1.0 -> 1.1, depth 0.27),
  thick tapering tail (len 0.85 -> 1.0, bush 0.3, carried low); forehead block flattened (flat brow line
  into the neck as Tamura), cranium lower (head_h 0.40 -> 0.34), narrower muzzle (snout_r 0.25/0.14),
  smaller ears (0.25 -> 0.17), eyes 0.05 -> 0.065, lower canines removed and uppers tucked in the lip;
  warmer brown coat with dark legs and dark face mask. Height/length 0.36 -> 0.28, belly clearance
  0.37 -> 0.30. mapHip 0.38 -> 0.30 (measured).
- Still differs: front face reads a bit hippo/bear-blob; no stripe/band pattern (colour unknown).
  Tris 17.6k -> 17.2k. Unverified in-game.
