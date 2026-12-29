# Hydropotes inermis — dossier

## 1. Identity
- *Hydropotes inermis* Swinhoe 1870, Chinese / Korean water deer; Cervidae, Capreolinae.
- The only living deer with no antlers in either sex; bucks have long tusk-like upper canines.
- Look-alikes: musk deer (Moschus), muntjac, roe deer doe.

## 2. Age
- Living; fossils from the Pleistocene of China (game: Quaternary - living). OK.

## 3. Size (Wikipedia; ADW)
- Head and body 77.5-100 cm, shoulder 45-57 cm, tail 6-7.5 cm, mass 9-14 kg. sizeCm 90 OK.

## 4. Sexes and life stages
- Bucks: upper canines 5-8 cm hanging below the lip (movable in the socket). Does: tiny canines,
  otherwise alike (does slightly smaller). Modelled: buck (main) + doe (femaleModel).
- Fawns: born in May-June, 2-3 (up to 7) per litter, with faint pale spots/lines on a darker
  coat that fade within ~2 months (photo refs_hyd/03). NOT modelled yet (missing form).

## 5. Body plan and proportions (refs_hyd/05 buck side, refs_hyd/04 front, refs_hyd/02 head, skeleton 01)
- Hind legs longer: rump (~0.56 m) higher than withers (~0.50 m); back rises to the haunches.
- Deep trunk (trunk length : depth ~1.8), belly clearance ~0.5 of withers.
- Neck long and thick, carried up at ~55 deg; head ~0.18 m, held near level.
- Face: short tapering muzzle (eye-to-nose ~0.5 HL), big dark eyes with a dark preorbital line,
  black moist nose, pale lips and chin; large rounded ears ~0.5 HL, set high, held up and out,
  white-haired inside ("teddy-bear" look).
- Unguligrade, two hooves + dewclaws; tiny tail.

## 6-7. Surface and colour
- Coarse, thick coat; summer reddish-brown, winter greyer-brown; face grey-brown; cream throat,
  belly and inner legs; inner ears whitish; dark nose and eyes.

## 8. Posture and movement
- Bounding run, good swimmer; solitary or pairs, small groups in good habitat (reed beds, river
  flats). mapStyle Ground; mapHip 0.54 -> 0.37 (model belly/height).

## 9. Ecology
- Grazer/browser of reeds, grasses, herbs; wetlands and riverside meadows.

## 10. References
- refs_hyd/05 "Hydropotes inermis male.JPG" (Commons) — buck, SIDE (best side view).
- refs_hyd/04 "Hydropotes inermis inermis Whipsnade Zoo (crop)" — FRONT, whole animal.
- refs_hyd/02 "Chinese water deer Stuffed specimen 2" — FACE three-quarter, tusks.
- refs_hyd2/03 "Hydropotes inermis 531686593" — FACE front (in grass).
- refs_hyd/01 RVC skeleton — side; refs_hyd/03 doe with two fawns.
- Top view: none found; inferred from front + side.
- https://en.wikipedia.org/wiki/Water_deer ; https://animaldiversity.org/accounts/Hydropotes_inermis/

## 11. Data problems
- mapHip 0.54 -> 0.37; femaleModel added (HydropotesInermisFemale, femaleMapHip 0.37).

## Model log
- 2026-12-28 (model-iterate, 4 rounds): old model was the generic builder's sausage trunk, tube
  snout and disc ears. Rebuilt in the species script: lofted deep trunk rising to the haunches
  (withers 0.50, rump 0.57), slim legs with long hind legs, two hooves + dewclaws, thick neck at
  55 deg, lofted short deer head (eye at 0.46 HL, eye-nose ~0.48 HL, broad cheeks 0.55 HL),
  black nose pad + nostrils, gape, pale lips/chin/eye ring, dark preorbital line, big cupped
  round ears 0.49 HL with white insides, buck tusks 6.8 cm curving down and back; doe without
  tusks. Tris 8.8k -> 10.3k (doe 10.0k). Missing: spotted fawn form. Unverified in-game.
