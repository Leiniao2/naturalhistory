# Didelphodon vorax

## 1. Identity
- Didelphodon vorax Marsh 1889; Metatheria, Stagodontidae. Opossum-sized, durophagous
  early relative of marsupials. Look-alike: Virginia opossum / Tasmanian devil / otter.

## 2. Age
- Hell Creek, Lance, Frenchman, Horseshoe Canyon, Scollard formations; late Maastrichtian
  ~69-66 Ma. Game Cretaceous: OK.

## 3. Size
- Skull 12.2 cm; mass ~5.2 kg (Wilson et al. 2016, Wikipedia); "Virginia opossum-sized".
  No published total length. By opossum proportions (skull ~0.25 of head-body) head-body
  ~45-50 cm, tail ~25-40 cm. sizeCm 60 kept (see 11).

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (RMDRC skeleton cast, skull casts)
- Short, very broad skull, wide zygomatic arches, massive bulbous premolars, big canines.
- Limbs moderately long, plantigrade, five digits; back arched over the loins.
- Tail length unknown (cast restored with a short tail); modelled medium (~40%).
- Semi-aquatic (isotopes, tarsals): otter-like stream forager.
- **Face landmarks (2026-12-14):** Face (restoration 05; Virginia opossum as closest living relative): short robust opossum face; pinkish nose pad with side nostrils; dark-ringed eyes set in the side; pale face; thin rounded dark ears; long whiskers; big canines.

## 6. Surface
- Fur (inferred): normal map; geometry only the silhouette, ears, canines, nose.

## 7. Colour
- Unknown (inferred): dark brown with grizzled back, pale face and throat.

## 8. Posture and movement
- Quadruped walker and swimmer. mapStyle Ground, mapLegs 2, mapHip .55: OK.

## 9. Physiology and ecology
- Highest bite-force quotient of any known mammal of its size; ate snails, bones, small
  vertebrates, carrion.

## 10. References
- https://en.wikipedia.org/wiki/Didelphodon
- Commons: Didelphodon_Clean.png (skeleton cast, side), Didelphodon_vorax_skull dorsal /
  caudal / left & right lateral (museum casts), Didelphodon_Skull_Clean.png, Children's
  Museum of Indianapolis mandible.
- No life restoration fetched; no front/top life view (skull dorsal used for width).

## 11. Data problems
- sizeCm 60 "including tail" may be short (opossum-sized: 60-90 cm); no sourced total
  length exists, so kept and listed for the user.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes with dark eye patches, pink nose pad + nostrils, cheeks, lip line, dark cupped ears, whiskers (bead eyes, ball nose, disc ears removed).
- 2026-12-28 re-audit (b24). Refs (Wikipedia article images): Didelphodon_Clean (mounted
  skeleton, side: robust head ~0.25-0.3 of head-body, semi-erect limbs, moderate tail),
  Didelphodon_NT_small (N. Tamura restoration, side three-quarter: otter-like, closed mouth,
  small ears, long thin tail), Didelphodon_skull_restoration (Wilson et al. 2016: top, front,
  side views - very broad cheek arches, short broad snout), Didelphodon_coyi jaw, molar;
  iNaturalist Didelphis virginiana research-grade obs (living-relative face: pointed pink nose,
  dark eye ring, thin dark round ears). r0 scores: face 1 (the lower jaw hung open as a separate
  slab, a round hamster-like head), surface 1 (lumpy fuzz). Fixes: no separate jaw (jaw_open
  6 -> closed, jaw part off), snout 0.20 -> 0.215 tapering to an opossum-like muzzle, cheeks
  widened, smaller darker nose pad, canines moved to the muzzle front, fuzz 0.005 -> 0.003,
  tail radius 0.42 -> 0.34; detail skin -> fur. Tris 15660 -> 14124.
  Still loose: the head is ~0.2 of head-body (skeleton ~0.25-0.3); built on nh_cre_dino (a
  reptile builder) - a proper mammal rebuild would help. Unverified in-game.
