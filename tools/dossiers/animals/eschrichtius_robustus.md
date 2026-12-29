# Eschrichtius robustus (grey whale)

## 1. Identity
- Eschrichtius robustus (Lilljeborg 1861); Eschrichtiidae, Mysticeti. Bottom-feeding baleen whale
  of the North Pacific. Look-alike: none close; humpback (has a dorsal fin, long flippers).

## 2. Age
- Fossils from the Late Pleistocene (Eschrichtius sp. back to the Pliocene); living.
  Game Quaternary-present: OK.

## 3. Size
- Adults 13-15 m, females larger (to ~15 m); 15-35 t. Calves ~4.5 m. Game sizeCm 1400: OK.

## 4. Sexes and life stages
- Females slightly longer; otherwise alike. Calves darker, fewer barnacles. Model: adult.

## 5. Body plan and proportions
- Measured on the NOAA side plate (silhouette scan): max depth 127 px / 840 px snout-to-fluke-tip
  = 0.15; head depth at 20 % of length 0.115; hump ~0.60 of length from the snout, followed by
  8-14 knuckles to the flukes; peduncle narrow, laterally compressed.
- Top view (CINMS/MBNMS drone photo): narrow triangular head, body width ~0.17-0.18 of length,
  flippers ~1/4 back from the snout.
- Head short (~1/5 of length), narrow, arched mouth line, 2-5 short throat grooves, V-shaped
  blowhole. Flippers short, paddle-shaped, pointed (~1/8 length). Flukes ~1/4 of length wide,
  pointed swept tips, convex S trailing edge, deep median notch (fluke-up photo ALM 1702 p1).
- Eye small, just above and behind the mouth corner.

## 6. Surface
- Barnacle clusters (Cryptolepas) and cyamid lice, densest on the head and back; ring scars.
  Geometry: raised barnacle clusters, throat grooves, mouth groove, hump and knuckles.

## 7. Colour
- Mottled slate grey, heavily dappled with white/pale scars and cream-orange barnacle patches. Known.

## 8. Posture and movement
- Slow cruise 7-10 km/h, longest mammal migration (Arctic <-> Baja lagoons), side-rolls to suck
  sediment. Solitary or small groups. mapStyle Swim, colonySize 1: OK.

## 9. Physiology and ecology
- Benthic suction feeder on amphipods; short cream baleen (5-40 cm).

## 10. References
- https://commons.wikimedia.org/wiki/File:Eschrichtius_robustus_NOAA.jpg (side, best profile)
- https://commons.wikimedia.org/wiki/File:CINMS_and_MBNMS_gray_whale_and_calf_(48770472308).jpg (top, drone)
- https://commons.wikimedia.org/wiki/File:Gray_whale.jpg (spyhop: head-on/front of the rostrum)
- https://commons.wikimedia.org/wiki/File:Eschrichtius_robustus_01.jpg (breach, three-quarter head)
- https://commons.wikimedia.org/wiki/File:Eschrichtius_robustus_ALM_1702_p1.jpg (flukes)
- https://commons.wikimedia.org/wiki/File:Greywhale845.jpg (underwater, dorsal-oblique)
- https://commons.wikimedia.org/wiki/File:Grauwal-drawing.jpg (historical spyhop drawing)
- Skeleton not needed (living). Further Wikimedia searches rate-limited (429).

## 11. Data problems
- None.

## Model log
- 2026-12-13: body depth 0.177 -> 0.152 of length (HALF_H tables x~0.86, head and mid-body) to
  match the NOAA plate; flukes reshaped with pointed swept-back tips and a convex trailing
  edge; nh.run handling for --views/--quality. 18120 -> 17016 tris. Verdict improved.

## Face
- References: front = spyhop photo (Marc Webber/USFWS, Commons) and Commons "Gray_whale.jpg" spyhop;
  side = NOAA Fisheries species illustration (head crop). Second side-angle check: breach photo
  Eschrichtius_robustus_01.jpg.
- Landmarks: top line of the head runs almost straight on from the back to a high, blunt snout tip;
  chin and throat slope up to it from below. Rostrum a narrow ridge above broader lower jaws (front).
  Mouth line low near the tip (~0.70 of head depth from the top), arching up to ~0.41 along the jaw,
  then curving down to the corner (~0.58); the small eye sits right at the end of the line, a little
  above, in a low mound. Blowholes a V on top. Barnacle crust on the top of the rostrum, lips clear.
- 2026-12-14 face rework (5 rounds): head centre line raised (CENTER_Z tip -0.035 -> +0.060) so the top
  line is flat and the chin slopes; head half-width -11 % (y -0.84: 0.094 -> 0.084); rostrum narrows
  42 % toward the crown with a 13 % lower-lip flare below the mouth; new MOUTH_F arched mouth line cut
  as a continuous 9 mm groove on locally subdivided mesh (barnacles kept off the lips); eye moved to the
  end of the line, smaller (0.009 x 0.017), on a mound with dark lids. Face 1 -> 2 (front and side).
  Tris 17016 -> 21160 (LOD1 7406, LOD2 2538). Unity shot still showed the old mesh: unverified in-game.

## Re-audit (2026-12-28, b13)
- References: en.wikipedia Gray whale images (refs_gray_wp): 05 side (NOAA-style), 08 spyhop (front), 12 underwater
  side-3q (MMC), 04 Scammon plate (side), 02 mother and calf, 11 skeleton.
- Biggest difference: colour. The model was covered in large cream/yellow camouflage-like blotches (barnacle
  noise at ~0.1 of the length per patch, BARNACLE (0.82,0.78,0.66)); photos show dark slate grey with dense small
  white-grey mottles and barnacle clusters a few % of the length across, whitish with a little orange lice.
- Changes: SLATE 0.44->0.37, SLATE_DARK 0.30->0.24 (darker base); barnacle noise frequency 8->14, fewer and softer
  clusters (threshold 0.80-0.8d -> 0.92-0.75d, 0.85 max), crust paler/whiter (0.80,0.78,0.72), less orange lice.
  Shape unchanged (21.2k tris, slightly over the 20k hero budget; not reduced to keep the face mouth groove).
- Body may still be a little slender against the underwater photo (depth 0.152 L by the NOAA plate); left.
  Unverified in-game.
