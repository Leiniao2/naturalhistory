# Equus quagga - Plains zebra (dossier)

## 1. Identity
- Equus quagga Boddaert, 1785; plains / common / Burchell's zebra. Group: Equid (Perissodactyla, Equidae) - correct.
- A stocky, short-legged striped wild horse of the East and southern African grasslands. Closest look-alike: the
  domestic horse / Grevy's zebra (larger, narrower stripes, no shadow stripes).

## 2. Age
- Living species; E. quagga fossils from the Middle Pleistocene (~0.7 Ma) on. Game: firstAge Quaternary, lastAge "" (extant). OK.

## 3. Size (Wikipedia "Plains zebra"; ADW Equus quagga)
- Head-body length 217-246 cm, tail 47-56 cm, shoulder height 127-140 cm, mass 175-385 kg (males ~10% heavier).
- sizeCm 240 = head-body length. The tail hangs down, so the model's longest side (muzzle to rump) is the
  head-body length; at sizeCm 240 the final model gives withers ~0.83/1.49 x 240 = 134 cm (real 127-140). Kept.

## 4. Sexes and life stages
- Little dimorphism: stallions slightly larger with a thicker neck. Foals brown-and-white, long-legged.
  Modelled: adult (either sex).

## 5. Body plan and proportions
Measured on the Etosha 2014 side photo (Commons) and checked on Namutoni 2012 and the Tarangire 2024 photo:
- body length (point of shoulder to buttock) : withers height ~1.10-1.15 (Etosha 1.14, Namutoni ~1.1).
- belly clearance : withers height ~0.43-0.48 (Etosha 0.43).
- head length : withers height ~0.35-0.42; poll height : withers ~1.10-1.15 when standing alert.
- neck thick, ~45 deg; back level, croup round; unguligrade, one hoof per foot; tail reaches the hocks.
- Face (Mohawk profile photo, Etosha 2019 front photo): head depth at the jowl ~0.45 L, at the muzzle ~0.26 L;
  forehead width at the orbits ~0.42 L, nasal bridge ~0.22 L, muzzle ~0.27 L wide; eye ~0.27 L from the poll,
  high on the side under a bony rim; ears ~0.4 L, broad lance-shaped, upright; short upright mane with a forelock tuft.

## 6. Surface
- Short sleek coat; upright brush mane (geometry); muzzle soft and dark. Fine hair is normal-map only.

## 7. Colour (known)
- White to cream with black stripes: vertical on the barrel and neck, bending into broad diagonal/horizontal bands on
  the haunch; transverse "gridiron" bands on top of the croup; rings on the legs (to the hoof in northern/Grant's
  zebras, fading in southern populations); narrow bands across the face, and narrow vertical stripes on the
  forehead fanning out over the brows (arched pattern). Brownish shadow stripes on the rump in southern forms.
  Black dorsal line; black muzzle; ears white inside with dark tips.

## 8. Posture and movement
- Walk, trot, gallop (to ~55-65 km/h); large herds, family harems. mapStyle Ground, colonySize 2. OK.

## 9. Ecology
- Grazer of short grasslands and savanna; migrates with wildebeest. Diet Herbivore. OK.

## 10. References (Wikimedia Commons)
- Side (best): File:Equus_quagga_burchellii_-_Etosha,_2014.jpg; also File:Equus_quagga_(Namutoni,_2012).jpg,
  File:Cebras_comunes_(Equus_quagga),_parque_nacional_de_Tarangire,_Tanzania,_2024-05-25,_DD_90.jpg.
- Front: File:Plains_Zebra_Front_2019-07-25.jpg; File:Plains_zebra_in_Mlilwane_Wildlife_Sanctuary_01.jpg.
- Three-quarter: File:Plains_Zebra_Equus_quagga.jpg (Ngorongoro); File:Zebra_2013_10_06_1274.jpg.
- Top / high oblique: File:Cebras_de_Burchell_(Equus_quagga_burchellii),_vista_aerea_del_delta_del_Okavango
  (herd from the air, dorsal stripe and croup pattern); File:Zebry_(Zebras)_a_Okavango_delta_-_Botwsana_-_panoramio.jpg
  (too small for detail). No true vertical top view found; dorsal pattern taken from the oblique aerial photo.
- Face side: File:Zebra_Profile_with_Mohawk.jpg. Face front: Plains_Zebra_Front_2019-07-25.jpg.
- Text: https://en.wikipedia.org/wiki/Plains_zebra ; https://animaldiversity.org/accounts/Equus_quagga/

## 11. Data problems
- None found: sizeCm 240 (head-body), ages, group, habitats, diet and description agree with the sources.

## Model notes (2026-12-13, model-iterate)
- Script tools/blender/equus_quagga.py. Old model had foal proportions (body/withers 0.84, belly clearance 0.54,
  head high, poll/withers 1.31, longest side = height) and a thin tube head with bead eyes; stripes sawtoothed.
- Now: a proportion warp (barrel x1.30, legs shortened, neck tilted 16 deg) gives body/withers ~1.03-1.1,
  clearance 0.44, poll/withers 1.10, longest side = length; head lofted from measured sections with jowls,
  masseters, orbital rims, nostril wings and chin; forehead arch stripe pattern; croup gridiron; stripe cuts
  bisected to the true isoline (crisp edges); mane striped per hair column. LOD0 25.0k -> 20.4k tris.

## Face fixes 2026-12-28 (model-iterate)
Refs (Commons thumbnails): "Equus quagga burchellii - Etosha, 2014" (side), "Plains Zebra Equus quagga" (front
three-quarter, face); iNaturalist research-grade photos (various views, foals).
Fixed: the dark muzzle covered only the last 4 cm along y, so the steeply carried head showed a striped nose ->
now the last ~22% of the head (nose and lips) shades to the dark muzzle; the ears floated above the poll with a
visible gap from the front -> bases sunk 2.5 cm and ears 1.5 cm longer; the eyes were beads stuck on the skin ->
glossy eyes sunk into the head with a dark lid rim (nh_neo_quad.set_eye). LOD0 20444 -> ~21.2k (stripe cuts).
Left: rump stripes stay vertical (plains zebras turn them diagonal/horizontal over the haunch, with shadow
stripes); body facets show at close range; tris above the 10k guideline because of the per-face stripe cuts.
