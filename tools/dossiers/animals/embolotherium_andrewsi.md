# Embolotherium andrewsi (dossier)

## 1. Identity
Embolotherium andrewsi Osborn 1929; Brontotheriidae (Embolotheriini), Perissodactyla. Mongolian
brontothere with a single tall nasal "ram". Look-alike: white rhinoceros body; no living analogue for the ram.

## 2. Age
Late Eocene (Ulangochuian-Ergilian), 39.9-33.9 Ma (Wikipedia). Game: Paleogene. OK.

## 3. Size
Shoulder ~2.5 m; mass 2.7 t (E. andrewsi), 3.4 t (E. grangeri) (Wikipedia). Length not given; ~4.5 m
by brontothere proportions (Megacerops 4.6-5 m at the same height). sizeCm 450: plausible, kept.

## 4. Sexes and life stages
Dimorphism in ram size likely as in other brontotheres (unknown). Modelled: adult.

## 5. Body plan and proportions
- Ram (Osborn 1929 skull, refs/01 lateral + front view B; AMNH skull refs/02): rises from the FRONT of the
  snout, nearly vertical in E. andrewsi (E. grangeri ~45 deg forward), height ~0.6-0.7 of skull length;
  front view a narrow stem widening to a broad U-topped paddle with a median groove.
- Skull long and low; head carried low (life reconstruction refs/03).
- Body as Megacerops: shoulder/length ~0.55, belly clearance ~0.38-0.4 of height, withers hump, back sloping to hips,
  columnar legs, 4 front / 3 hind toes (brontothere).
- Small ears; eyes mid-side behind the ram base.
- **Face landmarks:** dished face rising into the tall nasal shield; nostrils in a notch under the shield root; short broad upper lip in front, lower lip set back; wide cheekbones; small eyes mid-side behind the ram base; small ears; refs: Osborn 1929 skull (side + front), AMNH skull, life reconstruction (Wikimedia)

## 6. Surface
Thick, nearly hairless hide (inferred); ram skin-covered bone, not keratin.

## 7. Colour (inferred)
Grey-brown, darker back, paler belly; ram same hide, slightly darker.

## 8. Posture and movement
Graviportal walker. mapHip measured 0.37 on the rebuilt mesh (was 0.24).

## 9. Physiology and ecology
Browser of soft plants on floodplains / riverine forest of Mongolia and Inner Mongolia; ram possibly a
resonating nasal chamber / display and shoving.

## 10. References
- refs/03 life reconstruction (side) - Wikimedia Commons "Embolotherium andrewsi life reconstruction".
- refs/01 Osborn 1929 skull figure (lateral A + front B).
- refs/02 AMNH skull on display (lateral/oblique).
- Wikipedia https://en.wikipedia.org/wiki/Embolotherium ; body after Megacerops skeletal (Abel 1919).
- No top or quarter life view found (top photo column repeats refs/03): inferred from Megacerops mounts.
- Ram angle: refs/03 restoration leans it ~45 deg forward (as in E. grangeri); followed Wikipedia + Osborn 1929 (E. andrewsi nearly vertical).

## 11. Data problems
- mapHip 0.24 -> 0.37 (measured: belly 0.540 / height 1.467); added mapLegFront 0.45 / mapLegRear 0.86.
- Description ("single tall, broad bony shield above the snout") fine.

## Model log
- 2026-12-14 face pass: eyes set in orbits with lids (were beads), carved nostril notch under the shield, upper/lower lip, cheekbones, cupped ears raised out of the neck; smoother forehead slope into the shield; face 0/1 -> 2
- 2026-12-28 re-audit (b24). Refs (Wikipedia article images, all lateral/front views):
  Embolotherium_NT restoration (N. Tamura, side three-quarter), Titanotherium_robustum side
  skeletal (Megacerops, body proportions: withers hump, sloping back, belly ~0.38 of height),
  Embolotherium_andrewsi_skull_2 (front view of the ram: stem widening to a U-topped paddle
  about skull-wide, hollow front with median groove), skull_(cropped) and Orlov museum skull
  (lateral: ram rising from the front of the snout, leaning ~20 deg forward), Osborn figure
  A-D (Nasamplus_vs_Embolotherium), AMNH 26000 plate, Two_Embolotherium (Osborn-era drawing).
  r0 scores: proportions 1, silhouette 0 (lumpy balls-and-tubes trunk, narrow from above),
  anatomy 0 (tiny drooping head; the ram a round column), face 1.
  Rebuilt on ceratotherium_simum.build_rhino (one lofted barrel body, pillar legs with
  forearm/gaskin swellings, three nails, skin folds; lofted head with sculpted eye sockets,
  nostrils and lip line) through a new build_bronto(R, F, ram, parts) helper in this script
  (also used by megacerops_coloradensis.py); the ram is its own loft (ram_loft): half-width
  0.07 -> 0.165 (U-topped paddle), half-depth 0.15 -> 0.045, height 0.66 x skull, root at
  t 0.80 on the snout, lean 18 deg, median groove. Withers hump 1.55 over hips 1.23, belly
  0.53 (~0.34 of height), head 0.66 long (~0.23 of length) pitched 24 deg. Tris 20712 -> 17362.
  measure: length 2.67, height 1.56 (longest side = length, as sizeCm). Unverified in-game.
