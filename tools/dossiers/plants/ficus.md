# Ficus (fig; modelled as a banyan, Ficus benghalensis)

## 1. Identity
- *Ficus* (Moraceae), ~850 species. The game's `ficus` entry is the genus, drawn with shape `Banyan`
  (Indian banyan, *F. benghalensis*, and other "walking" figs such as *F. microcarpa*).
- Closest look-alike: the banyan itself (Great Banyan, Howrah; Lahaina banyan, Maui).

## 2. Age
- Fig/fig-wasp mutualism ≥ 60 Ma (molecular dating); *Ficus* fossils from the Paleogene (Eocene).
  Game: firstAge Paleogene, lastAge living - consistent.

## 3. Size
- Height up to 30 m (Wikipedia, *F. benghalensis*). Crown spread "well above its height"; record
  crowns cover 12,000-19,000 m² (Thimmamma Marrimanu 19,107 m², Great Banyan 18,918 m²).
- A single mature banyan is typically 20-25 m tall and 30-60 m across: width : height 1.5-3.
- plants.json: size 1.15, tall 1.0, wide 1.3 - fine for the game's scale (tile-filling tree).

## 4. Sexes and life stages
- Monoecious; figs (syconia) on all trees. Young trees are single-trunked; the banyan look (pillar
  roots, spreading crown) comes with age. Model the old, spreading tree.

## 5. Body plan (measured on Commons photos, refs below)
- Trunk: short, massive, made of fused stems and old aerial roots, fluted and buttressed at the foot.
- Limbs: very long, heavy, nearly horizontal and sinuous, from low on the trunk (fork ≈ 1/3 height).
- Pillar (prop) roots: aerial roots that reached the ground and thickened into secondary trunks,
  standing vertically under the limbs across the whole crown; often a bundle of several roots
  twisted and fused (Lahaina photo), some leaning; diameters from a finger to a main trunk.
- Aerial roots: thin, reddish-tan cords in tassels/curtains from the limbs, many short, many
  reaching the ground.
- Crown: broad, low, dome-to-flat, made of dense foliage masses at the limb ends; from the side it
  stacks in irregular horizontal layers (each limb system's foliage casting the one below in shade).
- Leaves: large (10-20 cm), leathery, ovate, entire, dark glossy green above, paler below. Not
  individually visible at map scale.
- Figs: paired in leaf axils, ~1.5-2 cm, ripening red (*F. benghalensis*) / purple-black (others);
  game fruit colour #7A3A6A (purple), acceptable for the genus.

## 6. Surface
- Bark smooth, pale grey to grey-brown; limbs pale grey. Pillars grey, root bundles visible as
  twisted strands (geometry). Leaf texture: normal map / leaf shader only.

## 7. Colour (known)
- Foliage mid to dark green (lighter, slightly greyish in dry season); bark pale grey; young aerial
  roots reddish tan; figs red/purple.

## 8. Posture / growth habit
- Spreading, "walking" tree: the crown keeps spreading outward supported by new pillar roots;
  one tree can look like a grove. On a map tile: few, very large individuals.

## 9. Physiology and ecology
- Hemi-epiphyte start (strangler); keystone fruit source for birds, bats and monkeys.

## 10. References
- https://en.wikipedia.org/wiki/Ficus_benghalensis (height 30 m, record crown areas, aerial roots)
- Commons: Great_Banyan_Tree_Howrah_2011_02_20_1672/1675/1666/1667 (grove of pillar roots, sinuous
  level limbs); Aerial_roots_Banyan_Tree_Park (Lahaina: twisted root bundles fused into pillars);
  Ancient_banyan_tree_with_aerial_roots_in_tree_platform (reddish tassels of young aerial roots);
  Aerial_Roots_of_Banyan_tree_in_Kolkata_1-3.

## 11. Data problems
- None clear. The entry is the genus with a banyan look; the description already covers figs
  generally. Fruit colour purple fits many figs (banyan's own are red) - left as is.

## Model notes (model-iterate, 2026-12-11)
- AddBanyan (PlantShapesFine.cs) rebuilt: fused fluted trunk of 6-8 twisting stems with a root
  flare; 6-7 heavy sinuous limbs (Tube) with rising side branches; 1-2 pillar roots per limb as
  twisted 3-4 strand bundles with flared feet, some leaning; 70-90 reddish-tan hanging cords in
  bunches (incl. from the rim twigs); crown in three layers (wide drooping skirt over the limb ends
  on flat dark slabs, narrower middle layer, small lit top). Stand: banyans 2-3 per tile at 1.3×
  (was 3-5 at 1.2×).
