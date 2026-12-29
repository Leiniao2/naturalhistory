# Pezosiren portelli

## 1. Identity
- Pezosiren portelli Domning 2001; Sirenia, Prorastomidae. The earliest known fully
  quadrupedal sea cow. Look-alikes: pygmy hippo (body, lifestyle), manatee/dugong (head).

## 2. Age
- Seven Rivers, Jamaica (Chapelton Fm); early middle Eocene (Lutetian), ~49-46 Ma
  (Wikipedia). Game Paleogene: OK.

## 3. Size
- ~2 m long, "pig-sized" (Domning 2001; Wikipedia). Game sizeCm 210: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (mount photos: Pezosiren_clean, Pezosiren_portelli (Japan),
  Dans l'ombre des dinosaures; Eocene sirenians size comparison)
- Long, deep, barrel ribcage of dense (pachyostotic) ribs; length/height ~3.
- Four functional legs, slender-to-moderate, belly clearance ~0.3-0.4 of back height;
  hind limbs well developed (otter-like paddling).
- Head long, rostrum deflected downward (sirenian), nostrils retracted; held low on a short neck.
- Tail long, tapering, without a fluke (tail not well known).
- Face landmarks (Pezosiren mount and skull; manatee / dugong as the living face analogue): downturned rostrum, small nostrils high at the front of the snout, fleshy bristly upper-lip pad (oral disc), tiny deep-set eyes, no external ears.

## 6. Surface
- Thick, sparsely bristled skin (inferred from sirenians; normal map).

## 7. Colour
- Unknown; grey with darker back (manatee-like, kept).

## 8. Posture and movement
- Walks on land, swims by hind-limb paddling. mapStyle Ground, mapLegs 2 (OK).
  Fixed: mapHip 0.32 -> 0.38, mapLegFront 0.25, mapLegRear 0.66 (measured from new FBX).

## 9. Physiology and ecology
- Grazed sea grass / water plants in coastal lagoons; dense bones as ballast. Herbivore: OK.

## 10. References
- Side: skeleton mount commons File:Pezosiren_clean.png; File:Dans_l'ombre_des_dinosaures_-_Pezosiren_016.jpg.
- Three-quarter (front): File:Pezosiren_portelli.jpg (mount, front-quarter).
- Front: pygmy hippo File:Choeropsis_liberiensis_Pretoria_dieretuin.jpg (analogue).
- Top: no top view found; nearest: File:Pygmy_hippopotamus_pair.jpg (analogue); body width
  inferred from the mounted ribcage.
- Size: File:Eocene_sirenians_size_comparison.png.
- Text: https://en.wikipedia.org/wiki/Pezosiren

## 11. Data problems
- Map fields fixed (above). None else.

## Model notes (2026-12-13)
- r0: narrow tube body (w/L 0.22), stick legs, stubby cone tail.
- Final: broad barrel (width 0.29 + barrel fill), columnar legs (nh_pal_pillar) with belly
  clearance 0.31, longer down-turned head, long tapering lowered tail with a filled root.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): tiny set eyes with lids, nostrils high on the snout front, fleshy lip-pad lobes, short pale bristles (nh_face_post), lip line. Face 1 -> 2. Tris 14.3k -> 16.4k.
- 2026-12-28 re-audit (10 rounds). References added: Wikipedia media (Pezosiren_clean.png side
  skeleton, Dans l'ombre des dinosaures mount three-quarter, Eocene sirenians size chart);
  iNaturalist research-grade Trichechus manatus photos (obs in $S refs_manatee: head-on face,
  side swimming) as the face analogue. Skull in the side skeleton ~0.19 of total length; old
  model head ~0.12 and box-like, joined to the neck by a step, with a flat platypus-like disc
  at the snout tip and nostrils reading as bead eyes.
  Changes: head_len 0.38 -> 0.48; one fleshy sirenian head (cranium, skull-to-neck fill,
  nasal bridge with no stop, jowls, a wider bilobed upper-lip pad, chin); snout_r root
  0.38 -> 0.36 (a wider root left a collar rim), tip 0.36 -> 0.29; nostrils as slits high on the
  muzzle; eyes 0.035 -> 0.05, moved from the skull top to the side of the head; shoulders
  0.80 -> 0.76 (back highest over the hips as in the mounts); tail a round tapering cone
  (tail_bush 0.25 -> 0, was a flat paddle). Tris 16.4k -> 13.7k.
  Data: mapLegFront 0.25 -> 0.28, mapLegRear 0.66 -> 0.68 (feet measured on new FBX).
