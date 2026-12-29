# Andrewsarchus mongoliensis (dossier)

## 1. Identity
Andrewsarchus mongoliensis Osborn 1924; Andrewsarchidae, basal Cetancodontamorpha (closest to
entelodonts, hippos, whales). Look-alike: an entelodont ("hell pig") with a longer snout.

## 2. Age
Middle Eocene (Irdinmanhan), 47.8-42.7 Ma; Inner Mongolia (Wikipedia). Game: Paleogene. OK.

## 3. Size
KNOWN: holotype cranium 83.4 cm long, 56 cm across the zygomatic arches; a mandible; teeth.
INFERRED: Osborn 1924 3.82 m / 1.89 m shoulder from mesonychid proportions; later authors (Szalay & Gould
1966) say entelodont proportions give smaller values. Modelled ~3.5 m (sizeCm 350), shoulder ~1.6-1.7 m.

## 4. Sexes and life stages
Unknown. Modelled: adult.

## 5. Body plan and proportions (ALL INFERRED except the skull)
- Restored after entelodonts (Daeodon/Archaeotherium mounts): withers hump, deep chest, long legs,
  hoofed toes (digitigrade/unguligrade), belly ~0.4 of height, short neck.
- Head ~0.24 of length: long snout, very wide zygomatic arches, big blunt teeth.
- small ears, eyes mid-side behind the snout.
- **Face landmarks:** very long low skull (83 cm) with a straight top line from brow to nose, the muzzle deep to its end and tapering; small rounded nose bulb with comma nostrils (not a pig disc); long smiling mouth line to below the eye; cheek pad behind the mouth corner; small high eyes; fairly large round ears; refs: AMNH skull, portrait restoration (Wikimedia 'Portrait of Andrewsarchus')

## 6. Surface
Short sparse hair inferred.

## 7. Colour (inferred)
Dark grey-brown, darker back and legs, paler belly.

## 8. Posture and movement
Walker/trotter. mapHip 0.35 -> 0.40 measured on the rebuilt mesh.

## 9. Physiology and ecology
Omnivore: carrion, bones, shellfish, tough plants (dentition).

## 10. References
- refs/01 AMNH holotype skull (lateral); refs/02 head portrait restoration (side). Wikimedia Commons.
- Body template photos in the before/after row: Daeodon skeletal CM 1594 (side) and a Daeodon 3D
  restoration (quarter), because no Andrewsarchus body exists.
- Wikipedia https://en.wikipedia.org/wiki/Andrewsarchus .
- Body: Daeodon / entelodont mounts (see daeodon_shoshonensis.md). No top view: inferred.

## 11. Data problems
- mapHip 0.35 -> 0.40; added mapLegFront 0.43 / mapLegRear 0.83.

## Model log
- 2026-12-13 face rework: eyes set in carved orbits with lids under a brow, cheeks, nose pad with nostrils, long mouth line, cupped round ears; face 0/0 -> 1/1, nose pad too big/piggy against the portrait restoration
- 2026-12-14 face pass 2: nose pad 0.8 -> 0.6 with small side nostrils (was a big pig disc), tapering muzzle (tip radius .24 -> .2, narrower), straight bridge, deep lower jaw, cheek pads, ears .14 -> .2; face 1 -> 2
- 2026-12-28 re-audit (batch 23), 5 rounds. Refs: Wikipedia/Commons (en/de/fr media lists): AMNH holotype skull lateral (2 photos)
  and Osborn 1924 dorsal skull plate (zygomatic width ~0.67 of length), 'Portrait of Andrewsarchus' (head side), Andrewsarchus DB
  (Bogdanov) full-body restoration; entelodont body templates Daeodon_shoshonensis_.png (side-quarter 3D), Daeodon_shoshonensis_2.png
  (front-quarter 3D), Daeodon skeletal CM 1594 (side), Knight entelodont, Dinohyus mount. No top view of a body: inferred from the skull
  dorsal view and the Daeodon mounts.
  Changes: legs were straight pillars -> longer and slimmer (shoulder 1.10 -> 1.16, hip 0.95 -> 0.99, depth 0.29 -> 0.27,
  fore_r 0.095 -> 0.078, hind_r 0.105 -> 0.092, shin 0.62 -> 0.45) with muscle high on forearm/shank, wrist and hock knobs,
  fetlocks and two splayed hoofed toes (species-local legs_detail); belly clearance/height 0.40 -> 0.45 (Daeodon skeletal ~0.48),
  so species.json mapHip 0.40 -> 0.45. Head 13 % shorter (head_len 0.48 -> 0.42: head ~95 cm on the 83 cm skull, was ~110 cm),
  neck carried lower (neck_angle 4 -> -8), zygomatic flare wider and longer. 18823 -> 18541 tris.
  Left: the shared "skin" bake still looks pebbly (fur bake tried: streaky; hide: pebbly), body barrel still fairly tubular.
