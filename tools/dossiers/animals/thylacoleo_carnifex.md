# Thylacoleo carnifex (marsupial lion), model ThylacoleoCarnifex

1. **Identity**: Thylacoleonidae (Vombatiformes: closest living relatives wombats and koalas); Pleistocene Australian apex predator.
2. **Age**: ~1.8 Ma - ~40 ka (Australian Museum label refs2/05; Wikipedia). Game: Quaternary only OK.
3. **Size**: head-body ~1.5 m, shoulder ~0.7 m, 100-130 kg (Wroe et al. 1999; Australian Museum). sizeCm 150 OK.
4. **Sexes / stages**: unknown from fossils; no forms possible (female and young not described).
5. **Body plan** (skeleton refs_skel/01-03 Naracoorte Caves mount, side and three-quarter; skull refs2/03; restorations refs2/01, refs2/06): very robust; forelimbs massive and longer than the hindlimbs so the back slopes down from the shoulders; semi-opposable thumb with a huge hooked claw; skull short, deep and broad (cat-like profile, very short snout, huge zygomatic arches), blade-like carnassial premolars; long, thick, strong tail (used as a prop, Naracoorte tracks); plantigrade-ish hind feet.
6. **Surface**: fur (inferred); stripes on the back follow an Aboriginal rock painting (Kimberley) and are speculative.
7. **Colour**: inferred tawny-brown with darker back stripes (restorations); unknown.
8. **Posture/movement**: ambush predator, climber; walking quadruped. mapStyle Ground, mapHip 0.45 OK.
9. **Ecology**: hypercarnivore of open woodland.
10. **References** (Commons): refs_skel/03 Thylacoleo skeleton Naracoorte (cropped, side, best); refs_skel/01 (three-quarter); refs2/03 skull (three-quarter); refs2/01 Thylacoleo BW restoration (side); refs2/06 Marsupial lion restoration (three-quarter); refs2/02 WA museum mount; refs2/05 Australian Museum label. No dorsal skeletal view found; width inferred from the front-quarter mount.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 3 rounds: tapir-like long tapering snout on a level back -> short deep head (head_len 0.30 -> 0.23, jaw 1.4, cranium 1.15), front higher than the hips (leg_f 0.40 -> 0.46, leg_h 0.40 -> 0.36), thicker forelimbs (leg_r 0.068 -> 0.088), thick tail (r 0.05 -> 0.07), darker tawny. Left: face still slightly rodent-like (score 1), thumb claw not modelled. Unverified in-game.

## Re-audit 2026-12-28 (batch 18): face rework
- Refs (Wikipedia media lists Thylacoleo / Thylacoleonidae): Thylacoleo_skeleton_diagram (Wroe-lab skeletal, SIDE, two
  poses), Thylacoleo_skeleton_in_Naracoorte_Caves (3-4), Thylacoleo_skull.jpg (skull 3-4), Owen 1859 fig. 18 (skull),
  Marsupial_lion_Thylacoleo_carnifex.png (life restoration 3-4 front, FACE). Closest living relatives' faces: wombat and
  koala (iNaturalist). No top view.
- Found: capybara/rodent head (builder snout bulb + jaw tube), bead eyes under a cartoon brow, neck thicker than the
  head; LOD0 29.9k tris (default max_tris).
- Changes: own lofted head (HEAD_LEN 0.29; zygomatic width ~0.9 of the head length, domed forehead, short blunt
  muzzle ~0.4, deep jaw; brow/arch/masseter/lip/orbit offsets), forward-out eyes (r 0.017, set in), broad dark nose pad
  with nostrils, mouth line, small round cupped ears set wide; pale muzzle and darker eye surround; neck_r (0.17, 0.15)
  -> (0.15, 0.105), neck_angle 22 -> 18; max_tris 4600: LOD0 29.9k -> 14.4k tris. mapHip 0.45 kept (model 0.42).
- Left: trunk still boxy and the limbs columnar against the slimmer skeletal; thumb claw not modelled. Verdict improved.
