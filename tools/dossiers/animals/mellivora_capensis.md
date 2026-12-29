# Mellivora capensis (honey badger, ratel), model MellivoraCapensis

1. **Identity**: Mustelidae (Mellivorinae); stocky African/S Asian mustelid. Look-alikes: wolverine, Eurasian badger.
2. **Age**: Mellivora from the Pliocene (PBDB); living species since the Pleistocene. Game: Quaternary-present OK.
3. **Size**: head-body 55-77 cm, tail 12-30 cm, shoulder 23-28 cm, 6-14 kg (ADW, Wikipedia). sizeCm 75 OK.
4. **Sexes / stages**: males ~1.5x heavier, same colours; young like adults. No form needed.
5. **Body plan** (refs/02 side, refs/04 front, refs/01 three-quarter, refs2/02 top-quarter): long, flattened, slightly arched body, short bowed legs, long fore-claws, short broad head with a blunt muzzle, tiny eyes and almost no external ears, short bushy tail.
6. **Surface**: coarse fur, loose thick skin.
7. **Colour**: black face, legs, belly and tail; a grizzled silver-grey to white cape from the crown over the back to the tail root, edged sharply along the mid-flank. Known.
8. **Posture/movement**: trotting, digging; solitary. mapStyle Ground, mapHip 0.34 OK.
9. **Ecology**: omnivore/predator, raids bee nests.
10. **References** (Commons): refs/02 Prague Zoo 2 (side, best); refs/04 Prague Zoo 3 (front); refs/01 ssp capensis (three-quarter); refs2/02 Honey Badger 17425848662 (top-quarter, the cape from above); refs2/06 (side); refs/06-08 (various).
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 3 rounds: anteater-like long snout -> short broad head (head_len 0.30 -> 0.21, snout_r 0.055 -> 0.07); cape rendered blue-white (linear 0.82) -> grey-silver 0.56; slight arch over the loins (hump 0.25). Left: body still tube-like, fore-claws small. Unverified in-game.

## Re-audit (2026-12-28, batch 19)
- New refs: iNaturalist research grade (scratch b19/refs/inat_mell, also mammals/b08/inat_mell): inat_338036160 (side, low trot), inat_202804180 (side three-quarter at a burrow), inat_40079132 (head-on face, crown cap and black face), inat_136835223 (three-quarter face); Commons via Wikipedia media list: Honey_Badger.jpg (side three-quarter, best side), Cape/Indian ratel engravings, skull plate.
- r0 (29920 tris: the builder multiplies max_tris by 2.6 and the default 11000 was used) scores: proportions 0 (h/L 0.43, legs ~45% too long: belly clearance 0.33 of height vs ~0.25 in the side photos; shoulder 23-28 cm on a ~90 cm animal), silhouette 1, anatomy 1, face 0 (tapir-like bulbous drooping snout from the builder's ungulate head; head lower than a hump behind it), refinement 1 (over budget).
- Fixes: leg_f/leg_h 0.24/0.25 -> 0.165/0.175; girth (0.21,0.20) -> (0.215,0.19); own badger_neck_head (species script, monkeypatched like Enhydriodon's): thick short neck into a broad flat-topped wedge head (head_len 0.21 -> 0.25, head_r 0.125x0.105 -> 0.135x0.11), short tapering blunt muzzle (snout_r 0.07x0.06 -> 0.055x0.048), broad cheeks, chin; neck 12 -> 14 deg, head pitch 20 -> 12; dark nose pad; front paws shorter (foot_r 1.2 -> 0.95); max_tris 3700 (x2.6).
- r4: proportions 2 (h/L 0.35 incl. raised tail and head), silhouette 2, anatomy 2, face 2 (crown cap to just above the eyes, black face, small eyes, no ears, blunt nose), colour 2. 29920 -> 11260 tris. Unverified in-game.
- Data fix: mapHip 0.34 -> 0.29 (new model's belly/height).
