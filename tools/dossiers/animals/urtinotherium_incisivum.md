# Urtinotherium incisivum

## 1. Identity
- Urtinotherium incisivum Chow & Chiu 1963; Paraceratheriidae, Rhinocerotoidea. An early giant
  indricothere, transitional between Juxia and Paraceratherium. Look-alike: Paraceratherium.

## 2. Age
- Late Eocene (holotype, Erlian Basin, Inner Mongolia; "Urtyn Obo"), genus late Eocene-early
  Oligocene (Wikipedia gives 47-35 Ma for the genus). Game Paleogene: OK.

## 3. Size (re-checked 2026-12-13)
- Holotype lower jaw IVPP V.2769 71.5 cm, "comparable to the smallest known Paraceratherium"
  (Wikipedia, Urtinotherium). Paraceratherium: largest skulls ~1.3 m, body ~7.4 m long, 4.8 m at
  the shoulder, 11-20 t (Wikipedia, Paraceratherium); P. linxiaense skull 1148 mm, and P. bugtiense
  mandible = 4/5 of P. lepidum / P. linxiaense (Deng et al. 2021 Commun. Biol., PMC8211792).
  So the Urtinotherium jaw is ~0.6-0.7 of a large Paraceratherium's linearly (~0.8 of the small
  P. bugtiense). Masses of congeners: U. parvum 2.6 t, U. intermedium 4.9-6.1 t (~1/3 of
  Paraceratherium, cube root ~0.7). -> length ~0.65 x 7.4 m = ~4.8-5 m.
- sizeCm 700 -> 500 (2026-12-13); description "close in size to Paraceratherium" -> "about 5
  metres long, some two-thirds the length of Paraceratherium" (+9 translations, prompts.json,
  newspecies copies).

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Known from jaws, teeth and few postcranial bones; the body is inferred from Paraceratherium:
  trunk ~1.25x shoulder height, belly clearance ~0.45 of shoulder height, long neck at ~35 deg,
  long pillar legs, three-toed feet.
- Full front dentition: three elongated, dagger-like incisors per jaw (crowns 4.9 cm), unlike
  the reduced set of Paraceratherium; shown as short tusk-like upper incisors.
- **Face landmarks:** known only from jaws and teeth: face inferred from Paraceratherium (closest relative): long low hornless head, nasal overhang above a retracted notch with the nostril, heavy prehensile upper lip over a short lower lip, full set of incisors under it, deep cheeks, small eyes far back, mid-sized ears; refs: Paraceratherium skull and Bogdanov restoration, rhino head mount

## 6. Surface
- Nearly hairless rhino skin (inferred), big folds in geometry, wrinkles in the normal map.

## 7. Colour
- Unknown: warm grey-brown, paler belly (kept, sets it apart from Paraceratherium's grey).

## 8. Posture and movement
- Slow browser. mapStyle Ground, mapLegs 2, mapHip 0.35: OK. Long neck -> mapLegFront/Rear set.

## 9. Physiology and ecology
- Browser of open woodland, Central/East Asia.

## 10. References
- No Urtinotherium images on Wikimedia Commons found (only text; fetch rate-limited too):
  no side, top or front view found. Body follows the Paraceratherium references
  (tools/dossiers/animals/paraceratherium_transouralicum.md: Bogdanov restoration, AMNH and
  Kazakhstan mounts), which also fill the before/after photo row.
- https://en.wikipedia.org/wiki/Urtinotherium

## 11. Data problems
- sizeCm 700 may be generous (jaw = smallest Paraceratherium); left for the user.
- Added mapLegFront 0.43 / mapLegRear 0.84 (measured from the exported FBX: ground-contact vertices of each leg pair).

## Model log
- 2026-12-12: same fixes as Paraceratherium: trunk 0.95 -> 1.1, deeper chest, columnar hind
  legs, smooth shoulder/haunch-to-leg fill (no knee groove), smaller ears, tufted tail, voxel
  0.016 -> 0.012. Tris 15.4k -> 20.4k. Verdict improved, 2 rounds.
- 2026-12-14 face pass: Paraceratherium face ported (set eyes with lids, nasal overhang + notch + set-back nostrils, hooked upper lip, lower lip, cheeks, cupped ears); max_tris 20000 -> 16000; face 0/1 -> 2
- 2026-12-28 model-iterate (batch 28), 2 rounds (shares the Paraceratherium fixes). Refs: Wikipedia media
  (mandible drawing, side; NNHM tooth) - no skeleton or life restoration of Urtinotherium exists, so the body
  stays inferred from Paraceratherium (Bogdanov restoration, skulls). Changes as in Paraceratherium:
  head_len 0.34 -> 0.40, columnar feet (foot_r 0.092 -> 0.076), slit nostrils instead of bead nostrils.
  Tris 19954 -> ~20.4k.
