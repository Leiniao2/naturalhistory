# Chelonia mydas — green sea turtle

1. **Identity**: green sea turtle (Cheloniidae), in tropical and subtropical seas worldwide. Look-alikes:
   - the hawksbill, which has overlapping scutes and a hooked beak;
   - the loggerhead, which has a big head and a reddish shell.
   The green turtle has a single pair of prefrontal scales and four costal scutes per side.
2. **Age**: Chelonia from the Miocene/Pliocene; the species is Pleistocene to Recent. firstAge Quaternary fits.
3. **Size** (NOAA, Wikipedia): carapace 80-120 cm, 70-190 kg. sizeCm fits.
4. **Sexes and stages**:
   - Adult males have a much longer tail and a curved fore-flipper claw, a moderate difference.
   - Hatchlings are 5 cm, dark above and white below, and live in the open ocean, so they are not seen in adult groups.
   - No extra forms.
5. **Body plan** (refs 04 top, 03 three-quarter, 01 side underwater):
   - a flattened, heart-shaped to oval carapace; height about 0.2 of the length;
   - long paddle fore-flippers, about 0.6 of the carapace, each with one claw;
   - short rounded hind flippers;
   - a small, short-snouted head with a serrated jaw edge;
   - the head cannot be retracted.
6. **Surface**: smooth, non-overlapping scutes (5 vertebral, 4 pairs of costals). The head and flippers have polygonal scales with pale edges.
7. **Colour** (known):
   - carapace olive-brown with amber radiating streaks;
   - plastron pale yellow;
   - skin brown with yellowish scale edges.
   - "Green" refers to its fat.
8. **Movement**: underwater flight with the fore-flippers; basks on beaches in Hawaii. mapStyle fits.
9. **Ecology**: adults graze seagrass and algae.
10. **References** (Commons, scratch refs):
    - 04: from above, best;
    - 03: three-quarter;
    - 01: side under the surface;
    - 02: albino head front;
    - 05 and 07: swimming three-quarter;
    - 06: basking on a beach;
    - 08: front.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (22,246 tris): carapace, flippers, head shape and proportions match. The scute seams were wide bright bars (SEAM 0.78,0.70,0.46 at groove × 0.9), reading as a grid, and the head and flipper scale edges were near-white, so the skin looked blotchy.
- **r2** (22,246 tris):
  - seams thin and muted: SEAM (0.66,0.57,0.36), smoothstep(0.45,1,groove) × 0.75;
  - scale edges yellowish: SKIN_EDGE (0.72,0.62,0.40).
  - Paint only; the geometry is unchanged.
- Unverified in-game.
