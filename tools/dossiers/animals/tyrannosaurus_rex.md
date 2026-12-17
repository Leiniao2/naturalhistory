# Tyrannosaurus rex

## 1. Identity
- Tyrannosaurus rex Osborn 1905; Tyrannosauridae, Theropoda. Giant bone-crushing predator.
  Look-alikes: Tarbosaurus; living relatives birds/crocodilians for skin and posture.

## 2. Age
- Hell Creek, Lance, Frenchman, Scollard etc., late Maastrichtian ~68-66 Ma (Wikipedia, PBDB).
  Game Cretaceous: OK.

## 3. Size
- Sue (FMNH PR2081) 12.3-12.4 m, skull 1.4 m, hips ~3.7-3.9 m; mass 8.4-8.8 t (Hutchinson et
  al. 2011, Wikipedia). Game sizeCm 1230: OK.

## 4. Sexes and life stages
- No reliable dimorphism; juveniles slender and long-legged. Model: adult.

## 5. Body plan and proportions (Commons "Tyrannosaurus-rex-Profile-steveoc86" side;
   "Tyrannosaurus rex from above" mount, top; Zhengzhou mount, front three-quarter)
- Profile: hips 0.26-0.30 of length, height at back ~0.29-0.32 with the head level, skull
  ~0.12-0.15 of length, tail ~0.5 of length, trunk depth ~0.17. From above: skull broad at the
  back (binocular), trunk narrow-ish, wide hips and thighs.
- Model r0: skull 0.21 of length, hips 0.35, trunk depth 0.21, h/L 0.54 -> top-heavy and tall.
- Fixed: skull scaled 0.6 toward the neck joint (0.14 of length), trunk depth/width x0.86,
  LIFT 0.12 -> 0, whole height x0.88 (hips ~0.30). Now h/L 0.45 (head carried raised).

## 6. Surface
- Small pebbly scales (skin impressions, Bell et al. 2017): normal map "scales". Brow bosses
  and lacrimal horns in geometry; lips covering teeth.

## 7. Colour
- Unknown (inferred): olive-brown, darker bands, cream belly, reddish face.

## 8. Posture and movement
- Horizontal body, digitigrade, walking ~5-8 m/s max. mapStyle Ground, mapLegs 1: OK.

## 9. Physiology and ecology
- Apex predator and scavenger; bite force ~35-57 kN.

## 10. References
- https://commons.wikimedia.org/wiki/File:Tyrannosaurus-rex-Profile-steveoc86.png (side, best profile)
- https://commons.wikimedia.org/wiki/File:Tyrannosaurus_rex_from_above.jpg (top, mount)
- https://commons.wikimedia.org/wiki/File:Tyrannosaurus_Rex_(Zhengzhou).jpg (skeleton, front three-quarter)
- https://commons.wikimedia.org/wiki/File:Tyrannosaurus_Rex,_Expo_Dinosaurios_2023_-_A740976.jpg (model, three-quarter)
- https://commons.wikimedia.org/wiki/File:Tyrannosaurus_rex.png (side)
- https://en.wikipedia.org/wiki/Tyrannosaurus

## 11. Data problems
- None.

## Model log
- 2026-12-12: shrink_head() warp (skull 0.21 -> 0.14 of length), trunk slimmer, legs shorter
  (hips 0.35 -> ~0.30). Verdict improved; thighs still make the hips wide from above.
- 2026-12-14 (r4): width across the thighs 0.28 -> 0.21 of length (Hutchinson et al. 2011
  volumetric Sue ~0.17-0.19; "T. rex from above" mount): legs set in under the hips (hip x
  0.19 -> 0.135, knee/ankle/foot moved in with them) and thigh sections 25% narrower sideways
  (fore-aft depth unchanged, so the side profile and the measured proportions stay as the user
  decided). Top view now a spindle instead of a disc at the hips. 28.3k tris. good.
