# Pyrotherium romeroi

## 1. Identity
- Pyrotherium romeroi Ameghino 1888; Pyrotheria (South American native ungulates). Graviportal,
  elephant-like herbivore with tusks and probably a short proboscis. Look-alike: a tapir crossed
  with a small elephant (convergent, unrelated).

## 2. Age
- Late Oligocene (Deseadan), ~28.4-23 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- 2.9-3.6 m long; 900 kg-3.5 t by method (Wikipedia). Skull 72 cm; humerus ~50 cm, femur 63 cm
  -> shoulder ~1.4-1.6 m. sizeCm 300: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (restoration on Commons; Shockey & Daza 2005 skull figure)
- Height/length ~0.5 (without tail); skull ~0.24 of body length, long, low, narrow.
- Two pairs of flattened, forward-pointing incisor tusks (upper and lower, ~45 deg, tips meet).
- Rough nasal ridge -> short proboscis possible (inferred; size unknown).
- Graviportal pillar legs; hands semi-plantigrade, feet plantigrade.
- Small eyes, small rounded ears, short tail.
- No top view found; width inferred from the barrel-bodied restoration and elephant/tapir
  relatives (width/length ~0.3).
- **Face landmarks:** proboscidean-like face (convergent): domed forehead, small deep eyes under a heavy brow, a short drooping proboscis ending in a flared disc with front nostrils, upper flattened tusks forward and lower tusks below, lips under the trunk base, small rounded ears; refs: Bogdanov restoration, Deseado Formation restoration, P. macfaddeni skull reconstruction, MEF and Beneski skulls

## 6. Surface
- Hairless, thick wrinkled skin (inferred). Normal-map skin; no geometry folds needed.

## 7. Colour
- Unknown; grey (kept).

## 8. Posture and movement
- Slow graviportal walker. mapLegs 2, mapHip 0.32 (belly clearance 0.31 of height): OK.

## 9. Physiology and ecology
- Browser/grazer of tough plants; cross-crested (bilophodont) cheek teeth. Floodplains/forest.

## 10. References
- https://commons.wikimedia.org/wiki/File:Pyrotherium_romeroi.jpg (life restoration, side-3/4; best)
- https://commons.wikimedia.org/wiki/File:Pyrotherium.jpg (head sketch, side)
- https://commons.wikimedia.org/wiki/File:Pyrotherium_macfaddeni_skull.png (Shockey & Daza 2005)
- Beneski Museum skull and MEF Trelew jaw photos (Commons; 3/4)
- https://en.wikipedia.org/wiki/Pyrotherium
- No top or front view of the whole animal found.

## 11. Data problems
- None found.

## Model log
- 2026-12-13: smooth columnar legs over the builder joints (species-script tubes, no builder
  change), longer lower head (head_len .42->.46, snout .45->.6, tilt +8), drooping short trunk,
  bigger flattened tusks moved out in front of the trunk (0.34/0.28 -> 0.42/0.32), skin noise
  0.7 -> 0.25. Verdict good; Unity showed an ambiguous image, so unverified in-game.
- 2026-12-14 face pass: eyes set in orbits with lids under a brow (were beads), domed forehead, trunk tip turned forward-down with a disc and two nostrils, mouth line and lips, chin between the tusks, cupped round ears; face 0/1 -> 2
- 2026-12-28 model-iterate (batch 28), 4 rounds. Refs (Wikipedia media): Nobu Tamura restoration (side),
  P. macfaddeni skull reconstruction (Shockey & Daza 2005, side), MEF Trelew skull cast (three-quarter),
  P. sorondoi mandible (side), Loomis 1914 head sketch (side). The head was a long narrow anteater-like cone with
  long blade tusks; now deep and massive like the skulls: head_w 0.36 -> 0.44, head_h 0.42 -> 0.5, snout
  0.6 -> 0.45 with thicker root (0.3/0.2 -> 0.34/0.26), deeper jaw; trunk shortened by half and thickened,
  curling down; upper tusks 0.42 -> 0.34 and lower 0.32 -> 0.26, set under the trunk base and at the chin
  (tips visible from front and side as in the restoration); eyes 0.045 -> 0.055; ears larger. Tris 18891 -> 18978.
  Remaining: trunk-tip nostrils face down and are hard to see; colour inferred.
