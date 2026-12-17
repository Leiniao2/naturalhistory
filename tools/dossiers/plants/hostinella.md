# Hostinella, plant id `hostinella`

## 1 Identity
- Form genus (Barrande ex Stur 1881/82; type H. hostinensis, Hostín, Barrandian, Czech Rep.) for bare, smooth, dichotomously branching axes of early vascular plants found without sporangia; the makers (rhyniophytes, zosterophylls, trimerophytes) can't be told apart.
- Living look-alike: Psilotum (whisk fern), leafless forking green stems.
- Sources: en.wikipedia.org/wiki/Hostinella; plazi.org treatment "Hostinella Barrande ex Stur 1881".

## 2 Age
- PBDB: Rhuddanian (443 Ma) - Famennian (359 Ma); Wikipedia: Late Silurian - Early Devonian. Genus-level entry: game Silurian-Devonian correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Axis width | ~1 mm to ~1 cm; ~1.2 mm in the Bertie Fm (late Silurian) | Wikipedia; description |
| Height | not preserved; plants with such axes ~5-50 cm (Cooksonia to Psilophyton grade) - inferred | comparison |
| Branching | equal to slightly unequal dichotomies, ~30-45 deg | fossil photos (Psilophyton/Zosterophyllum axes) |
- plants.json size 1.1 (Horsetail form): ~0.3 m tuft, mid-range: ok.

## 4 Sexes and life stages
- None known (sterile axes by definition).

## 5 Body plan
- Tufts of upright naked axes from creeping bases; each forks 3-4 times into a fan of slender tips, sometimes curled. No leaves, no enations, no sporangia.

## 6 Surface
- Smooth; no geometry beyond the axes.

## 7 Colour
- Inferred green to yellow-green (Zosterophyllum/Psilophyton restorations); tint #B0C068 ok.

## 8 Posture
- Upright tufts, tips flexible.

## 9 Ecology
- Damp lowland, coastal and river-margin floras; terrains Mossland/Wetland/Barren ok.

## 10 References
- No Hostinella photo on Commons or Wikipedia (searches "Hostinella", cs/de/fr wikis). Stand-ins of the same grade:
- refs/hostinella_b/01 Zosterophyllum model, MUSE Trento (Commons), side - best side view of a tuft of naked axes from a creeping base.
- refs/host_wp_zos/02 Zosterophyllum fossils (Commons), axes with curled tip, flat.
- refs/psilophyton_c/02, 03 Psilophyton dawsonii fossil axes (Commons): forking naked axes, flat (= side).
- No top or 3/4 view (fossil); inferred.

## 11 Data problems
- Fixed: looks gave hostinella fruit "Sporangia" (#E0B040), but the form genus is defined by the absence of sporangia; removed from plants.py fruit table (plants.json regenerated).
- Description fine.

## Model
- Own shape AddHostinella/HostFork: 4-6 slender axes off short creeping bases, each forking 3-4 times in alternating planes, some tips nodding; no sporangia. 708 tris/plant, tile 22k.
