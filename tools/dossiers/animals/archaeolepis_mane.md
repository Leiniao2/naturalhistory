# Archaeolepis mane (archaeolepis_mane)

Model not yet through the model-iterate loop; this file holds data notes only.

## Classification note (2026-12-13)
- Group "Butterfly" -> "Moth" (earliest lepidopteran, not a butterfly). Prey lists of contemporaneous predators that took it under the old group were given the new token (prey_tool apply).

## Dossier (model-iterate, 2026-12-14)
1. **Identity**: Archaeolepis mane Whalley 1985; Lepidoptera (oldest known). Living look-alike: Micropterigidae (Micropteryx calthella), jawed moths.
2. **Age**: Charmouth Mudstone Fm., Black Ven, Charmouth, Dorset; Early Jurassic (Sinemurian), ~190 Ma (Wikipedia). Game Jurassic-Jurassic OK.
3. **Size**: one forewing just over 5 mm long, 2 mm wide (Wikipedia) -> wingspan ~11 mm. Game sizeCm 1 = wingspan (spread-wing moth rule): OK.
4. **Sexes**: unknown.
5. **Body plan**: only the wing is known: broad-lanceolate, chord/length 0.4, fully scaled, homoneurous venation. Body inferred from Micropteryx: small hairy-topped head, mandibles, long maxillary palps, thread antennae ~0.6 forewing, slim abdomen shorter than the hindwing.
6. **Surface**: scale cover hides the veins (no vein ribbons); fringe as a pale trailing band.
7. **Colour**: unknown (fossil); inferred from Micropteryx: bronze-gold with violet base and soft violet cross-bands.
8. **Posture/movement**: flier, Swarm, wingBeat 4. OK.
9. **Ecology**: probably pollen/spore feeder with jaws (inferred from micropterigids).
10. **References**: Wikipedia "Archaeolepis" (measurements; File:Archaeolepis_wing_venation.jpg not fetched); Commons Micropteryx calthella x3 (S. Rae, live, dorsal/side/oblique) and British Entomology vol. 6 plate 751 (Curtis, dorsal). No fossil photo viewed; no body known.
11. **Data problems**: none (group already fixed to Moth on 2026-12-13).

## Model log
- r0: slab wings with hard triangular gold/violet facets, thorn-like fringe spikes, narrow banana-shaped wings (chord/length 0.27), fat abdomen projecting far beyond the wings.
- r1: rebuilt wings with ik.wing (chord/length 0.4 after the fossil) but a lacewing-like vein net, 30k tris.
- r2 (final): scaled wings with no veins, smooth bronze-gold/violet pattern and pale fringe band; slim abdomen shorter than the hindwing; mandibles, palps, head tuft, smaller set-in eyes. Tris 7500 -> 7548.
