# Nesodon imbricatus - dossier

## 1. Identity
- *Nesodon imbricatus* Owen 1846, "Nesodon". Mammalia, Notoungulata, Toxodontidae (Nesodontinae).
- Heavy barrel-bodied native South American ungulate with a huge deep head; no living kin.
- Closest living look-alikes: pygmy hippo / tapir body with a hippo-like blunt muzzle (Knight 1905 restoration).

## 2. Age
- Santacrucian SALMA, late Early Miocene, ~17.5-16.3 Ma (Santa Cruz Fm., Patagonia; also Chile).
  PBDB genus range Rupelian-Langhian (29-15.5 Ma, includes older Nesodon species). Game: Neogene-Neogene: OK.

## 3. Size
- Mass ~554 kg (Wikipedia en/es, citing Cassini et al. body-mass work; largest Santacrucian nesodontine, Adinotherium ~120 kg).
- Shoulder height 1.5 m (es/en Wikipedia); length 2.8 m, height 1.5 m, 550 kg (Uchytel); ~2 m (es Wikipedia, uncited).
- Scott 1912 skeleton: height/length (snout-rump) ~0.53, so 1.5 m height -> ~2.8 m; 550 kg suggests the lower end.
- Game sizeCm was 180 (below every source) -> **250** (mid of 2.0-2.8 m).

## 4. Sexes and life stages
- No clear dimorphism documented; growth series from calves to adults known (ontogenetic scaling studies). Model: adult.

## 5. Body plan (Scott 1912 Pl. XII skeleton, checked against Knight 1905 and Uchytel 2014/2020)
- height : length (excl. tail) ~0.53 (Scott), ~0.55 (Knight). Model 0.575 incl. withers bulk, length incl. head.
- belly clearance / height ~0.31 (Scott), ~0.33 (Knight). Model 0.33.
- head length / total ~0.23 (Scott), ~0.26 (Knight); skull + jaw about as deep as long, mandible very deep at the angle.
- neck short and very thick, head carried low (chin at ~0.3 of height, skull top ~0.73).
- back highest over the withers (tall thoracic spines), sloping down to the rump (Scott, Knight, Uchytel all agree).
- legs short, stout; three-toed feet with small hooves, semi-digitigrade; front feet turned slightly out.
- tail moderate, ~1/4 body, hanging (Scott; Knight shows a tufted tail to the hocks).
- eyes small, high on the side of the skull; ears small, rounded, upright (Knight, Uchytel).
- No top view found (searched Wikimedia Commons category Nesodon, Toxodon/Adinotherium skeleton searches, web search):
  inferred from the barrel ribcage of the Toxodon MLP mount (front-quarter) -> broad chest, width/length ~0.32, broad squared muzzle.

## 6. Surface
- Thick, sparsely haired skin (inferred, as hippo/rhino); short crest of hair on the withers in Uchytel (speculative). Normal map: skin.

## 7. Colour (inferred)
- Grey-brown, paler belly (Knight dark grey; Uchytel tan with pale stripes - speculative). Model grey-brown, countershaded.

## 8. Posture and movement
- Slow walk, graviportal-ish; small groups. mapStyle Ground, mapLegs 2, colonySize 2 fine. mapHip 0.37 -> 0.34 (model belly line).

## 9. Physiology and ecology
- Hypsodont ever-growing cheek teeth, chisel incisors; microwear suggests a browser that also took fruit/bark
  (Townsend & Croft), not a strict grazer. Open woodland / plains of Patagonia.

## 10. References
- Side, skeleton: Scott 1912 Pl. XII, https://commons.wikimedia.org/wiki/File:Nesodon_imbricatus_skeleton_reconstruction.jpg (best side profile)
- Side, life: Charles R. Knight 1905, https://commons.wikimedia.org/wiki/File:Nesodon.jpg ; detail crop File:Nesodon2.jpg
- Three-quarter front: Roman Uchytel 2014 and 2020, https://uchytel.com/Nesodon (sizes 2.8 m / 1.5 m / 550 kg)
- Skulls: File:Nesodon_imbricatus.JPG (AMNH skull, lateral), File:Nesodon_imbricatus_1.JPG
- Relatives, front-quarter mounts: File:ToxodonMLP1.jpg, File:ToxodonMLP2.jpg (Museo de La Plata); Adinotherium skull and restorations (Commons)
- Front: only near-front three-quarter (Uchytel 2020, Toxodon mount front). Top: none found (see 5).
- https://en.wikipedia.org/wiki/Nesodon , https://es.wikipedia.org/wiki/Nesodon , PBDB taxa/single Nesodon.

## 11. Data problems (fixed)
- sizeCm 180 -> 250.
- mapHip 0.37 -> 0.34.
- Description "tapir-sized grazer" -> "plant-eater, bigger than a tapir" (550 kg vs tapir ~300 kg; microwear says browser) + 9 translations.

## Face (face rework, 2026-12-14)
- References: side face Uchytel 2014 and 2020 restorations (head crops) and Knight 1905; skulls AMNH (File:Nesodon_imbricatus.JPG),
  Abel 1912 drawing, Sternberg Museum snout; front: no head-on Nesodon photo or restoration found, so the Toxodon platensis skull
  in front view (File:Toxodon_platensis_skull_3.JPG, closest well-known relative) and Adinotherium skulls give the face width.
- Landmarks: deep head with a very deep lower jaw and rounded angle; cheek arches flaring wider than the cranium; flat,
  straight forehead and nose; small eyes high on the side a little behind mid-head under a low brow; blunt truncated
  muzzle, narrower than the cheeks, with large oval nostrils high on its front corners; upper lip over the lower, long
  mouth line; small upright oval ears high at the back of the skull.
- Old model: drooping tube snout (pitch 50 deg) ending in a bulb as deep as the cranium, no nostrils or mouth line,
  round disc ears, a separate jowl lump. Face 0-1.
- Now: head pitch 50 -> 32 deg; snout_r (0.15, 0.14) -> (0.115, 0.10) with a squared muzzle pad; nostrils as dark inset
  ovals; painted mouth line; cheek arches, forehead plate and brow; upright oval ears (ears="none" + own geometry);
  eye_r 0.030, eye_t 0.38, eye_u 0.45. Face 2 from the side (Uchytel), 2 from the front against the Toxodon skull
  (inferred: no front restoration of Nesodon exists). LOD0 11.6k -> 17.4k tris (max_tris 4000 -> 6000).

## Re-audit (2026-12-28, batch 19)
- Refs (scratch b19/refs/wp_toxo, Wikipedia media lists): Nesodon.jpg (Knight 1905 restoration, side), Nesodon_imbricatus_skeleton_reconstruction (Scott 1912, side), Nesodon_imbricatus.JPG (skull, side-oblique), Toxodon skull_3 (front, for the face), Toxodon MLP1 mount (front-quarter).
- r0 scores: proportions 2, silhouette 1 (head carried at mid-height; Knight shows the muzzle near the ground, head top below the withers), anatomy 1 (legs thin pillars r 0.085), face 1 (nostrils big dark ovals 0.016x0.027 -> a pig snout from the front), posture 1.
- Fixes: neck -22 -> -36 deg (0.25 -> 0.27 long); hips a little lower than the withers (leg_h 0.37 -> 0.34, back slopes to the rump as in Scott/Knight); legs r (0.085,0.09) -> (0.102,0.108), taper 0.72 -> 0.80, feet 1.1x; nostrils 0.011x0.019.
- r1: all items 2. LOD0 17398 -> 17400 tris. Unverified in-game.
- Data fix: mapHip 0.34 -> 0.33 (new belly fraction).
