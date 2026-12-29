# Platybelodon grangeri - dossier

## 1. Identity
Platybelodon grangeri (Osborn, 1929), "shovel-tusker"; Proboscidea, Amebelodontidae (shovel-tusked
gomphotheres). Mid-sized gomphothere with a long, flattened spoon-shaped mandibular symphysis
ending in two broad flat lower tusks. Closest living look-alike: Asian elephant (body, skin, ears).

## 2. Age
Genus (PBDB): 20.45 Ma (Burdigalian) - 4.7 Ma (Zanclean); Wikipedia: Miocene, 15-10 Ma.
P. grangeri: Middle Miocene (Linxia Basin, Tunggur). Game: Neogene-Neogene - consistent.

## 3. Size
- Shoulder height: female ~1.8 m, male ~2.2 m; mass female ~1.5 t, male ~2.7 t
  (Wikipedia, after Larramendi & Ferretti). P. beliajevae largest, 2.4 m / 3.5 t.
- Skull length: female HMV0023 88.2 cm, male HMV0940 110.7 cm (Wang et al. 2013).
- Mandible maximal length: male HMV0940 1655 mm, female HMV0042 1394 mm; symphysis 1234 / 997 mm
  (Wang et al. 2013, Acta Palaeont. Pol. 58(2), Table 2). Mandible / shoulder ~0.75.
- Lower tusks up to ~11 cm wide each.
- Total length (shovel tip to rump) estimated ~3.7-4 m for a 2.2 m male.
- Game sizeCm is the footprint length. Was 600 -> model scaled to a 3.8 m shoulder (far too big).
  Model length/shoulder = 2.673/1.633 -> sizeCm 380 gives ~2.3 m withers (male). FIXED 600 -> 380.

## 4. Sexes and life stages
Males: longer, narrower symphysis, stronger/longer upper tusks (exposed >300 mm vs <300 mm in
females), broader shorter cranial table, more posterior nasal opening (larger trunk). Modelled:
adult male. Juveniles have a short symphysis (AMNH growth series).

## 5. Body plan and proportions
- Elephant-like barrel body on columnar legs; withers highest, back slopes to the rump.
- Body length (chest to rump) / shoulder ~1.0-1.1 (Bogdanov restoration ~1.0; Hubei mount ~1.0;
  Hohhot mount ~1.3, perspective). Leg clearance (belly) / shoulder ~0.4.
- Head low and elongated (neurocranium low), held forward; small/medium rounded elephant ears.
- Mandible: body high, then steeply descending (~40-50 deg) into a very long, flat symphysis,
  dorsally concave (trough), with a narrow waist (transverse ledge) and a spatulate tip about
  2-3x the waist width and about as wide as the skull (Hohhot front view, AMNH dorsal view);
  straight anterior edge formed by the two flat lower tusks.
- Upper tusks (I2): slender, nearly straight, pointing slightly down and diverging, not reaching
  the shovel tip (Wang et al. 2013; NNHM, Hezheng, Napoli skulls).
- Trunk: present and probably elephant-like (modern view); classic restorations rest it on the
  shovel. Model (user decision 2026-12-13): free, muscular, ringed, tapering trunk hanging forward
  and down clear of the shovel, its tip curled just in front of and above the cutting edge.
- Graviportal, 5-toed feet, nails (modelled 4 front / 3 hind visible).

## 6. Surface
Elephant-like wrinkled, cracked hide (inferred), sparse hair. Folds at knees, neck, trunk rings
in geometry; fine cracks in the normal map (detail "wrinkle").

## 7. Colour
Grey-brown (inferred from elephants); ivory tusks. Unknown; inferred.

## 8. Posture and movement
Walk like elephants (lateral sequence amble). Herds (bone beds of many individuals at Tunggur).
mapStyle Ground, mapLegs 2, mapHip 0.42 - fine.

## 9. Physiology and ecology
Herbivore; tooth wear and FEA suggest cutting vertical plant stems / stripping bark rather than
dredging water plants. Habitats plains, steppe, wetland margins.

