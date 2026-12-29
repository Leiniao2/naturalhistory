# Hylobates lar — lar gibbon (white-handed gibbon)

## 1. Identity
- *Hylobates lar* (Linnaeus, 1771); Hylobatidae (lesser apes), Hominoidea.
- A slender, tailless, brachiating ape of Southeast Asian forest. Look-alikes: other *Hylobates* gibbons.

## 2. Age
- Living; Hylobatidae from the late Miocene (*Yuanmoupithecus* ~8 Ma). Game firstAge Quaternary — fine for the species.

## 3. Size (Wikipedia "Lar gibbon"; ADW)
- Head-body 42-58 cm; males ~5.0-7.6 kg, females 4.4-6.8 kg; no tail. Arm span ~1.3-1.5 m.
- Game sizeCm 50 = head-body: correct as data. NOTE: the new bipedal model's longest side is its height with raised arms (~2.0 HB); the game sizes by the longest side unless model_visibility.json's body share trims the arms (regenerated in Unity by Natural History > Measure Model Visibility). Until then it draws ~half size on the map.

## 4. Sexes, morphs, life stages
- No size/colour dimorphism tied to sex: both sexes occur in a buff/cream morph and a dark brown-black morph (asexual dichromatism). The buff morph is modelled; the dark morph is not built (not a sex, caste or life stage). Infants carried ventrally.

## 5. Body plan and proportions (Schultz's hylobatid limb data, photos)
- Arms very long: humerus ~24, radius ~27, hand ~14.5 cm (forelimb ≈ 1.45 HB); legs femur ~20, tibia ~18, foot ~13 cm (≈ 0.85 HB); intermembral index ~130.
- Long hooked hands, short thumb; grasping foot with a long divergent hallux.
- Round head, short muzzle, forward-facing dark-brown eyes under a low brow; bare black face (widest across the eyes) completely ringed by white fur; small ears hidden in the fur.
- On the ground and along large boughs it walks bipedally with the arms raised up and out for balance — the modelled pose (knees and hips flexed).
- Model (HB = 1): height 1.99 (hands raised), pelvis ~0.75, crown ~1.75; arms 0.53+0.58+0.31; legs 0.44+0.40, foot 0.28.

## 6. Surface
- Dense shaggy fur, fluffy halo round the head; geometry: fur displacement + head halo shells; fine strands in normal map ("fur").

## 7. Colour (photos; known)
- Buff morph: pale cream to tan, crown and back a little darker; white hands and feet; white face ring; black bare face; dark-brown iris.

## 8. Posture and movement
- Brachiation in trees; bipedal on the ground. Map: Ground; mapLegs 2 → 1 (biped), mapHip 0.53 → 0.35 (crotch ~0.34-0.37 of height).

## 9. Physiology and ecology
- Frugivore (figs), leaves, insects; monogamous pairs, duets. Lowland and hill forest.

## 10. References
- iNaturalist research-grade photos (`refs_hylobates_inat/`): 05 (face, three-quarter, buff morph) — best face; 13 (front, hanging); 07 (side, leaping — limb proportions); 02 (three-quarter sitting); 10 (from below/side); 03, 08 (dark morph).
- https://en.wikipedia.org/wiki/Lar_gibbon — size, morphs, ecology.
- No top view found (arboreal); inferred from front + side.
- No ground-walking photo in the set; bipedal arms-up walking is the documented gibbon ground gait (Vereecke et al. 2006, J. Anat., on hylobatid bipedalism).

## 11. Data problems
- mapLegs 2 → 1 and mapHip 0.53 → 0.35 (model is now the bipedal ground gait). Fixed.
- sizeCm 50 kept (HB); see the map-size note in section 3.

## Audit log
- 2026-12-28 (b10): rebuilt on the primate kit (macaca_fuscata.py) as an upright biped with raised arms, hooked hands, white hands/feet, fluffy head halo with heart-shaped black face and white ring. 8 rounds. Tris 12.7k → 11.1k.
