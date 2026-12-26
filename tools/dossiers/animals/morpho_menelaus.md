# Morpho menelaus — blue morpho (Menelaus blue morpho)

1. **Identity**: *Morpho menelaus* (Linnaeus, 1758); Nymphalidae (Morphinae), game group Butterfly (exact). Central and South American rainforest.
2. **Age**: no fossil record of the genus; game Quaternary OK.
3. **Size**: wingspan about 12 cm (Wikipedia), 12-15 cm in other sources and the game description's 13-15 cm. The model is spread-winged, so sizeCm is the wingspan: **sizeCm 7 → 13** (fixed). (mapScale 1.3 left as is; it may have been compensating for the old size.)
4. **Sexes / stages**: male upperside brilliant iridescent blue with narrow black edges; **female** more camouflaged above: the blue cut back by broad black borders with white spots and orange marginal dots (modelled `MorphoMenelausFemale`, femaleModel). **Caterpillar** red-brown with bright yellow-green dorsal patches, covered in irritant bristles, social (Wikipedia); final instar ~7-8 cm. Modelled form `MorphoMenelausCaterpillar` (share 0.3, grounded, mapHip 0.01, 0.70 units against a ~1.22-unit span).
5. **Body plan**: large broad forewings, rounded scalloped hindwings, dark hairy body, long clubbed antennae.
7. **Colour** (known): upperside as 4; underside brown with rows of eye-spots and cream streaks.
8. **Posture**: slow bobbing flight, flashing blue and brown. Game Swarm OK.
10. **References**: Wikipedia "Morpho menelaus" (span, sexes, caterpillar); known pinned-specimen top views (male, female) and caterpillar photos. Commons fetch rate-limited this session.
11. **Data problems**: sizeCm 7 → 13 (fixed).

## Model log
- r0 (male kept): layered wing slabs, blue fields with black edges and white apex dots, brown eye-spotted undersides. 5.4k tris.
- r1: `--female` (broad black borders, white and orange spots; 6.4k tris) and `--larva` caterpillar (red-brown, lime dorsal patches, reddish bristles, prolegs; 7.2k tris).