## 10. References
- Side (life): Commons "Platybelodon.png" (Bogdanov-style restoration with size chart).
- Side (life, 3/4): "Modell eines Platybelodon.jpg"; "Platybelodon model.jpg" (park models).
- Side (historic): "Platybelodon.jpg" (Margaret Flinsch 1930s drawing, trunk on shovel).
- Skeleton side: "Hohhot.inner mongolia museum.Platybelodon grangeri.2.jpg"; "WPHubeiPlatybeladon.jpg";
  "Platybelodon sp. NMNS.jpg"; "Chinese Platybelodon.jpg".
- Front / head-on (skeleton): "Hohhot.Inner Mongolia Museum.Platybelodon grangeri.jpg" - shovel width.
- Top / dorsal (mandible): "Platybelodon grangeri ontogenetic growth sequence 3.jpg" (AMNH).
- Skulls: "Platybelodon NNHM.jpg", "Platybelodon grangeri-Paleozoological Museum Of China...",
  "Platybelodon danovi - Napoli", "Platybelodon Skull.jpg".
- No top view of a whole animal found; inferred from elephants + the dorsal mandible.
- https://en.wikipedia.org/wiki/Platybelodon ; Wang, He & Chen 2013, APP 58(2): 221-240,
  https://app.pan.pl/archive/published/app58/app20110009.pdf ; PBDB taxa/single Platybelodon.

## 11. Data problems
- sizeCm 600 -> 380 (fixed; see 3).
- Description "about 3 m tall" -> "about 2.2 m tall" (male shoulder height), + 9 translations (fixed).
- Model shared by no other species id.

## Face
Refs: Platybelodon restoration (Commons "Platybelodon NT small.jpg", side/three-quarter), skulls (Commons
"Platybelodon Skull.jpg", "Platybelodon NNHM.jpg", Hezheng Paleozoological Museum), Asian elephant face
(Commons "Knie's Kinderzoo Rapperswil Elephas maximus", front). The skulls show a long, low cranium with the orbit
above and behind the long tusk-bearing rostrum and the nasal opening high on the face, so the trunk root runs from
the forehead down along the rostrum. Face rework (2026-12-14): low rounded crown and a forehead sloping straight
into a broad, flat-fronted trunk root (no ledge; trunk rings fade out into the root); small almond eyes sunk in
carved sockets under a hooded brow, with lid folds and darker wrinkled skin round them (EYE_AT y -0.79, ~1/3 down
the head side, above and behind the tusk root); fleshy tusk sheaths round the upper tusks; cheeks over the jaw
muscles and a mouth line; medium, rounded ears (scale 1.35 -> 1.12, root moved forward 5.5 cm) that flare out
from the head (yaw 14 -> 24 deg) and swing out over the shoulder, with a rolled upper rim, so they show from the
front as in Asian elephants. Free trunk and shovel jaw unchanged. Inferred: soft-tissue ear size/shape and eye.

## Round 2026-12-28 (batch re-audit)
Measured against Commons "Platybelodon.png" (restoration with silhouette), "Platybelodon NT small.jpg",
"WPHubeiPlatybeladon.jpg" (Hubei mount, side), "Modell eines Platybelodon.jpg" (park model, 3/4) and Asian
elephant iNaturalist photos (obs 101782885 front face, 144499104 / 1669244 side).
- The head was too small for the body: skull (occiput to tusk sockets) / shoulder 0.35 vs ~0.4-0.5
  (male skull HMV0940 110.7 cm on a ~2.2 m shoulder; restoration ~0.38). Body trunk length / shoulder 0.9
  vs ~0.96-1.1. Fix: body, legs and tail drawn as before then scaled about the neck by
  BODY_K = (0.90, 0.97, 0.90): skull / shoulder now ~0.40, trunk length / shoulder ~0.98, head crown level
  with the withers, shovel tip ~0.23 of shoulder height above ground (restoration ~0.23).
- Flank and back fillers so the barrel has no waist/saddle from above.
- New model length/shoulder 2.66/1.45 m -> sizeCm 380 -> 400 (shoulder ~2.18 m, male 2.2 m).
- Front face: forehead and ears are narrower/smaller than an Asian elephant's; Platybelodon ear size is
  inferred, so left as is.
