# Asteroxylon mackiei, plant id `asteroxylon`

## 1 Identity
- Asteroxylon mackiei Kidston & Lang 1920; early lycopsid (Drepanophycales/Asteroxylaceae), Rhynie chert, Scotland. Look-alike: Huperzia / Lycopodium (firmosses).
- Sources: en.wikipedia.org/wiki/Asteroxylon; Hetherington, Bridson & Dolan 2021, eLife/Current Biology 3D reconstruction (rooting axes, leaf-bearing shoots).

## 2 Age
- Rhynie chert, Pragian, Early Devonian (~407 Ma). Game Dev-Dev: fine.

## 3 Size
- Upright shoots to ~40 cm (Wikipedia; some estimates 50 cm), axes ~1 cm wide without leaves; leaves (enations) 2-5 mm, narrow, stiff,
  densely spiral. Brush width with leaves ~1.5-2 cm = 1/20-1/14 of height. Game size 1.3 (Clubmoss).

## 4 Sexes / stages
- Homosporous sporophyte; kidney-shaped sporangia on short stalks among leaves in fertile zones. Gametophyte unknown (Lyonophyton is a different plant).

## 5 Body plan
- Leafy creeping axes on the ground give rise to upright shoots that fork (dichotomous/anisotomous) a few times; tips circinate (inrolled);
  every aerial axis densely clothed in small leaves so it reads as a green bottle-brush (reconstruction 04). Rooting axes below ground (not drawn).

## 6 Surface
- Leaves too small for individual geometry at map size; a leaf sleeve plus protruding leaf tips carries the brush.

## 7 Colour
- Inferred (reconstruction): fresh yellow-green; sporangia ochre. Tint #88B858.

## 8 Posture
- Upright shoots from a creeping base, clumped.

## 9 Ecology
- Rhynie hot-spring wetland, sinter and peat. Terrains Mossland/Wetland: fine.

## 10 References ($S/w_ground/refs_asteroxylon, Wikimedia Commons)
- 04 Asteroxylon life restoration (3/4 side, creeping + upright shoots, circinate tips) - best whole-plant view.
- 01, 02 Asteroxylon compression fossils (leafy shoot side views: leaves dense, ~as long as the axis is wide).
- 03 Asteroxylon fossil slab, Elberfeld (many forking axes, top view of a slab).
- No top view of a living stand (extinct); inferred from the restoration.

## 11 Data problems
- None found.

## Model log (mi-g, 2026-12-17)
- r1 (w15 shape AddAsteroxylon): axes wiry (w = 0.042 H), a dark rod with sparse spines; colour darker than tint; tile 44376 tris (high).
  Scores: proportions 1 (too thin), silhouette 1, anatomy 2, colour 1.
- r2-r5: w 0.042H -> 0.062H; a 6-sided green leaf sleeve (0.62w) replaces the dark rod; 6 leaves per helical row (was 5), angled up (~42 deg),
  row spacing 1.1w; colour 80% toward the light tint; 2 creeping shoots usually (25% 3) instead of 2-3.
  Scores: proportions 2, silhouette 2, anatomy 2, colour 2, refinement 1 (leaf tips still read a little spiny up close).
  Tile 44376 -> 35128 tris; specimen x3 5354 -> 4698. Unverified in-game.
