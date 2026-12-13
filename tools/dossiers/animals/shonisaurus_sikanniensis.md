# Shonisaurus sikanniensis (Shastasaurus sikanniensis)

## 1. Identity
- Shonisaurus sikanniensis Nicholls & Manabe 2004; Shastasauridae, Ichthyosauria. Moved to
  Shastasaurus by Sander et al. 2011; later studies support both placements. A giant, very
  slender Triassic ichthyosaur. Look-alike: Shastasaurus, Shonisaurus popularis (deeper body).

## 2. Age
- Pardonet Formation, BC; middle Norian, Late Triassic (~215-210 Ma). Game Triassic: OK.

## 3. Size
- 21 m long, 81.5 t (Wikipedia). Ribcage <2 m deep with >7 m between the fore- and hindfins.
  Game sizeCm 2100: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Shonisaurus_scale_mmartyniuk.png silhouette of S. sikanniensis)
- Max depth ~0.11 of length, deepest just behind the forefins, tapering gently both ways.
- Short, toothless, tapering snout (shastasaurid; Shastasaurus "unusually short, toothless
  snout"); small skull.
- Fore- and hindfins long and narrow, nearly equal (shastasaurid).
- No dorsal fin known; tail with weak bend, small fluke, upper lobe less developed.
- Eye moderate (smaller than in Ophthalmosaurus/Temnodontosaurus).

## 6. Surface
- Smooth skin (ichthyosaur soft tissue from other genera). No geometry beyond fins.

## 7. Colour
- Unknown: dark slate back, pale belly, countershaded (kept; ichthyosaur melanosome studies
  suggest dark backs).

## 8. Posture and movement
- Slow cruising, mostly tail-driven with a weak tail bend. mapStyle Swim: OK.

## 9. Physiology and ecology
- Diet debated (suction feeding rejected for shastasaurids); probably soft-bodied prey.

## 10. References (viewpoint, source)
- https://commons.wikimedia.org/wiki/File:Shonisaurus_scale_mmartyniuk.png (side silhouette, M. Martyniuk; best side profile)
- https://commons.wikimedia.org/wiki/File:Shastasaurus_sikanniensis.png (three-quarter life restoration of
  this species, another artist: rounded spindle body, moderate tapering snout, long paddle flippers
  with rounded tips)
- https://commons.wikimedia.org/wiki/File:Shastasaurus_pacificus_restoration.jpg (three-quarter, N. Tamura:
  shastasaurid flippers long and narrow, crescent tail with the larger lower lobe)
- https://commons.wikimedia.org/wiki/File:Royal_Tyrell_Shonisaurus.jpg (the holotype in the field jacket,
  Royal Tyrrell Museum, dorsal-ish view: long trunk, ribs; little shape information)
- https://commons.wikimedia.org/wiki/File:Shonisaurus-LasVegas.jpg (S. popularis mount, side; deeper relative)
- https://commons.wikimedia.org/wiki/File:Ophthalmosaurus_BW.jpg, OphthalmosaurusIcenius-NaturalHistoryMuseum
  (other ichthyosaurs: rounded cross-section, foil flippers, crescent fluke)
- No true dorsal or front view of S. sikanniensis found: the top and front are inferred from the
  ribcage (round, under 2 m deep, Wikipedia) and from other ichthyosaurs (elliptical section,
  width ~0.9 x depth).
- https://en.wikipedia.org/wiki/Shonisaurus ; https://en.wikipedia.org/wiki/Shastasaurus

## 11. Data problems
- None in species.json. The old docstring's "very long, narrow rostrum" contradicted the
  shastasaurid short snout (fixed in the script).

## Model log
- 2026-12-12 (1st pass): parameters only. The user judged it worse than the original: body
  tube-like and fins thick square plates (the voxel remesh fattens fins thinner than ~2 voxels;
  fin_slab is a prism with vertical edges).
- 2026-12-12 (rework, "Not boxy" rule). Sleek-ichthyosaur recipe, reusable for S. popularis and
  other ichthyosaurs (all opt-in fields of nh_ichthyosaur.IchthyosaurSpec; defaults unchanged,
  Ichthyosaurus and Ophthalmosaurus verified vertex-identical):
  1. section_n=2.0: true elliptical cross-section (default 2.2 has shoulders).
  2. Spindle profile: deepest just behind the forefins (y_max -0.16), rear_k 0.56 so it tapers
     steadily to the stock; snout_r 0.044 / head_h 0.060 so the snout is a cone running into the
     head instead of a needle stuck on a ball. Depth/length ~0.15.
  3. foil_fins=True: flippers and both fluke lobes are separate lofted foils (foil_shell, NACA 00xx
     section, cosine spacing), not fused: elliptical planform with a bulge behind the root
     (fore_shape 0.22), rounded tip trailing back (fin_curve 0.5), thickness 18 % of chord at the
     root; fluke = two swept foil lobes with convex leading edges meeting in a notch (crescent),
     lower lobe longer (0.18 vs 0.11).
  4. Fore fin 0.36 x 0.075 chord, hind 0.30 x 0.066 (near-equal, shastasaurid); snout 0.24.
  Scores (side/front/top/quarter): size 2, silhouette 2 (front elliptical, top spindle, no flat
  panels), anatomy 2, posture 2, surface 1, colour 1, refinement 2. 23428 tris LOD0.
  Verified in-game (Temp/nh_species.request): side, quarter, top and head shots match the Blender
  renders. Verdict good.
