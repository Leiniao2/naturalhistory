# Pachycrocuta brevirostris (giant short-faced hyena)

## 1. Identity
Pachycrocuta brevirostris, giant short-faced hyena; Hyaenidae (true hyena). The largest undisputed hyena, a
lioness-sized bone-cracker. Closest living look-alike: spotted hyena (Crocuta crocuta), scaled up and more robust.

## 2. Age
Genus Pliocene-Middle Pleistocene, 5.33-0.5 Ma; P. brevirostris from ~2.6-2 Ma; extinct in Europe ~0.8 Ma, East
Asia (Zhoukoudian) to >=0.5 Ma (Wikipedia, Pachycrocuta). Game: Neogene -> Quaternary: matches.

## 3. Size
Shoulder 90-100 cm (two Zhoukoudian adults), European ones maybe larger; mass averaged ~100-110 kg, large
individuals ~150 kg (Wikipedia; chasingsabretooths / M. Anton: "shoulder height of about 1 m").
Head-body ~150-170 cm (scaled from Anton skeletal, body length ~1.6 x shoulder height). sizeCm 170: OK.

## 4. Sexes and life stages
No known dimorphism in fossils (Crocuta females slightly larger). Modelled: generic adult.

## 5. Body plan and proportions (Anton skeletal diagram + life restoration, cross-checked on Crocuta photos/mount)
- nose-to-tail-tip length : shoulder height ~1.75; head-body : shoulder ~1.6. Model overall 1.89 : 1.12 (1.69).
- back highest at the withers, slopes down to a lower rump (rump ~85-90% of withers height).
- distal limbs short (short tibia: carcass carrying/dismembering); forelimbs longer than hind; digitigrade, 4 toes.
- belly clearance ~0.40 of height (model 0.38 per builder).
- head ~0.24 of head-body length; very deep, domed skull with a high sagittal crest (Musee Crozatier and
  Pachycrocuta_brevirostris.JPG skulls), short broad blunt muzzle (brevirostris), massive mandible.
- neck long and well muscled, head carried low-forward.
- ears: medium, rounded-pointed (Anton), round in Crocuta; tail short-medium, bushy, dark brush.
- eyes small, mid-side under a brow.

## 6. Surface
Fur short over body, longer crest along neck/withers (geometry: slight ridge only), bushy tail (geometry).
Normal map: skin/fur fine detail.

## 7. Colour (inferred)
Anton restoration: tawny-orange back, pale greyish belly/inner legs, narrow dark transverse bars on flanks,
dark spots on lower legs, dark muzzle, dark tail brush. Crocuta: sandy with dark spots. Model follows Anton.

## 8. Posture and movement
Walk/trot like Crocuta, long-distance carrying of carcass parts; clans; scavenger/kleptoparasite of sabretooths.
Map: Ground, mapLegs 2, mapHip 0.40 (builder suggests 0.38; kept), colonySize 2: OK.

## 9. Physiology and ecology
Bone-cracking premolars; coprolites known (Orce). Savanna/steppe of Africa, Europe, Asia.

## 10. References
- Anton life restoration, side (best side profile): https://chasingsabretooths.wordpress.com/wp-content/uploads/2016/01/pachycrocuta-life.jpg
- Anton skeletal diagram, side: https://chasingsabretooths.wordpress.com/wp-content/uploads/2016/01/pachycrocuta-skeleton.jpg
- Commons skulls (side/three-quarter): Musee_Crozatier_Pachycrocuta.jpg, Pachycrocuta_brevirostris_1.JPG, Pachycrocuta_brevirostris.JPG, P. b. licenti holotype
- Commons mandible Orce: Pachycrocuta_brevirostris_Orce_pic1.jpg
- Crocuta photos: Crocuta_crocuta_-_front.jpg (front), Hyena_Standing_in_Profile (side), Crocuta_crocuta_Masai_Mara_Kenya (three-quarter), Crocuta_crocuta_-Ngorongoro...-8 (three-quarter)
- Hyene_des_cavernes.jpg: Crocuta spelaea mount (side, second skeleton source)
- Wikipedia https://en.wikipedia.org/wiki/Pachycrocuta ; Pachycrocuta_NT.jpg (Nobu Tamura restoration; download rate-limited)
- No top view found (Commons and web search for hyena dorsal/aerial); inferred from the Crocuta mount and front photo: narrow
  chest, shoulders wider than loins, rounded trunk.

## 11. Data problems
- description "up to 110 kg" -> "around 110 kg" (110 kg is the average estimate; large ones ~150 kg). Fixed in species.json and 9 translations.
- No other issues.

## Face (2026-12-14 face rework)
- Refs: spotted hyena front face (Commons "Hyena Standing in Profile (21819925310)", head-on crop; also
  Crocuta_crocuta_-_front.jpg) and side profile (Commons "Crocuta crocuta.jpg"); Pachycrocuta skulls (Musee Crozatier,
  Pachycrocuta_brevirostris(_1).JPG: towering sagittal crest, very short deep muzzle) and the Anton and Commons life
  restorations (dark grey-brown face, rounded ears).
- Old face scored 0-1: tube muzzle with a bulb nose ball, bead eyes under a floating lid, narrow pointed ears, no cheeks,
  pale throat colour running up onto the cheeks.
- New head (3 rounds), the hyena face of dinocrocuta_gigantea.py with the muzzle shortened: lofted head with superellipse
  sections and radial offsets for brow ridges, broad zygomatic cheeks and masseters, hanging upper lips over a set-in chin;
  everything ahead of the stop (t 0.47) pulled back by 0.85 (nose at t 0.96 instead of 1.055); crest rows raised
  (0.31 -> 0.33, 0.385 -> 0.405 L); muzzle front deeper and blunter (+0.01-0.016 L); dark almond eyes (r 0.025, t 0.48)
  looking forward-out; big round-topped cupped ears (0.15 m) set wide on the crown, pale inside with dark rims; black
  rhinarium with nostrils set 1 cm into the muzzle; dark lip line round the front to the gape; dark face from t 0.50; pale
  underside kept off the head (throat only). Body unchanged. LOD0 12630 -> 18784 tris.

## Re-audit 2026-12-28 (batch 18)
- Refs (Wikipedia media lists of Pachycrocuta and Spotted hyena; iNaturalist research-grade Crocuta photos):
  Pachycrocuta_NT.jpg (N. Tamura restoration, SIDE), Musee_Crozatier_Pachycrocuta.jpg (skull SIDE),
  Walking_Spotted_Hyena_Luangwa (SIDE), Spotted_hyena_Crocuta_crocuta.jpg (3-4 side), Spotted_Hyaena female close up
  (FACE 3-4 front), SpotHyaenaSkelLyd1.png (skeleton side), iNat Crocuta set (front, top-ish).
- Found: muzzle still too long and narrow from the front (muzzle/cheek width ~0.45 vs ~0.55 in Crocuta face photos);
  eyes big black almond blobs; ears oversized (0.15 m on a 1 m animal vs ~0.12 scaled from Crocuta); rhinarium ball stuck
  out; baked "skin" detail read as warts.
- Changes: MZ 0.85 -> 0.76 (shorter muzzle), muzzle rows widened up to +20% toward the nose, eye_r 0.025 -> 0.021 with a
  smaller dark almond, ears 0.15 x 0.064 -> 0.125 x 0.058, rhinarium set 7 mm deeper; detail skin -> fur. Tris 18.8k (same).
- Verdict improved: face now reads as hyena from the front; the crown is still narrower than Crocuta's and the body is
  unchanged (proportions were already checked against Anton's skeletal).
