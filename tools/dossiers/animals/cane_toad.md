# Rhinella marina — cane toad

1. **Identity**: cane toad (Bufonidae), native from southern Texas to the Amazon and invasive in Australia and elsewhere. Look-alikes: Rhinella horribilis, split for the populations west of the Andes and in Central America. It has huge triangular parotoid glands and bony ridges over the eyes.
2. **Age**: Rhinella from the Miocene; the species is Pleistocene to Recent. firstAge Quaternary fits.
3. **Size** (Wikipedia, AmphibiaWeb): snout-vent 10-15 cm, up to 24 cm, about 1.3 kg. sizeCm 15 is right.
4. **Sexes and stages**:
   - Males are smaller and more warty, and yellowish in the breeding season. They share the same body plan, so this is not a strongly different form.
   - **Tadpoles differ strongly**: small (about 1-2.5 cm in all), jet black, an oval body with eyes on top, and a short tail with low fins, in schools.
   - Added as a form (below). Toadlets are tiny copies of the adults.
5. **Body plan** (refs 04 three-quarter, 01 side, 02 three-quarter from above):
   - a squat, broad body sitting up on short front legs;
   - a broad head with a rounded snout;
   - big bulging golden eyes with horizontal pupils and bony crests above them;
   - huge triangular parotoid glands behind the eyes;
   - thick folded hind legs;
   - warty back.
6. **Surface**: dry, warty skin with dark-tipped warts. The parotoids are pitted with pores.
7. **Colour** (known): olive, tan or red-brown to dark grey above, often fairly even with a few darker spots. Cream belly with speckles. Golden iris.
8. **Movement**: short hops and walks; nocturnal. mapStyle Ground fits.
9. **Ecology**: eats almost anything small. Parotoid bufotoxins kill predators. It breeds in still water.
10. **References** (Commons, scratch refs):
    - 04: three-quarter, best;
    - 01: side;
    - 02: from above, three-quarter;
    - 03: in grass;
    - 05-08: other views.
    - Tadpoles: refs_tad/01 "Rhinella marina tadpoles feed on Fontinalis" (a school from above).
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (9,608 tris): the adult stood high and was smooth, with big contrasty chocolate blotches. The eyes were flat bright-yellow discs because the socket (EYE_R × 1.15) swallowed the eyeball.
- **r2-r3** (9,632 tris):
  - blotches lighter and weaker (0.9 → 0.45);
  - torso and rump lowered by 0.01;
  - EYE_R 0.021 → 0.024, socket × 0.95 so the eye bulges;
  - bigger pupil;
  - warts 0.014 → 0.02;
  - iris to a linear golden-brown (0.42,0.28,0.07); the old 0.85 read cartoon yellow.
- **Tadpole form**: `--tadpole` exports CaneToadTadpole (596 tris) at true size beside the adult, 1 cm = 0.03 units: about 2.5 cm in all, a jet-black oval body, eyes on top, a tail muscle with low dusky fins. Added as a species.json form: share 0.3, label "tadpole", mapHip 0.01.
- Left: the adult still stands a little high on its front legs.
- Unverified in-game.
