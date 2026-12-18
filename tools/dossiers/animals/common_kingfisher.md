# Alcedo atthis — common kingfisher

1. **Identity**: river kingfisher (Coraciiformes: Alcedinidae), a small plunge-diving fish-eater of Eurasia and North Africa.
2. **Age**: living; Alcedo known from the Pleistocene. Game firstAge Quaternary fits.
3. **Size**: length 16-17 cm (bill ~4 cm), wingspan 25 cm, mass 34-46 g (Wikipedia "Common kingfisher"). sizeCm 16 fits.
4. **Sexes**: alike; the female has an orange-red base to the lower mandible (photos 01-04 are females). Modelled: male (all-black bill).
5. **Body plan** (photos 01, 02, 04 side/three-quarter; 08 flight side):
   - Perches upright, body axis ~40° from vertical; big head about as wide as the body, almost no neck.
   - Long straight dagger bill ~0.25 of total length, ~1.3x the head length.
   - Short rounded wings folded to near the tail; very short tail; tiny red feet, the tarsus nearly hidden.
   - Eyes mid-side of the head, just above the gape line.
   - Flight: fast and direct, body level, short whirring wings (span ~1.5x length).
6. **Surface**: smooth plumage, crown and covert spots are colour only.
7. **Colour** (known): blue-green crown and wings with pale turquoise spots, bright turquoise back stripe, orange underparts and cheek/loral patch, white throat and neck-side patch, dark-blue tail, red feet, black bill.
8. **Movement**: perches and plunge-dives; whirring direct flight. mapStyle Soar with flightModel CommonKingfisherFlight, colonySize 2: fine.
9. **Ecology**: small fish and aquatic insects; nests in burrows in banks.
10. **References** (Commons, 2026-12-17): 01 Common_Kingfisher_Alcedo_atthis.jpg (three-quarter rear/side), 02 female_with_dragonfly (side), 04 female (front three-quarter), 08 Common_kingfisher_in_flight.jpg (flight side). No top view; inferred from the flight photo and the body plan.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (3.3k tris): "snowman" of two separate balls (head sphere on a body sphere), 6-sided cone bill, blob wings; flight model the same balls. Silhouette 0, refinement 0.
- **r2**: fused upright body + big head (one shell, voxel 0.006), 14-sided dagger bill, tapered folded-wing blades reaching the tail, short tail, gripping feet; flight model fused level body + head.
- **r3-r5**: body lowered (legs nearly hidden), fuller breast, finer remesh, softened head/body colour blend. Lead review: still a cartoon (ball head, blocky body, flat colours, face mask without the white neck patch, bill thin at the base).
- **r6**: body tube continued into the head (no waist, head merges into body), laterally slimmer body (24 sides, x 0.88), head 4 subdivisions; colour made position-based (the normal-based breast colour had banded along the facets and read blocky) with fine grain; bill deeper at the base.
- **r7-r8**: face pattern after photos 01/04: narrow orange band from bill base through the eye to the ear coverts, blue moustache, white chin and throat continuing onto the upper breast, white neck patch behind the ear coverts drawn over the head/body blend; bill base depth 0.068 -> 0.057, tapering concave to a dagger point; teal-blue (not royal blue).
- **r9-r10**: folded wings broader and flush with the flanks, denser turquoise covert spots and pale primary edges; body axis tilted further forward (~45°), breast pushed forward, wingtips and tail further back. Now reads as a kingfisher from side, quarter, front and top. LOD0 13.0k (flight 11.1k) tris. Remaining: crown a little smooth (spots, not barring), flight model's head still simpler. Unverified in-game.
- **r11-r13** (user feedback: no ball head): the head is now a lofted wedge (`wedge_head`: 8 elliptical stations from the nape to the bill base), with a flat crown whose forehead line runs straight on into the culmen (z = 0.064 - 0.316·(-0.02 - y)). It is fused with the body (no neck waist). The bill is a second loft on the same culmen line (`wedge_bill`, keeled top), deeper than wide at the base (0.078 deep x 0.038 wide) and narrower than the face. The flight model uses the same head and bill. Checked side, front and top against photos 01/02/04/07. LOD0 13.1k (flight 11.2k) tris. Remaining: crown spots read as patches rather than fine barring; the flight wings are plain paddles. Unverified in-game.
