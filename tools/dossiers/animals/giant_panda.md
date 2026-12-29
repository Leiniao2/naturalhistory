# Ailuropoda melanoleuca — giant panda

1. **Identity**: giant panda, a bear (Ursidae, subfamily Ailuropodinae) of the mountain bamboo forests of Sichuan, Shaanxi and Gansu. Closest look-alikes: the other bears; it is not related to the red panda.
2. **Age**: Ailuropoda dates from the Pliocene-Pleistocene (A. microta ~2 Ma); the living species from the Middle Pleistocene. firstAge Quaternary is right.
3. **Size** (Wikipedia; Smithsonian NZP): head-body 1.2-1.9 m, tail 10-15 cm, shoulder height 60-90 cm on all fours, mass 70-125 kg (males ~10-20 % heavier). sizeCm in species.json is consistent with an adult (unchanged).
4. **Sexes**: alike apart from size; modelled as an adult.
5. **Body plan** (Commons refs 03-07):
   - stocky bear build, length : shoulder height about 1.8 : 1; back nearly level, rump about as high as the shoulders; short legs, plantigrade, 5 clawed toes (plus the "pseudo-thumb" sesamoid).
   - head very large and round (broad zygomatic arches and jaw muscles for bamboo), about 0.55-0.6 of shoulder height across; a short but distinct white muzzle with a large black nose; small dark eyes inside large slanting teardrop black patches that droop outward and down; round black ears set high on the sides of the head.
   - tail short, white, hidden in the fur.
6. **Surface**: thick woolly fur, longer on the cheeks and belly; geometry-level fur clumps plus a fur normal map.
7. **Colour** (known): white to cream head, neck, back behind the shoulders, belly and rump; black ears, eye patches, legs and a band over the shoulders that joins the forelegs; ears fully black.
8. **Movement**: slow ambling walk; sits upright to feed. mapStyle Ground fits.
9. **Ecology**: herbivore (99 % bamboo), solitary.
10. **References** (Wikimedia Commons, scratch refs):
    - Panda_géant_tête_(Ailuropoda_melanoleuca)_1.jpg: side-profile head (best side face).
    - Panda_géant_(Ailuropoda_melanoleuca)_1.jpg: head-on face over a rock (front face).
    - Panda_géant_(Ailuropoda_melanoleuca)_3.jpg, _2.jpg: three-quarter body, saddle pattern.
    - Chengdu_pandas_d10.jpg: several animals sitting, from the side and front.
    - No top view found; the back pattern is inferred from the side and three-quarter photos (white back, black shoulder band).
11. **Data problems**: none found.

## Model rounds (2026-12-17)
- **r1** (17,956 tris): held a bamboo stalk (a prop: models are animal only) with the right paw raised and head turned 20°; head small (~0.5 of shoulder height); round small eye patches with goggle eyes and big glints; grey-brown inner ears. Face 1, anatomy 1.
- **r2**: bamboo removed, the right foreleg stands like the left, head turn 6°; head scaled ×1.12; eye patches larger slanting teardrops (radii ×1.12, droop 0.35→0.55, slant 22°→32°); eyes 0.021→0.018 and glints 0.0065→0.004; ears ×1.1 and black inside.
- **r3** (17,516 tris): muzzle lengthened (centre 0.17→0.19, length 0.115→0.13) and the nose and mouth moved forward 0.03 so the side face has a short snout. Passes; unverified in-game.

## Face re-audit (2026-12-28)
- **Refs**:
  - Commons "Panda géant tête (1)" (side face) and "Panda géant (1)" (head-on face);
  - iNaturalist research-grade camera-trap photos (scratch inat_panda), with obs 193220792 the best three-quarter body.
- **r0 problems**:
  - The eye patches were wide horizontal goggles, about 0.3 of the face wide each, with a narrow white bridge.
  - The eyes were big glossy beads (r 0.018) with large glints.
  - A sculpted black philtrum and a cartoon smile.
  - The nose sat on top of a short muzzle.
- **Photos**: the patches are upright ovals ~0.22 of the face wide and ~0.3 tall, tilted top-in / bottom-out. The eyes are small and lost in the patch, and the mouth is a faint short line hidden in the fur.
- **Fixes**:
  - patches now radii (0.054, 0.072, 0.098) at x ±0.10, tilted ~34 deg;
  - eyes r 0.012 with a tiny glint;
  - the philtrum was removed, and the mouth is shorter and shallower (paint band 0.0105 → 0.006, groove depth 0.008 → 0.005);
  - muzzle 0.13 → 0.15 long and moved forward 0.025;
  - the nose is smaller (0.046 × 0.030 × 0.027) and sits on the muzzle tip, with flush nostrils.
- Tris 17,516 → 17,418. Unverified in-game.
