# Agalychnis callidryas — red-eyed tree frog

1. **Identity**: red-eyed tree frog (Phyllomedusidae), in the lowland rainforests from southern Mexico to Colombia. Look-alikes: other Agalychnis species. This one has scarlet eyes, blue flanks with cream bars, and orange feet.
2. **Age**: Agalychnis lineage from the Neogene; the species is Pleistocene to Recent. firstAge Quaternary fits.
3. **Size** (AmphibiaWeb): males 5-6 cm and females 6-7.5 cm snout-vent. sizeCm 7 is right.
4. **Sexes and stages**:
   - Sexes alike apart from size, so not a strongly different form.
   - **Tadpoles differ strongly**. The eggs are laid on leaves over water and the tadpoles drop into the pond. They are large for tadpoles (up to about 4.5 cm), olive-tan, with big lateral eyes and a long tail with tall fins.
   - Added as a form. Recent metamorphs are tan with orange-red eyes; not added.
5. **Body plan** (refs 01 side on a leaf, 03 side clinging, 02 night three-quarter):
   - slender body with a narrow waist;
   - a short, rounded head;
   - huge bulging eyes at the sides of the head with vertical slit pupils;
   - long thin limbs with large adhesive toe pads.
6. **Surface**: smooth skin.
7. **Colour** (known):
   - leaf-green above, with a thin cream seam on the sides;
   - flanks blue with cream vertical bars;
   - blue thighs, orange hands and feet;
   - white belly;
   - scarlet iris and black pupil.
8. **Movement**: arboreal climber, nocturnal; sleeps pressed flat on leaves. mapHip 0.35 is fine.
9. **Ecology**: eats insects. Its eggs hatch early when vibrations signal a predator.
10. **References** (Commons, scratch refs):
    - 01: side, best;
    - 03: side, clinging;
    - 02: night;
    - 04: metamorph;
    - 05-08: other.
    - Tadpoles: refs_tad/01 and 03 (embryos in the egg mass, lateral) and 02 (recent metamorph).
    - No free-swimming tadpole photo was found; its shape and colour follow AmphibiaWeb's description.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (8,178 tris): body, limbs and colours match well. The eyes sat on top of the head like headphones (z 0.136), and the slit pupil was a thin grey line on the side.
- **r2-r3** (8,218 tris):
  - eyes moved to the sides and lower (x 0.066 → 0.074, z 0.136 → 0.124), EYE_R 0.034 → 0.032;
  - they now look outward (0.85,-0.45,0.22);
  - pupil 0.0065 × 0.02, sunk into the eye.
  - The pupil still catches a grey reflection in the renders.
- **Tadpole form**: `--tadpole` exports RedEyedTreeFrogTadpole (676 tris) at true size: 1 cm = 0.05 units, about 4.5 cm in all. It is olive-tan with a pale belly, big dark lateral eyes, and a long tail with tall fins. Added as a species.json form: share 0.3, label "tadpole", mapHip 0.01.
- Unverified in-game.
