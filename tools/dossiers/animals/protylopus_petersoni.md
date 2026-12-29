# Protylopus petersoni — dossier

## 1. Identity
- *Protylopus petersoni* Wortman 1898; Camelidae (Poebrotheriinae-grade stem camelid), Artiodactyla.
- The oldest and smallest known camelid: a slender, small-deer-sized forest browser.
- Closest living look-alikes: guanaco / vicuna (head, ears, neck carriage) and a small deer or
  chevrotain (body size, hooved feet).

## 2. Age
- Middle-late Eocene (Uintan-Duchesnean), ~46-40 Ma (Wikipedia "50-40 Ma"; Uinta Basin, Utah).
- Game: Paleogene-Paleogene. Consistent.

## 3. Size
- Head and body ~80 cm (Wikipedia; Uchytel). Height (to the head) ~60 cm (Uchytel).
- Mass 15-26 kg (Uchytel 15-25 kg; Wikipedia ~26 kg).
- Measured on the Uchytel restoration scaled to 80 cm head+body: withers ~42 cm, rump ~46 cm,
  top of head ~60 cm. sizeCm 80 matches.

## 4. Sexes and life stages
- No sexual dimorphism known (no horns; canines small). Model = generic adult. Juveniles unknown.

## 5. Body plan and proportions (Uchytel side restoration; Stromer 1910 and Commons skull photos)
- Rump higher than withers (hind legs longer than fore): rump/withers ~1.10. Model 0.458/0.428 = 1.07.
- Belly clearance / withers ~0.57 (chest floor 0.24 m). Model 0.263/0.43 = 0.61.
- Neck ~0.19 m, held ~45-50 deg up; head ~0.17 m (0.21 of head+body), held near horizontal.
- Tail short (~10 cm), bushy, carried slightly raised.
- Legs slender, unguligrade; four toes per foot, III and IV weight-bearing with true hooves
  (Wikipedia: "shape of the toes suggests ... hooves"), II and V reduced dewclaws.
- Skull (Stromer 1910 lateral figure): long and fairly straight-topped; orbit centre ~0.42 of
  skull length from the occiput, eye-to-nose ~0.58; depth at orbit ~0.41 of length, muzzle
  depth ~0.25; deep mandibular angle; sagittal crest; no horns.
- Face landmarks (guanaco photos for soft tissue): big dark lateral eye under a heavy upper lid,
  ~0.12-0.15 head length across; ears leaf-shaped, pointed, ~0.4 head length, set high behind
  the eyes; split upper lip with a cleft, slit nostrils angled up and in, pendulous lower lip,
  long gape reaching back under the front of the cheek.

## 6. Surface
- Short dense fur (inferred); no geometry-level folds. Normal map: fur.

## 7. Colour (inferred, Uchytel + living camelids)
- Tawny/rufous-brown back and flanks, cream throat, belly and inner legs; grey-brown face and
  muzzle with pale lips and chin; greyer lower legs; dark hooves; dark brown eyes.

## 8. Posture and movement
- Walk / trot like a small deer; may have reared on the hind legs to browse (Wikipedia).
- mapStyle Ground, mapLegs 2. mapHip: model belly/height 0.44 (was 0.40; corrected).

## 9. Physiology / ecology
- Browser of soft forest leaves (dentition). Habitats: Eocene forest and woodland.

## 10. References
- refs_pp_uch/prot_wb.jpg — R. Uchytel life restoration, SIDE (best side view); https://uchytel.com/Protylopus
- refs_pp/02 Stromer 1910 Lehrbuch der Palaozoologie — skull, lateral (Commons).
- refs_pp/01, 03 — Protylopus petersoni skull photos (Commons).
- refs_pp_poeb/ — Poebrotherium wilsoni skull and mounted skeletons (LACM etc.; Commons), oblique.
- refs_face_camelid/02 "Guanaco (Lama guanicoe) Leona Amarga" — living relative, three-quarter.
- refs_face_t/04 "Guanaco at SF Zoo" — FACE SIDE crop; refs_face_t/03 "Guanaco ... Torres del
  Paine 25" — FACE three-quarter-front crop; refs_face_camelid/06 "Lama Guanicoe" — herd, front.
- No true head-on face photo or top view found (Commons search was overloaded); front and top
  inferred from guanaco and small deer.
- Sources: https://en.wikipedia.org/wiki/Protylopus ; https://uchytel.com/Protylopus

## 11. Data problems
- mapHip 0.40 -> 0.44 (model belly/height). Fixed.
- Description says "no bigger than a small dog" with 26 kg: a loose comparison, left as is.

## Model log
- 2026-12-28: rebuilt (model-iterate, 12 rounds). Old model reused Aepycamelus' head and an
  absolute-size neck-root ball that became a huge sphere on the chest. Now: own lofted trunk
  (egg sections, tucked flank, rump higher), own slender legs with two hooves + two dewclaws
  per foot, thick-rooted neck at 48 deg, lofted camelid head (skull + jaw lofts, masseter,
  split lip lobes, chin), cupped leaf ears 0.40 HL, large dark eyes, slit nostrils, gape,
  face colouring. Tris 10.2k -> 10.3k.
