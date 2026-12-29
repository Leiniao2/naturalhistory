# Gorilla gorilla - western gorilla

1. **Identity**: western gorilla (Hominidae: Gorillini), western lowland (G. g. gorilla) and Cross River gorillas of west-central Africa. Largest living primate; knuckle-walking forest herbivore. Look-alike: eastern gorilla (G. beringei).
2. **Age**: Gorilla lineage ~10-8 Ma (Chororapithecus disputed); the species is Pleistocene-Recent. firstAge Quaternary fits.
3. **Size** (Wikipedia, ADW, Smithsonian NZP): males stand 1.4-1.8 m upright, 140-180 kg wild (to 270 kg captive); females 1.2-1.5 m, 70-90 kg. Knuckle-walking male: shoulder height ~1.2-1.3 m, head-to-rump ~1.4-1.6 m. sizeCm 120 (a mid value between the sexes) kept.
4. **Sexes and stages**: strongly dimorphic. Adult male (silverback): about twice the female mass, silver-grey saddle from behind the shoulders over the back, rump and thighs, a tall sagittal crest and fat pad giving a peaked crown, big canines, bare chest. Female: smaller, no saddle, low or no crest, brown-black. **Both modelled**: main model = silverback (Gorilla), femaleModel = GorillaFemale (0.8 linear scale, no saddle, low crest, smaller jaw). Infants ride on the mother: not a separate form.
5. **Body plan** (photos refs_gorilla 01-08 (mountain gorilla faces), DPLA western lowland walking photos; Smithsonian/Wikipedia skeleton):
   - knuckle-walking: arms long and nearly vertical, shoulders higher than the rump; back slopes down from the withers; height/length ~0.75-0.85 (model 0.82);
   - barrel chest, pot belly, massive trapezius rising to the back of the head (head sits low between the shoulders, no visible neck);
   - head height / shoulder height ~0.25-0.28 (model ~0.26);
   - legs short, bent, flat plantigrade feet with a divergent big toe;
   - hands: weight on the backs of the middle phalanges, thumb short.
   - **Face**: heavy continuous brow torus over deep-set, forward-facing small brown eyes; a raised nasal ridge running down to a broad nose with big flared nostrils and a rim (the "nose print"); short upper lip, wide mouth, deep jaw; small ears close to the head at eye level; the crest makes the crown peaked from the front and side.
6. **Surface**: dense coarse hair, longer on the forearms and crown; bare black face, ears, chest (males), palms and soles. Shag in the geometry, fine hair in the normal map (detail fur).
7. **Colour** (known): black to brown-grey coat; western lowland gorillas often have an auburn crown; silverback saddle silver-grey; skin black; iris brown.
8. **Movement**: quadrupedal knuckle-walking, slow; climbs less than chimps; groups of a silverback, females and young. mapStyle Ground fits; colonySize 3 fits.
9. **Ecology**: herbivore (leaves, stems, pith, fruit), rainforest and swamp forest.
10. **References**: scratch refs_gorilla (Commons mountain gorilla close-ups: 02 front face, 08 front face, 07 eyes, 01 three-quarter); refs_gorilla_side (DPLA western lowland silverback walking, side/rear, low quality); Wikipedia "Western gorilla", ADW Gorilla gorilla. No clean lateral knuckle-walking photo downloaded (Commons rate limits): side proportions from memory of standard references and the skeleton; noted.
11. **Data problems**: none. Added femaleModel GorillaFemale.

## Model rounds (2026-12-28)
- r0 (old, 11,406 tris): the chimpanzee body (nh_ape_variants) scaled; small tube head with a cartoon smile, disc eyes, no nose; face 0.
- r1-r3: new great-ape builder in gorilla_gorilla.py (fused body + metaball head in real head units); head scale 0.8->1.1, head raised to shoulder level, arms in, hands x1.25.
- r4-r8: nostrils carved as negative metaballs (bigger flared alae), eyes seated in sockets, feet joined to the shins, voxel 0.0095->0.014 so the decimation leaves no facets; trunk as a chain of round sections (no box).
- r9-r10: silver saddle 0.40 grey, eye sink -0.15. Final ~18.3k tris (male, hero budget), female ~15.8k.
- Unverified in-game.
