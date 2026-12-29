# Papio anubis — olive baboon

1. **Identity**: olive (Anubis) baboon, an Old World monkey (Cercopithecidae, Papionini) of the African savanna belt. Look-alikes: the other Papio baboons, mandrills and geladas.
2. **Age**: Papio from the Pliocene (~2-3 Ma, e.g. P. izodi); P. anubis Pleistocene to Recent. firstAge Quaternary is right.
3. **Size** (Wikipedia; ADW): males head-body ~70 cm, tail 40-60 cm, 22-37 kg; females ~60 cm, 14-15 kg. sizeCm 80 fits an adult male.
4. **Sexes**: males nearly twice as heavy, with a long shoulder mane and large canines. Modelled: adult male.
5. **Body plan** (Commons photos 04 side standing, 03/06 front faces):
   - quadrupedal, digitigrade hands and plantigrade-ish feet; forelimbs about as long as hindlimbs, shoulders higher than the hips.
   - head: small rounded braincase, heavy brow; close-set, forward-facing amber-brown eyes; a long, deep, dog-like muzzle (~0.55 of head length) that continues from the brow and slopes down ~35-40° in the usual carriage; flat sides with maxillary ridges; nose flush at the blunt tip; mouth line low on the sides; small ears in the fur.
   - tail held up at the base then "broken" and hanging.
6. **Surface**: long grizzled fur, a mane on the shoulders; bare dark face, hands, feet; ischial callosities.
7. **Colour** (known): olive-grey to olive-brown grizzled with black and yellow banded hairs; face, hands and feet charcoal-grey; eyes amber-brown.
8. **Movement**: quadrupedal walk and gallop; troops of 15-150. mapStyle Ground fits.
9. **Ecology**: omnivore of savanna, woodland and hills.
10. **References** (Commons, scratch refs): 04 male standing side on a wall (side), 03 adult grooming face-on (front face), 06 female with infant face-on, 08 juvenile drinking (top-ish), 01 female with infant (three-quarter). No pure top view; inferred.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (4,302 tris): unfused primitives; a thin horizontal tube snout from below a small head with a ball nose; eyes tiny on a ledge; 9-sided limbs. Face 0, refinement 0.
- **r2**: rebuilt the head (braincase, dark face plate, brow, deep tapered muzzle with maxillary ridges, jaw) and fused the whole body (voxel 0.0075, 14k tris).
- **r3**: muzzle starts at the brow and slopes down 36° (was a box hanging below), length 0.30→0.27, flush nose, smaller cheek fur.
- **r4** (14,720 tris): bigger amber eyes, a slim dark-skinned brow. Front face now reads as a baboon (face 1-2). Remaining: legs a little short and crouched vs. photo 04, muzzle still a bit boxy in profile, fur lumpy. Unverified in-game.
- **Female form (2026-12-17, "every form" rule)**: the sexes differ strongly. Females weigh about 14 kg against about 24 kg for males, have no shoulder mane, a shorter muzzle and small canines. References are Commons photos: a female carrying a juvenile (side three-quarter), a grooming pair at Lake Nakuru, a mother and young sitting (front), and skulls showing the shorter female muzzle.
  - Added `--female` to olive_baboon.py, exporting OliveBaboonFemale: scale 0.80, MUZZLE_LEN 0.27 → 0.20, and no mane. A plain shoulder-and-nape blend replaces the mane so the neck has no step.
  - 14,720 tris. Exported, and `femaleModel` was added in species.json.
  - Sexual swellings of females in oestrus are not modelled. Infants riding on the back are not modelled either, since they are not separate members.

## Re-audit 2026-12-28 (b20, 2 rounds)
- Refs: iNaturalist research-grade Papio anubis (obs 342926980 adult male head-on face close-up; obs 173197456 female
  walking side with infant; obs 91161703 standing front-quarter camera trap; group photos).
- Face (head-on photo): muzzle widened (half-width 0.056 -> 0.068, less taper to the nose 0.28 -> 0.16, deeper 0.062 ->
  0.068) with wider maxillary ridges and a broader nose pad; the flat brow slab replaced by an arch over each eye
  dipping at the glabella (radius 0.022 -> 0.016); eyes smaller (0.019 -> 0.014 wide) and darker amber-brown, sunk
  under the brow, so they no longer read as goggles; bare face plate wider. Head carried a little higher (HZ 0.64 ->
  0.67) as in the walking photos; fur a touch browner. Female shares the face changes. 14720 tris unchanged.
- Left: face still a loose match (score 1): no hollowed cheeks under the ridges or ruff of cheek fur; body slightly
  plump vs the lean walking female. Unverified in-game.
