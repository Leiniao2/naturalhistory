# Hyaenodon horridus

## 1. Identity
Hyaenodon horridus Leidy 1853; Hyaenodonta (Hyaenodontidae), a "creodont"-grade carnivorous mammal unrelated to Carnivora. Wolf-sized cursorial predator. Look-alike: a big-headed wolf / thylacine.

## 2. Age
Genus 38-11.4 Ma (Wikipedia); H. horridus late Eocene (Chadronian) - Oligocene (Orellan/Whitneyan) of North America, ~37-30 Ma. Game Paleogene: OK.

## 3. Size
Head+body ~107 cm for a specimen with a 29 cm skull (Wikipedia, after Mellett 1977); skull 25-35 cm; shoulder ~60-80 cm (web summaries); mass 40-60 kg (Egi 2001) to ~92 kg (Van Valkenburgh 1987; Christison et al. 2022). sizeCm 150 = with tail: OK.

## 4. Sexes and life stages
Unknown dimorphism. Adult.

## 5. Body plan and proportions (skeletons: Commons Hyaenodon.jpg mount, Scott's H. cruentus figure, H. cruentus/crucians mounts; restorations: Bogdanov H. crucians/gigas/macrocephalus/mustelinus)
- Skull : head+body ~0.27 (29/107); model head ~0.28 of nose-to-rump.
- Skull long, deep behind, muzzle long and fairly narrow with a blunt tip; big canines.
- Deep chest; back level; shoulder ~0.56 of head+body; model 0.55.
- Digitigrade, 4-5 toes with claws; legs moderately long (cursorial).
- Long tail (~0.45-0.5 of head+body), carried low with an upturned end in restorations.
- Ears medium, upright, pointed-rounded.
- **Face landmarks:** long, deep, blunt-ended muzzle with flat sides, nose leather as its front-most point, lips covering the lower jaw with the upper canines showing; zygomatic cheeks behind the eyes; eyes mid-skull, a little forward; pointed ears; living analog wolf; refs: H. horridus skull, Bogdanov H. gigas restoration, wolf portraits

## 6. Surface
Short fur; no geometry-level features; skin bake.

## 7. Colour (inferred, restorations)
Tawny to grey-brown, darker back, faint dark stripes across back/haunches, pale belly and throat.

## 8. Posture and movement
Trotting / running carnivore; mapGait Run, mapLegs 2. mapHip 0.41 -> 0.40, mapLegFront 0.32, mapLegRear 0.67 measured from the exported FBX.

## 9. Physiology and ecology
Hypercarnivore with three pairs of shearing carnassials; hunted horses, oreodonts, entelodont young; scavenged.

## 10. References
- https://en.wikipedia.org/wiki/Hyaenodon (size, mass, posture)
- Commons Hyaenodon_cruciansDB24.jpg (side restoration, best side), Hyaenodon_gigasDB24.jpg, Hyaenodon_macrocephalus.jpg, Hyaenodon_mustelinusDB.jpg (side restorations, Bogdanov)
- Commons Hyaenodon_horridus_skull.jpg (skull, 3/4)
- Commons Hyaenodon.jpg (mount, lateral, old photo), Hyaenodon_cruentus_skeleton.jpg (slab mount, 2nd source), Scott's H. cruentus skeleton figure (Guide to the fossil mammals, BM)
- No front or top view found; width inferred from the skeleton (narrow-chested cursor, ~0.45 chest width : depth).

## 11. Data problems
None. mapHip/leg fields updated.

## Model log
- 2026-12-13 face rework: dog-like face: eyes set in carved orbits with lids under a brow, nose leather with side nostrils, long lip line, cupped pointed ears turned forward; face 1/0 -> 1.5/1.5
- 2026-12-14 face pass 2: deeper, narrower muzzle staying deep to a blunt end, flews set behind the nose, mild carved stop, cheeks, larger more forward eyes, canines visible below the lip; face 1.5 -> 2

## Re-audit 2026-12-28 (model-iterate, 6 rounds)
- Refs fetched: Commons Hyaenodon_cruciansDB24.jpg (Bogdanov, side), Hyaenodon_NT_small.jpg (N. Tamura, side),
  Hyaenodon_horridus_by_R._B._Horsfall_(coloured).jpg (3/4, head down), Hyaenodon.jpg (old mount, side),
  Hyaenodon_cruentus_skeleton.jpg (slab, side), ROM H. horridus slab (side). Still no true front/top view.
- Old: head a ball cranium on a long uniform tube snout with a ball nose (front view hippo-like), neck long and raised
  32 deg, head 0.42 head units long; thin tail; pointed ears.
- New: head_len 0.42->0.37, snout 0.78->0.70 with taper (tip radius 0.155->0.13, width/height 0.8->0.62), a long low
  cranium wedge with sagittal crest so the skull tapers into the muzzle (skull ~0.27 of head+body, Mellett 1977), flews
  narrowed, canines moved back under the lip, eye 0.062->0.072; neck shorter and lower (0.30/32deg -> 0.28/22deg),
  thicker legs (fore_r 0.06->0.068, hind_r 0.07->0.08), bigger 5-toed paws, thicker tail base; rounded ears (Tamura,
  Bogdanov), tawnier coat.
- Left: limbs and paws are still simple builder columns (nh_pal_quad), no separate toes.
- Ears: the builder cupped-ear shells baked black (normal-map bake); replaced by rounded ears fused into the head.
- LOD0 15635 -> 14673 tris. Unverified in-game.
