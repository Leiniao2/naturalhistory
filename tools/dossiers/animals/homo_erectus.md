# Homo erectus (Upright Man), model HomoErectus

1. **Identity**: Hominidae, Homo erectus (incl. African H. ergaster): first hominin with modern-human body proportions. Closest look-alike: H. heidelbergensis, then H. sapiens.
2. **Age**: ~1.9 Ma (KNM-ER 3733, Dmanisi 1.8 Ma) to ~117-108 ka (Ngandong, Rizal et al. 2020). Game: Quaternary-Quaternary OK (Pleistocene starts 2.58 Ma).
3. **Size**: stature ~145-185 cm, males ~165-180 cm, 50-65 kg (Ruff & Walker 1993 for KNM-WT 15000; Will et al. 2017 meta-analysis: mean ~163 cm). sizeCm 165 OK.
4. **Sexes / stages**: moderate dimorphism (females ~10-15 % smaller, lighter brow). Main model = adult male. No femaleModel (dimorphism not "very different"); none added.
5. **Body plan** (Wikipedia "Homo erectus"; Turkana Boy skeleton; skulls refs_he_skull/02 Kolkata casts front, /04 Peking man cast rear; Kennis NHM London head refs_he_rec/01 three-quarter; Moraes forensic face refs_he_rec/04 front + three-quarter; ergaster diorama refs_he_erg/01 full body):
   - tall, long-legged, narrow-hipped, linear tropical build; hip joint ~0.49 of stature (model 0.485);
   - arms human-length (arm 0.42 S), no climbing adaptations; fully striding, plantigrade, 5 toes, adducted hallux;
   - head: ~900 cc braincase, long (~20 cm) and low (vertex ~10 cm above porion vs ~12 in sapiens), broadest low down (pentagonal back view), flat receding frontal, continuous straight supraorbital torus, angular occipital torus, mild sagittal keel; broad face, moderately prognathic, projecting external nose (nasal bones, Franciscus & Trinkaus 1988), no chin, big jaw; eyes human-sized, deep under the brow;
   - ears: human (inferred).
6. **Surface**: skin, short head hair; body hair sparse (inferred from thermoregulation arguments).
7. **Colour**: dark skin (inferred, MC1R arguments, Rogers et al. 2004), dark hair, dark brown eyes. Inferred.
8. **Posture/movement**: upright striding walker/endurance runner. mapGait default walk, mapLegs 1, mapHip 0.49 OK.
9. **Ecology**: omnivore/hunter-scavenger, Acheulean tools, fire later. OK with game diet.
10. **References** (Commons via fetch_refs): refs_he_rec/01 "Homo erectus reconstruction, Natural History Museum London" (Kennis, three-quarter face, best); /04 "Homo erectus pekinensis forensic facial reconstruction" (Moraes, front + 3/4); /02 artistic drawing (side 3/4); /03 Kulturama bust; refs_he_skull/02 Kolkata skull casts (front), /04 Peking man cast (rear: pentagonal vault), /03 Hexian; refs_he_erg/01 AMNH ergaster diorama (full body). No strict side photo of a full-body restoration; side profile inferred from the skull casts and Kennis head.
11. **Data**: none wrong.

## Model review 2026-12-28 (b06), 5 rounds
- r0: nh_neo_hominin human_body + human_face: bob-like hair helmet hiding the head shape, beady eyes, smooth mask face, square chest and flat shoulder line, stalk neck. 22018 tris. Scores: proportions 2, silhouette 1, anatomy 1, face 0, posture 2, surface 1, colour 2.
- New head built in the species script (hominin_head / install, also used by habilis, floresiensis, naledi, heidelbergensis): one soft metaball surface (stiffness 1.6) - long low vault broad at the base, continuous brow torus with lateral ends, carved orbits with a white ball, iris, pupil, upper and lower lids, cheekbones and zygomatic arches, projecting fleshy nose with alae and nostrils, prognathic upper lip, lips + mouth line, receding chin, rimmed ears with a bowl; painted low hairline with short cropped hair, short beard; builder hair cap and eyes switched off.
- Torso rounded in the species script: sloping trapezius, deltoids blending into the arm, egg rib cage, lats, thicker neck. waist 0.95, bulk 1.08.
- r5: 20760 tris (head ~6000). Scores: proportions 2, silhouette 2, anatomy 2, face 2 (front: brow bar, deep eyes, broad nose, no chin match Kennis/Moraes; side: brow overhang, low receding forehead, projecting nose, receding mandible), posture 2, surface 1 (smooth skin, no hair texture), colour 2. Left: legs and arms still smooth tubes, a crease where the head shell meets the neck, eyes small at map size. Unverified in-game.
