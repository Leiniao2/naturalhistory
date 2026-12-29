# Mesohippus bairdi

## 1. Identity
- Mesohippus bairdi Leidy 1850; Equidae (Anchitheriinae). A three-toed, collie-sized early horse.
  Look-alike: a slim small horse / large duiker; Knight's 1900s painting is the classic restoration.

## 2. Age
- Late Eocene to early Oligocene, ~37-32 Ma (Wikipedia, PBDB). Game Paleogene: OK.

## 3. Size
- ~60 cm at the shoulder, ~1.2 m long (game description; Wikipedia "about 60 cm"); ~35 kg.
  Game sizeCm 120: OK.

## 4. Sexes and life stages
- No known dimorphism. Adult.

## 5. Body plan and proportions (Harvard mount photo, side; Knight restoration; skull + skeleton plate)
- Legs long and slender: belly clearance ~0.5-0.55 of withers height; three toes on each foot,
  middle toe bearing the weight (small hooves).
- Back slightly arched over the loins, croup about level with withers.
- Neck carried at ~30-40 deg (mount, Knight), not upright like a modern horse; head long (~1/3 of
  body), straight dorsal profile, eye about halfway, deep cheek; short mane (Knight).
- Tail: thin bony tail, short haired switch (inferred, Knight).
- **Face landmarks:** Harvard mount, Knight restoration, domestic horse as face analogue: long straight face, eyes high and far back; deep rounded jowls; muzzle narrower than the jowls with large comma nostrils at the tip, mobile upper lip, small chin; tall pointed ears (~0.38 head units). Photos: lf3/horsehead/03 front, 01 side.

## 6. Surface
- Short coat. Normal map only.

## 7. Colour
- Unknown; brown, paler belly, darker legs (Knight-like), kept.

## 8. Posture and movement
- Walk/trot/gallop; mapGait Run OK. mapHip measured 0.43 (was 0.44); mapLegFront/Rear 0.37/0.83.

## 9. Physiology and ecology
- Browser of leaves and shrubs in drier open woodland.

## 10. References
- https://en.wikipedia.org/wiki/Mesohippus (size, toes, age).
- Commons "Mesohippus barbouri Harvard" mount (side); "Mesohippus by Knight" (three-quarter,
  running pair); "Mesohippus 01" (skull, skeleton, feet plate). No top or front view found:
  inferred from small horses.

## 11. Data problems
- None besides mapHip / leg positions.

## Model (2026-12-13)
- r0: stick-thin legs, narrow trunk (w/l 0.198), bulbous hammer-like muzzle, ball-tufted thin tail,
  upright neck.
- r6: trunk 0.23, thicker upper limbs, straight-profile wedge head (muzzle="carnivore" option),
  bushy horse tail, neck lowered to 36 deg, loin arch.

## Model log
- 2026-12-14 face rework: horse face: jowls, flat face sides (sculpt), muzzle + blunt upper lip + chin, large slit nostrils, set eyes 0.085 with brow, short mouth line (corner 0.55), cupped pointed ears 0.38, no dog nose blob; score 1 -> 2

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- References (Wikipedia media list): Mesohippus skull + skeleton + feet composite (Mesohippus_01, lateral),
  M. barbouri Harvard mount (lateral), Knight restoration (running, side); Przewalski's horse face photos as the
  face analogue (side, three-quarter).
- Before: head 0.41 x height with a long down-bent snout (tilt 25) and bulb tip, forward-facing eyes, round
  nostril pits; belly clearance 0.40 (mount ~0.5); ball-like haunches seen from above.
- After: straight horse profile (snout tilt 12, head pitched 36 deg), head_len 0.27 -> 0.25 and snout 0.95 -> 0.85,
  broader forehead (head_w 0.42) with lateral eyes, jowls and re-placed muzzle/chin, slit nostrils;
  longer legs / shallower trunk (clearance 0.45), slimmer haunches.
- Map: mapHip 0.43 -> 0.48, mapLegFront 0.37 -> 0.35, mapLegRear 0.83 (measured on the new FBX).
