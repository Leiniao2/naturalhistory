# Hesperocyon gregarius

## 1. Identity
- *Hesperocyon gregarius* (Cope, 1873); Canidae, Hesperocyoninae - the earliest well-known canid (Wang 1994, AMNH Bull. 221).
- Closest living look-alike: a small civet / genet or palm civet (long low body, short legs, long tail) with a grey-fox head (Urocyon). Not dog-like.

## 2. Age
- Wikipedia: 41-31 Ma (Duchesnean-Whitneyan, middle Eocene-early Oligocene). PBDB genus: 45.9-29.5 Ma.
- Game Paleogene-Paleogene: OK.

## 3. Size
- Total length ~80 cm incl. tail (Wikipedia, after Wang 1994). Skull 8.1-9.7 cm (Wikipedia).
- Head-body ~45-50 cm, tail ~30-35 cm (my measurement of the NMNH skeletal diagram scaled by skull 9 cm: skull = 0.19-0.20 of head-body).
- Shoulder height ~18-22 cm (diagram, crouched; 0.36-0.40 of head-body). Mass 1-2.9 kg (Wikipedia; kit fox-sized).
- Game sizeCm 70: between head-body (~48) and total (~80); acceptable if read as total length.

## 4. Sexes / life stages
- No dimorphism documented. *H. coloradensis* ~18 % larger (different species). No distinct forms.

## 5. Body plan and proportions
Measured on refs_..._skel/01 (NMNH skeletal diagram, side) and 03 (restoration over the same skeleton, side):
- Head-body length : shoulder height ~2.6-2.8 : 1 (long, low, weasel/civet-like trunk).
- Legs short: ground-to-elbow ~0.5 of shoulder height; belly clearance ~0.45-0.5 of shoulder height (low-slung).
- Head length : head-body ~0.18-0.20 (skull 130 px vs 665 px).
- Neck ~0.17 of head-body, carried forward and slightly down; head carriage low, roughly level with the back.
- Tail ~0.65 of head-body (30-35 cm), long, thin, flexible, slightly bushy in restorations.
- Highest point of back: lumbar/sacral region (arched back), hips ~5-10 % higher than shoulders.
- Limb posture: forefeet plantigrade, hind semi-digitigrade with wide stance, semi-sprawling hips, ankle angle up to 110° (vs 150° in modern canids) (Wikipedia).
- Digits: 5 on each foot, inner toe (I) shorter; short sharp hooked partly retractile claws (squirrel-like) (Wikipedia).
- Skull: long, low, narrow snout, small braincase, sagittal crest, orbit at mid-skull (~0.45 from snout tip).
- **Face landmarks** (skull + grey fox / restoration analog): eyes medium, side-facing (more lateral than a fox), set at ~0.45-0.5 of head length from the nose tip (eye-to-nose ~0.45-0.5 head length); eyes spaced ~0.4 of head width apart; low brow, no frontal stop (flat forehead running into the muzzle); muzzle long and tapering, narrow; small dark rhinarium (canid nose pad, slightly overhanging); mouth line long, running back to below the eye; cheeks lean (no zygomatic flare visible in life); ears upright, medium, rounded-triangular, set high-back on the skull, ear length ~0.35-0.4 head length (smaller than a grey fox's); whiskers long (mystacial + supraorbital), as in all carnivorans. Facial pattern unknown; restorations use a pale muzzle/chin and darker crown (grey-fox-like) or a plain orange head.

## 6. Surface
- Dense short fur; tail furred. Claws, nose pad bare (normal map only).

## 7. Colour
- Unknown (no pigment data). Inferred: grizzled grey-brown or tawny back, pale cream throat/belly, darker legs; faintly ringed tail (restoration 03); grey-fox face pattern (pale cheeks, dark muzzle line) is a reasonable analog.

## 8. Posture / movement
- Terrestrial trotter with some climbing ability (partly retractile claws, flexible back); stands low with crouched hind limbs. mapGait default OK; mapHip 0.3 plausible for short legs.

## 9. Physiology / ecology
- Hypercarnivore-leaning omnivore; coprolites contain *Palaeolagus* and *Ischyromys* bones and lizards (Wikipedia). Dental formula 3.1.4.2-3. Woodland/plains of White River Group (Nebraska, Dakotas, Wyoming, Colorado, Saskatchewan). Possibly denning/burrow use (inferred).

## 10. References
- https://en.wikipedia.org/wiki/Hesperocyon (size, claws, limb posture, coprolites)
- https://paleobiodb.org/data1.2/taxa/single.json?name=Hesperocyon&show=app (45.9-29.5 Ma)
- Wang X. 1994. Phylogenetic systematics of the Hesperocyoninae. Bull. AMNH 221 (https://www.biodiversitylibrary.org/item/167721)
Local photos (dir prefix /private/tmp/claude-502/-Users-yin-orca-projects-NH/61b339f6-bace-4cf9-97c7-1198a15f4529/scratchpad/mammals/b03/):
- SIDE (best): refs_hesperocyon_gregarius_skel/03_Hesperocyon_gregarius_restoration_skeleton_jpg.jpg - life restoration side + skeletal diagram under it, same scale.
- SKELETON side: refs_hesperocyon_gregarius_skel/01_Hesperocyon_skeleton_jpg.jpg (NMNH diagram, clean); 05_Hesperocyon_at_the_Smithsonian_NMNH_jpg.jpg (mount, three-quarter, open-jaw pose); 04_Hesperocyon_gregarius_JPG.jpg (fossil slab + skull top view).
- FACE SIDE: refs_hesperocyon_gregarius_recon/01_Hesperocyon_head_restoration_jpg.jpg (stylised drawing, side); refs_hesperocyon_gregarius_face1/01_Taxidermied_Urocyon_cinereoargenteus_head_detail_MBMNH_jpg.jpg (grey fox, side).
- FACE FRONT / three-quarter: refs_hesperocyon_gregarius_face1/03_Grey_Fox_Urocyon_cinereoargenteus_portrait_jpg.jpg (grey fox, three-quarter front); 04_Zoo_Am_rica_2884f_...jpg (fox head, three-quarter rear-side).
- Civet face analog: refs_hesperocyon_gregarius_face2/ (see dir).
- MISSING: front view and top view of the whole animal; skull lateral photo (inferred from the diagram).

## 11. Data problems vs species.json
- None clear. "fruit" in the description is inferred (coprolites show only small mammals and lizards) - acceptable for an omnivore. sizeCm 70 is total-length-ish (head-body ~48 cm).

## Model log
- 2026-12-28 (model-iterate, 8 rounds): old model was a tube body with a tapir-like trunk snout,
  stub legs and no feet. Rebuilt in the species script: lofted civet-like trunk (head-body ~0.50 m,
  withers 0.166, loins 0.192 = highest, chest floor 0.071, belly clearance / shoulder 0.54), short
  jointed legs with plantigrade fore paws and semi-digitigrade hind paws (4 toe pads + inner toe,
  hooked claws), thick-furred tail 0.32 m (0.64 HB) held back with a lift, lofted fox/civet head
  (HL 0.10, broad zygomata 0.64 HL, flat forehead, eye at 0.50, eye-nose 0.46 HL, black nose pad +
  nostrils, gape, overhanging upper lip), cupped rounded ears 0.38 HL, dark almond eye rim, pale
  lips/cheeks/throat, dark legs, faint tail rings. mapHip 0.30 -> 0.44 (belly/height of the new
  model). Tris 13.0k -> 9.6k. Remaining: side face reads flatter and more rodent-like than a grey
  fox (true to the flat Hesperocyon skull, but only loosely matched); unverified in-game.
