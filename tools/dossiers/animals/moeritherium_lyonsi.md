# Moeritherium lyonsi

## 1. Identity
- Moeritherium lyonsi Andrews 1901; Proboscidea, Moeritheriidae. An early, pygmy-hippo- or
  tapir-like relative of elephants. Look-alikes: pygmy hippo, tapir.

## 2. Age
- Fayum (Qasr el Sagha Fm), Egypt; late Eocene, 37-35 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- M. lyonsi: shoulder 70 cm, length ~230 cm, ~235 kg (Wikipedia, after Larramendi 2016).
  Game sizeCm 200 (script and older popular sources ~2 m): ~13 % short of Wikipedia's 230 -
  listed for the user, not changed. Description "about 70 cm at the shoulder": OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (mounted skeleton; Harder restoration; recon statue)
- Very elongate body, shoulder/length ~0.30 (model 0.29); limbs extremely short (about half
  elephant proportions); belly low. Head long and low, no trunk (tapir-like mobile upper lip),
  short tusks: upper pair pointing down, lower pair spade-like forward. Eyes and ears high on
  the head. Short tapering tail.
- **Face landmarks (2026-12-14):** Face (sculpture restoration; skull; hippo/tapir-like): long low head, overhanging fleshy upper lip with slit nostrils on top, small eyes high under a low brow, small rounded ears high, short tusks.

## 6. Surface
- Sleek, lightly wrinkled skin (inferred; normal map).

## 7. Colour
- Unknown; dark brownish grey, paler belly (kept).

## 8. Posture and movement
- Semi-aquatic wader/swimmer. mapLegs 2, mapHip 0.23 (OK for the short legs).

## 9. Physiology and ecology
- Isotopes: lived in rivers/swamps eating water plants (Liu et al. 2008). Herbivore: OK.

## 10. References
- Side skeleton: commons File:Moeritherium_sp.jpg (mount).
- Three-quarter: File:Moeritherium.jpg (H. Harder restoration).
- Front: File:Moeritherium_recon.jpg (life-size statue, front-quarter).
- Skull: File:Moeritherium_lyonsi_skull.JPG, File:Moeritherium_AMNH.jpg.
- Top: no top view found (width inferred from the mount).
- Text: https://en.wikipedia.org/wiki/Moeritherium

## 11. Data problems
- sizeCm 200 vs Wikipedia 230 cm (uncertain; for the user).

## Model notes (2026-12-13)
- Triage: r0 already passes (long barrel on short pillar legs, tapir-like lip, small tusks,
  high eyes and ears). No change. 12280 tris.

- 2026-12-13: sizeCm 200 -> 230 (Wikipedia, typical M. lyonsi length); portrait prompt and newspecies copies updated.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): bead eye replaced by a small deep-set eye with upper and lower lids under the brow (rest already matched).
- 2026-12-28 re-audit (model-iterate batch 28): compared with the mount (side), Larramendi silhouette
  (side, Wikipedia), Harder restoration (three-quarter) and the RBCM skull (side). Scores: proportions 2
  (h/L 0.34 incl. head, very short legs, low belly), silhouette 2, anatomy 2 (low head, overhanging lip,
  down-pointing upper and forward lower tusks), face 2 (high small eyes, rounded ears, tapir/hippo lip),
  colour 1-2 (inferred). No change; 16713 tris. Front-view snout is broad and hippo-like, which
  matches the skull width.
