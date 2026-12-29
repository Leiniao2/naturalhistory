# Rugosodon eurasiaticus (dossier)

## 1. Identity
Rugosodon eurasiaticus Yuan et al. 2013; Multituberculata, Paulchoffatiidae. Group Multituberculate: correct. Look-alike: a chipmunk/rat-sized rodent.

## 2. Age
Tiaojishan Formation, Liaoning, ~160 Ma (Wikipedia; Yuan et al. 2013 Science 341:779). Game Jurassic: OK.

## 3. Size
Head-to-rump ~17 cm; mass 65-80 g (Wikipedia; UChicago/ScienceDaily press release). Tail length not given in the sources found. sizeCm 17 = head-body; if sizeCm should include the tail, total would be roughly 25-30 cm (tail inferred). Not changed: open question.

## 4. Sexes / stages
Unknown; adult holotype.

## 5. Body plan (holotype BMNH 1142A, lateral; ref 01)
- Skull ~0.25-0.27 of head-body, blunt deep snout, procumbent incisors (small), multicusped cheek teeth.
- Arched back, rounded deep chest; trunk ~0.45 of head-body.
- Limbs semi-sprawling; highly mobile ankles (hyper-extension and rotation); 5 digits; terrestrial (not arboreal).
- Small external ears and whiskers inferred from living small mammals.
- **Face landmarks (2026-12-14):** Face (multituberculate restorations; brown rat as look-alike): short blunt muzzle; small pinkish nose pad with side nostrils; cleft upper lip over chisel incisors; full whisker pads, long whiskers; dark eyes mid-side; small rounded ears.

## 6. Surface
Fur (inferred, mammal); normal map only.

## 7. Colour
Unknown; grey-brown, pale belly (inferred).

## 8. Posture / movement
Scampering ground mammal, digging; mapStyle Ground, mapLegs 2, mapHip 0.3: OK.

## 9. Ecology
Omnivore (seeds, plants, insects, worms per Yuan et al.): description OK.

## 10. References
- https://en.wikipedia.org/wiki/Rugosodon (size, mass, ankles)
- https://www.sciencedaily.com/releases/2013/08/130815145142.htm (press release, 17 cm, 80 g)
- Commons Rugosodon_euroasiaticus_Holotype_NNHM.jpg (side, skeleton)
- No front, top, three-quarter or life-restoration image found on Commons (searches "Rugosodon eurasiaticus", "... skeleton/reconstruction/dorsal/front", "Multituberculata" gave nothing usable); dorsal shape inferred from rodent-like multituberculates.

## 11. Data problems
sizeCm 17 is head-to-rump; total length with tail unknown. Open question for the user.

## Model log
r0: parallel-sided, flat-topped tube trunk (box trunk) lying on the ground (belly clearance 0.00); skull 0.32 of head-body; buck incisors 0.025 long; goggle eyes 0.016.
r1: species Spine override: egg-shaped trunk (fullest ahead of the hips); head 0.17; incisors 0.014; eyes 0.013; longer legs.
r2: body_z 0.108: belly clearance 0.11 of height. Tris 7124 -> 7102. Good.

- 2026-12-13 (user decision): sizeCm 17 kept (head-body length, Yuan et al. 2013). The tail is unknown, as in Morganucodon; a model-based total length is not a source.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes, nose pad + nostrils, whisker pads, cleft lip line, pale chin, cupped ears, whiskers (bead eyes, disc ears removed).

## Re-audit 2026-12-28 (model-iterate, 4 rounds)
- Refs fetched: Commons Rugosodon_euroasiaticus_Holotype_NNHM.jpg (holotype slab, side: arched back, limbs under the
  body), "The-paulchoffatiid-Rugosodon-eurasiaticus-Yuan-et-al-2013-BMNH1142A" (paper figure, skeleton + drawing),
  Catopsbaatar.jpg (multituberculate life restoration, side, used for the soft-tissue look). No Rugosodon life
  restoration on Commons.
- Old: a lizard-like build from the reptile builder (nh_car_tetrapod): straight flat tube trunk, legs splayed far out
  to the side with knees above the body line.
- New (species script only: Spine and legs overridden locally): semi-erect mammal legs (elbow back, knee forward, feet
  under the body edge; Kielan-Jaworowska & Gambaryan 1994), arched back (+0.028), trunk shorter and deeper (len
  0.42->0.38, height ratio 0.92->1.02), spine raised 0.108->0.13 so the belly clears the ground (clearance/height
  0.11->0.22); face coordinates shifted with the head; belly tone toned down so the leg roots don't read as white
  patches.
- LOD0 9104 -> 9117 tris. Unverified in-game.
