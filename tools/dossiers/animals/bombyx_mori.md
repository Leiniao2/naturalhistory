# Bombyx mori — domestic silkmoth

1. **Identity**: Bombycidae (Lepidoptera); fully domesticated from Bombyx mandarina in China. No wild populations.
2. **Age**: domesticated ~5,000 years ago; game Quaternary: fine.
3. **Size**: moth body 2-2.5 cm, wingspan 4-5 cm (about 2x the body); final-instar caterpillar 6-7.5 cm. Game sizeCm 2.5: fine.
4. **Sexes and stages**: female heavier with a swollen abdomen, male smaller with bigger antennae (difference moderate, not modelled separately). **Caterpillar** (Silkworm, share 0.3, mapHip 0.01) modelled; pupa in the cocoon not seen.
5. **Body plan**:
   - moth (Commons "Pairedmoths.jpg" top-oblique, "Bombyx mori Naturhistorisches Museum Braunschweig" spread top view): plump furry body carried low on short furry legs; forewing with a hooked (falcate) apex and slanting outer margin, faint brown cross lines; hindwing rounded with a scalloped margin; wings held half spread; dark bipectinate antennae;
   - caterpillar (Commons "Silkworm (Bombyx mori).png" drawing, "Bombyx mori caterpillar tagged2", "Bombix mor larva", "Bombyx mori 4520/4521" photos): L/W about 8, creamy white, thoracic segments 2-3 swollen behind a small retractile head, crescent marks on abdominal segments 2 and 5, spiracle dots, caudal horn on abdominal 8, prolegs on abdominal 3-6 and the anal segment.
6. **Surface**: moth fur as mottled shading and normal map; caterpillar smooth with fine wrinkles.
7. **Colour**: moth creamy white with pale brown lines (known); caterpillar cream to pale grey; the striped "zebra" strain in two photos is a mutant and was not followed.
8. **Movement**: the moth cannot fly, walks and flutters (mapStyle Ground, mapLegs 3).
9. **Ecology**: mulberry leaves only.
11. **Data problems**: mapHip 0.11 -> 0.08 for the lower-slung new moth.

## Model rounds (2026-12-17)
- **r1** (3668 tris): wings crude six-sided plates raised in a butterfly V (lift 28), span/body 1.0 (real ~2); long spidery legs holding the body high.
- **r2**: new forewing chord (hooked apex, slanting margin) and scalloped hindwing at 18x8 / 14x7 resolution, span 0.40 -> 0.56 (span/body ~1.6 in the spread pose), lift 12; short, thick legs, body lower. 4948 tris.
- **caterpillar r1-r2**: larva() with crescents (new opt-in), horn, prolegs; softer grooves, smaller pale head. 7922 tris.
- Verdict improved: the falcate hook still reads weakly from above. Unverified in-game.
