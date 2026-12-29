# Pteronura brasiliensis — giant otter

1. **Identity**: giant otter, the longest mustelid (Lutrinae), of the Amazon, Orinoco and Pantanal river systems. Look-alikes: the smaller Neotropical otter (Lontra longicaudis).
2. **Age**: Pteronura known from the Pleistocene of South America (the genus has Miocene relatives); firstAge Quaternary is right.
3. **Size** (Wikipedia; ADW): total length 1.5-1.8 m (tail ~0.65 m), males 26-32 kg, females 22-26 kg. sizeCm 170 is right (total length).
4. **Sexes**: males a little larger; alike otherwise. Modelled: adult.
5. **Body plan** (Commons 06 side on grass, 07 sitting on a rock three-quarter, 03 face-on in water, 01/04 head):
   - long sleek body, short stout legs, belly close to the ground on land; length : shoulder height about 5 : 1 (with tail).
   - head broad and flattened, blunt muzzle with a large dark nose pad, small eyes high on the head, small round ears; thick neck.
   - large webbed feet with claws; tail long, thick-based and dorso-ventrally flattened with lateral flanges (hence "flat-tailed otter").
6. **Surface**: short, dense, velvety fur that looks sleek and wet; no geometry-level fur.
7. **Colour** (known): dark chocolate-brown, often looking grey-black when wet; a cream to buff throat patch, unique to each animal and irregular.
8. **Movement**: swims by undulating body and tail; bounding walk on land; family groups of 3-10. mapStyle Ground (semi-aquatic) left as is.
9. **Ecology**: piscivore of slow rivers and oxbow lakes.
10. **References** (Commons, scratch refs): 06 Giantotter.jpg side on land (best side); 03 head-on in water (front face, throat patch); 07 Pteronura_brasiliensis.jpg sitting three-quarter; 01, 04, 08 head three-quarter/side while eating; 02 resting from above-ish. No top view; inferred from 02 and the side.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (16,808 tris): body plan, head and throat patch match the photos; rendered with the "fur" normal detail the coat showed vertical ribbing.
- **r2**: rendered with the model's own quality.json detail (skin), as exported: the coat reads sleek like the photos. No geometry change needed. Passes (proportion 2, silhouette 2, anatomy 2, face 2, colour 2). Unverified in-game.

## Re-audit 2026-12-28 (model-iterate, 2 rounds)
- Refs: 16 iNaturalist research-grade *Pteronura brasiliensis* photos (obs 330767961 side on a sandbank; 28811670
  head-on face with throat pattern; 1581482 resting on a log, side; 333467336 face 3/4; others eating in water).
- Old: the cream patch wrapped the whole upper lip and muzzle front like a pale mask, a clean uniform bib; small
  bead eyes on top of the skull; narrow nose pad; domed narrow head.
- New: muzzle and upper lip stay dark, cream starts at the chin; the throat patch is ragged with dark blotches (each
  animal's pattern unique, photos); eyes larger (r 0.011->0.0135) and moved down/out onto the upper side of the head;
  bigger nose pad (0.024x0.015 -> 0.029x0.018); skull and muzzle broader and flatter (skull half-width
  0.103->0.112, muzzle 0.060->0.067).
- Helpers imported by puijila_darwini.py (oriented, Surface) unchanged.
- LOD0 16808 -> 16776 tris. Unverified in-game.
