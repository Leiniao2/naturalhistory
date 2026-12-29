# Kubanochoerus gigas (dossier)

## 1. Identity
- *Kubanochoerus gigas* (Pearson, 1928), Suidae, Listriodontinae (Kubanochoerini). Giant long-legged horned pig.
- Closest living look-alike: giant forest hog (*Hylochoerus*) / warthog body on longer legs, with a forehead horn.

## 2. Age
- Genus Burdigalian-Serravallian, ~17.2-11.6 Ma (Wikipedia, Kubanochoerus); K. gigas Middle Miocene of China
  (Tongxin, Ningxia; Gansu; NMNS label "Mid Miocene 15-12 Ma"). Game: Neogene-Neogene: OK.

## 3. Size
- Shoulder height ~1.0 m, mass up to ~500 kg (Wikipedia). Head+body ~2.0-2.2 m (inferred from mounts: skull
  ~0.55-0.6 m is ~0.27 of head+body). Game sizeCm 220: OK (kept).

## 4. Sexes
- Males: large frontal horn; both sexes small supraorbital "eyebrow" horns (Wikipedia; Anhui Museum label:
  "眼睛上有细小的角, 前额长有一个更大的角"). Modelled: adult male.

## 5. Body plan (measured)
- Restoration side (A6 digital): withers height / head+body ~0.49; belly clearance ~0.45 of shoulder height;
  head ~0.26 of head+body, carried low (snout ~0.6 shoulder height); neck short and thick, no visible neck.
- Beijing mount (side/three-quarter) and Hezheng mount (front-quarter): long wedge-shaped skull, deep at the back;
  frontal horn on the forehead just in front of the orbits, aimed forward and up ~25-35 deg above the skull line,
  length ~0.3 of skull length; large upper canines flaring sideways/up; long slender limbs; unguligrade,
  4 toes with 2 main hoofs.
- Back highest at the withers, slightly sloping; rounded rump; thin tail with terminal tuft.
- Eyes small, mid-side, high on the head; ears pointed, upright.
- No top view found (Wikimedia Commons Kubanochoerus categories, web search); width inferred from suid
  build (Hylochoerus): trunk width/length ~0.27, egg-shaped cross-section.

## 6. Surface
- Sparse bristly hide (inferred from suids); geometry: smooth body, normal map "skin".

## 7. Colour (inferred)
- Grey-brown, darker lower legs, slightly paler belly; horn and tusks pale bone/ivory.

## 8. Posture and movement
- Walk/trot, fully erect unguligrade. mapStyle Ground, mapLegs 2, mapHip 0.48: OK (model belly/height ~0.39-0.42
  incl. horn; kept 0.48 as hip height fraction).

## 9. Physiology/ecology
- Omnivore/browser-rooter of Miocene woodlands; males head-butted/jousted with the horn.

## 10. References
- Side (best): Kubanochoerus_robustus_A6_digital.jpg (Commons, life restoration, side).
- Three-quarter front: Kubanochoerus_robustus.jpg (Commons, 3D restoration).
- Front-quarter skeleton: Fossils_at_Hezheng_Paleozoological_Museum_13.jpg (Hezheng mount, K. gigas).
- Side/three-quarter skeleton: Kubanochoerus_skeleton_at_the_Beijing_Museum_of_Natural_History(_2).jpg.
- Skull three-quarter: Skull_of_Kubanochoerus_gigas.JPG (NMNS Taiwan, Gansu specimen).
- Stylised side drawing: Kubanochoerus_gigas.jpg (Commons).
- Label: Anhui_Museum_20240810_162809.jpg (horns description).
- Text: https://en.wikipedia.org/wiki/Kubanochoerus ; https://prehistoric-wildlife.com/species/k/kubanochoerus.html
- Top view: none found.

## 11. Data problems
- None found (sizeCm 220, ages, description consistent).

## Face (face rework 2026-12-14)
- Photos: front = Hylochoerus meinertzhageni head-on (closest living-relative face; Commons), side = Kubanochoerus
  A6 life restoration, three-quarter = Kubanochoerus 3D restoration (Commons), plus the NMNS K. gigas skull (lateral).
- Old head: tapering cone snout ending in a pink bulb (no rhinarium), pointed cone ears that read as extra horns,
  bead eyes with no brow, long straight tusks jutting sideways, no mouth line.
- New head (custom lofted suid head in the species script, builder untouched): deep skull with broad cheek pads,
  near-straight dorsal line, snout of almost even depth (~0.27 HL) ending in a flat, bevelled, forward-facing nose disc
  with two nostrils; bony brow over each small high eye (eye_r 0.021 -> 0.022) under the supraorbital horn; frontal
  boss under the male horn; long dark gape back to t~0.53 HL; lip flanges round short, upturned upper canines
  (0.12 -> 0.10, curling up); upright leaf-shaped ears ~0.32 HL. Face scored 2 front and side. LOD0 19.6k -> 20.1k tris.

## Re-audit 2026-12-28 (b20, 6 rounds)
- Refs this round: Wikipedia media list (A6 life restoration side; Commons drawing; Beijing mount; NMNS skull) and
  iNaturalist Hylochoerus meinertzhageni (obs 162323604, front-quarter face) as the living-relative face.
- Body was a flat-sided slab from above with a separate rump lobe and short legs (belly 0.36 incl. horn but
  legs/body ~30 % short vs the A6 restoration). Added a rounded barrel widest at mid-body plus broad shoulders and a
  rounded rump (top view now an egg; width/length 0.28), lengthened legs (leg_f 0.46 -> 0.53, leg_h 0.47 -> 0.54),
  shallower belly (belly 1.18 -> 1.0), head carried lower (neck_angle 8 -> -6, head_pitch 24 -> 30).
- Face: snout tapers to a smaller rhinarium disc (snout half-width 0.13 -> 0.11 HL, disc radius 0.126 -> 0.104 HL)
  as in the restoration and skull; horn-like cone ears replaced by thin, cupped, pointed leaf ears (0.30 HL).
- Tris 20104 -> 20544. Left: face soft tissue inferred (Hylochoerus/Sus); horn proportions from the skull. Unverified in-game.
