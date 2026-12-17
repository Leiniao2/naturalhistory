# Miacis parvivorus (Miacis)

1. **Identity**: Miacis parvivorus Cope 1872, Miacidae (stem Carnivoraformes). Small arboreal predator; living look-alike: genet / pine marten.
2. **Age**: early-middle Eocene ~50.0-46.2 Ma (Wikipedia), Bridger Fm, North America. Game Paleogene OK.
3. **Size**: "similar in size to a stoat (~30 cm, tail not included), 1-7 kg" (Wikipedia). Game sizeCm 30 (description says plus tail) OK.
4. **Sexes**: unknown; generic adult.
5. **Body plan**: long low body, short limbs, five clawed toes (retractile-ish, sharp), reversible hind feet for head-first descent, long tail ~ body length, skull with moderate pointed muzzle (genet-like, carnassials), forward-facing eyes (binocular), small rounded ears. r0: tube snout 0.85 head units (anteater-like), thick sausage tail dragging on the ground; r2: carnivore wedge muzzle 0.46 head units, bushy tapering tail held level (0.72 = ~1.1x trunk).
- Face landmarks (genet Genetta genetta as the living face analogue, Commons photos; miacid skull): big dark forward-set eyes (~1/6 head length) under a soft brow, long narrow pointed muzzle with black nose leather and side nostrils, long gape, large broad-based pointed ears set high, pale patches under the eye and on the whisker pads, dark forehead stripe, long pale whiskers (pattern inferred from genets).
6. **Surface**: short fur, bushier tail; normal map.
7. **Colour**: unknown; grey-brown, pale throat (inferred, genet/marten).
8. **Posture/movement**: scansorial; walk/trot on ground, climbs. mapStyle Ground, mapLegs 2. Measured from exported FBX: mapHip 0.38 -> 0.42 (belly line, same method as hyaenodon), added mapLegFront 0.17, mapLegRear 0.54 (long tail).
9. **Ecology**: small vertebrates and invertebrates in forest.
10. **References**:
   - https://en.wikipedia.org/wiki/Miacis (size, age, climbing feet; Miacis_cropped.png restoration, side; Miacis_parvivorus_Cope.jpg skull, lateral).
   - Heinrich & Rose 1997, J. Paleontology (postcrania of Miacis, scansorial) via Wikipedia.
   - Commons refs.sh returned 0 images (HTTP 429). No top or front view found; inferred from genets.
11. **Data problems**: mapHip/mapLeg fields set (above). None else.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes with lids/brow (eye 0.1), black nose pad + side nostrils, long lip line, cheeks, larger cupped pointed ears (0.34), genet face pattern + whiskers (nh_face_post). Face 1 -> 2. Tris 11.3k -> 14.2k.
