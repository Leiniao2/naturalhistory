# Smilodon populator (dossier)

## 1. Identity
Smilodon populator Lund, 1842. Felidae, Machairodontinae (Smilodontini). Largest sabre-toothed cat, eastern
South America. Group in game "Sabre-toothed cat" (correct). Closest living look-alike: lion/jaguar build with a
short bobbed tail, long thick neck and long flattened upper canines.

## 2. Age
Wikipedia (Smilodon): ~1 Ma - 10 ka (Ensenadan to Lujanian). Game Quaternary-Quaternary. OK.

## 3. Size
Wikipedia: 220 to >400 kg (estimates to 470 kg; Uruguay specimen ~436 kg), shoulder height ~120 cm, upper
canines up to ~28 cm. Iofrida 2022 skeletal (Commons): nose-rump : shoulder ~1.6 -> head-body ~190 cm, tail
~20-25 cm. sizeCm 210 (longest model side, head to tail) consistent; unchanged.

## 4. Sexes
Weak size dimorphism in Smilodon. Model = adult.

## 5. Body plan (Iofrida 2022 skeletal, lateral; Tellus Science Museum mount 3/4; LACM S. fatalis mount 3/4-top)
- nose-rump : withers ~1.6 (Iofrida). Model r1 ~1.85 (legs short, trunk long) -> r7 ~1.6.
- belly clearance ~0.41 of withers (Iofrida). Model belly/top 0.34 -> 0.37 (top = head; ~0.43 of withers).
- withers higher than croup; S. populator has slightly longer forelimbs relative to hindlimbs than S. fatalis
  (Wikipedia). Model withers/croup 0.90/0.74 -> 0.98/0.82.
- head ~0.18 of nose-rump, carried about withers level a neck-length ahead of the shoulder on a long thick neck
  (Iofrida, Tellus mount). r1 head tucked against chest -> r7 forward (0.17) and raised.
- skull elongated and fairly narrow, straighter upper profile, high nasals (Wikipedia, Plazi treatment).
- Face (WWB S. populator puppet front; Anton-style drawing side; NHM London life model 3/4): broad flat
  forehead, wide-set forward eyes under a brow, deep broad muzzle with flat whisker pads, nose at the upper
  front, long upper lip covering the sabre roots, chin flange, small low rounded ears. r1: puffed lip balls,
  close-set eyes, an open hole between lip and jaw in side view -> r7 one lip, flat pads, jowl/cheek fill,
  eyes wider and more forward.
- sabres: exposed ~17-20 cm of the 28 cm crown; tips reach about the chin flange. Model 0.21x1.22 -> 0.20x1.10 head units.
- digitigrade, 4 toes visible, massive forearms, short bobbed tail hanging.

## 6. Surface
Short fur; muscle masses in geometry, fur in the normal map (skin detail).

## 7. Colour (inferred)
Unknown (Wikipedia: plain or spotted in restorations). Kept tawny-brown, darker back line, pale belly/muzzle,
faint spots (reconstruction choice).

## 8. Posture and movement
Ambush predator; Ground / Run, mapLegs 2 like other cats. mapHip 0.34 -> 0.37 (builder belly/height).

## 9. Ecology
Hypercarnivore on large ungulates and ground sloths; open grassland/savanna. Matches species.json.

## 10. References
- side: Commons File:Smilodon_populator_Skeletal.png (Ivan Iofrida 2022) - best side profile.
- side life drawing: Commons File:Smilodon_pop2_15.jpg.
- three-quarter: Commons "Saber-toothed cat Smilodon fatalis reconstruction, Natural History Museum" (life model);
  File:Smilodon_populator_fossil,_Tellus_Science_Museum_1.jpg (mount 3/4).
- front / face-on: Commons File:Smilodon_Walking_With_Beasts_puppet.jpg (S. populator puppet).
- skull: Commons Cranio de smilodon, Museu de Zoologia USP.
- skeleton second angle: Commons File:Smilodon_fatalis_skeleton.jpg (LACM, 3/4 from above).
- top view: no true dorsal view found (Commons category Smilodon_populator, web search for mount dorsal/top);
  inferred from LACM 3/4-top mount and lion/jaguar outline (smooth barrel, neck narrower than shoulders).

## 11. Data problems
- mapHip 0.34 -> 0.37 (fixed). sizeCm, ages, group, description consistent with sources.

## Model review 2026-12-28 (b22), 4 rounds
Refs: en.wikipedia Smilodon media list (Commons): Smilodon_californicus_mount (side skeleton), S. populator Tellus mount (three-quarter skeleton), NPS S. fatalis illustration (front-quarter life), Knight painting (side), Smilodon_reconstructed (Anton-style head series A-D, side), Sabertoothcat.JPG (skull front-quarter); living-relative body/face: iNaturalist lion photos.
Findings: the shared nh_sabretooth limbs were blob stacks (a flat-capped upper-arm cone sticking out at the near shoulder/elbow, clown-shoe paws, block forearms), lumpy trunk with an extra barrel tube; the builder face paint drew a wide dark band at the mouth that read as an open mouth / moustache.
Changes (species script only, builder untouched): uses the cat body from machairodus_aphanistus.py (install_cat_body: continuous upper arm/forearm with shoulder, elbow, wrist, stifle and hock joints rounded, compact paws, flush withers, tucked loin) and its finer-head remesh with body smoothing x1.6; plain cat torso instead of builder torso + barrel tube; Machairodus face painter (thin lip seam, dark eye rims, pale pads/chin).
Data: mapHip 0.37 -> 0.42 (builder-measured belly/height of the new body). LOD0 20368 -> ~20360 tris. Left: pale chin flange reads a little like a lower lip from the front; small crease between cranium and neck. Unverified in-game.
