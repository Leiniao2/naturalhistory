#!/usr/bin/env python3
"""Gives every Functions (morphology.json) and Behaviors (ethology.json) item the task a species has
to carry out to acquire it (Progression/TreeTasks.cs): what its real counterpart evolved for, as far
as the game can count it.

    "task": {"kind": "water", "count": 8}

  - a heart, muscles or legs come from moving about, gills from time in water, kidneys that save
    water from time in deserts, fur and brown fat from time in the cold
  - armour, spines and warning colours from being attacked and living through it; ink, autotomy and
    startle escapes from getting away from an attacker
  - jaws, teeth and venom from attacking; stomachs, gizzards and grinding teeth from eating
  - eggs, larvae and parental care from reproducing; schools, herds and grooming from time next to
    the other groups of its side; nests, mounds and reefs from building bioworks
  - some come with something (WITH): an item of the other tree that brings it on at once (a syrinx
    for learned song, horns for head-butting, bioluminescence for light signals); plants of some
    groups near a group in its player's territory (grass for grazing, flowering plants for nectar,
    algae for a radula); some ground or landform there (rivers for dams, caves for roosts,
    volcanoes and hot springs for incubating); using some special actions (the stampede for
    nomadic herds, the howl for pack hunting). Each names the kind it gives way to ("or") for a
    species that can't: one that can't acquire the item, lived before the plants, or lacks the action.

    "task": {"kind": "plants", "count": 6, "what": ["Grass", "Sedge"], "or": "plains"}

KIND is how much of each a cost point is worth (an item's cost grows with its column and period:
4 for the first Ediacaran items, up to about 20), so the count is round(cost * per) (at least 1).
A kind a species can't do (time on land for a sea creature, eating prey for a grazer, building for
one without a biowork) falls back to an easier one in the game (TreeTasks.Fallback). The free root
items (cost 0) have no task.

Edits the two JSON files in place (they are hand-tuned, so build_trees.py isn't re-run); safe to
run again.   python3 tools/trees/tasks.py
"""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "Assets" / "Resources" / "Data"

# kind: count per cost point (keep in step with TreeTasks.cs)
KIND = {
    # moving about (tiles)
    "move": 1.5, "move_land": 1.2, "move_water": 1.2, "move_rough": 0.6, "shore": 0.3, "explore": 1.0,
    # fights
    "attack": 0.35, "kill": 0.15, "eat": 0.25, "defend": 0.3, "escape": 0.25, "subdue": 0.2,
    "rival": 0.25, "hurt": 0.4, "poison": 0.25,
    # turns lived by its groups (each group each turn)
    "live": 1.5, "fed": 1.0, "hunger": 0.25, "rest": 0.5, "together": 0.8, "home": 1.0, "away": 0.8,
    "water": 0.8, "fresh": 0.6, "land": 0.8, "cold": 0.5, "dry": 0.5, "plains": 0.7, "forest": 0.6,
    # life events
    "reproduce": 0.25, "groups": 0.0, "build": 0.12, "found": 0.08, "action": 0.3,
    # with what (WITH): an item (once), turns by plants or a place, uses of an action
    "item": 0.0, "plants": 0.6, "place": 0.6, "use": 0.25,
}

# item: (kind, what, or)  -- overrides TASKS; "or" is what it gives way to
LAND_PLANTS = ["Early land plant", "Early vascular plant", "Rhyniophyte", "Zosterophyll", "Moss", "Liverwort", "Lycopsid", "Trimerophyte"]
ALGAE = ["Green alga", "Red alga", "Brown alga", "Alga", "Calcimicrobe", "Cyanobacteria"]
TREES_LATE_PALAEOZOIC = ["Lycopsid", "Horsetail", "Tree fern", "Cordaitale", "Seed fern"]
WITH = {
    # one item brings the other on
    "light_signals": ("item", ["bioluminescence"], "reproduce"),
    "electric_signals": ("item", ["electric_organs"], "together"),
    "colour_signals": ("item", ["chromatophores", "structural_colour"], "reproduce"),
    "stridulation": ("item", ["chitin_cuticle", "exoskeleton"], "reproduce"),
    "sun_compass": ("item", ["compound_eyes", "camera_eyes"], "explore"),
    "preening": ("item", ["feathers"], "rest"),
    "skin_shedding": ("item", ["keratin_scales"], "live"),
    "moulting_behaviour": ("item", ["moulting_hormone"], "live"),
    "sleeping_on_the_wing": ("item", ["feathered_wings"], "move"),
    "rolling_up": ("item", ["exoskeleton", "dermal_armour"], "defend"),
    "startle_escape": ("item", ["giant_axons"], "escape"),
    "head_butting": ("item", ["horns"], "rival"),
    "antler_tournaments": ("item", ["horns"], "rival"),
    "learned_song": ("item", ["syrinx", "larynx"], "reproduce"),
    "vocal_communication": ("item", ["larynx", "syrinx"], "together"),
    "oxytocin_bonding": ("item", ["pair_bonds"], "together"),
    "prolactin": ("item", ["feeding_young"], "reproduce"),
    "structural_colour": ("item", ["courtship_dance"], "reproduce"),
    "prefrontal_cortex": ("item", ["coalitions", "social_hierarchy", "tool_use"], "together"),
    # plants near it in its territory
    "grass_grazing": ("plants", ["Grass", "Sedge"], "plains"),
    "rumen": ("plants", ["Grass", "Sedge", "Lichen"], "hunger"),
    "dental_batteries": ("plants", ["Conifer", "Flowering plant", "Horsetail"], "fed"),
    "gastroliths": ("plants", ["Conifer", "Cycad", "Bennettitale", "Ginkgophyte"], "fed"),
    "hindgut_fermentation": ("plants", ["Seed fern", "Fern", "Horsetail", "Cordaitale", "Gigantopterid"], "fed"),
    "beak": ("plants", ["Cycad", "Bennettitale", "Conifer", "Flowering plant"], "fed"),
    "fruit_eating": ("plants", ["Flowering plant", "Palm"], "forest"),
    "nectar_feeding_node": ("plants", ["Flowering plant"], "fed"),
    "fungus_farming": ("plants", ["Fungus"], "build"),
    "plant_feeding": ("plants", LAND_PLANTS, "fed"),
    "radula": ("plants", ALGAE, "fed"),
    "waterproof_cuticle": ("plants", ["Moss", "Liverwort", "Early land plant", "Early vascular plant", "Rhyniophyte"], "land"),
    "insect_wings": ("plants", TREES_LATE_PALAEOZOIC, "explore"),
    "gliding": ("plants", ["Conifer", "Lycopsid", "Cordaitale", "Seed fern", "Gigantopterid"], "move_rough"),
    "sleeping_nests": ("plants", ["Flowering plant", "Palm"], "build"),
    "woven_nests": ("plants", ["Grass", "Sedge", "Palm"], "build"),
    "self_medication": ("plants", ["Flowering plant"], "poison"),
    # ground and landforms near it in its territory
    "dam_building": ("place", ["River"], "build"),
    "natal_homing": ("place", ["River"], "home"),
    "facing_current": ("place", ["River"], "move_water"),
    "bathing": ("place", ["River", "FreshWater", "Oasis"], "fresh"),
    "labyrinth_organ": ("place", ["Wetland", "CoalSwamp"], "fresh"),
    "rafting": ("place", ["Coast"], "shore"),
    "salt_glands": ("place", ["Coast", "SaltLake"], "water"),
    "echolocating_ears": ("place", ["Cave", "Karst"], "attack"),
    "hanging_roost": ("place", ["Cave", "Karst"], "rest"),
    "winter_dens": ("place", ["Cave", "Mountain", "Hill"], "cold"),
    "incubation": ("place", ["Volcano", "Geothermal"], "reproduce"),
    "bioluminescence": ("place", ["DeepSeabed"], "water"),
    "antifreeze_proteins": ("place", ["IceSheet"], "cold"),
    "desert_kidneys": ("place", ["Desert", "SaltLake", "Mesa", "Canyon"], "dry"),
    "detox_liver": ("place", ["Vents", "Geothermal", "Volcano"], "poison"),
    "cleaning_stations": ("place", ["Reef"], "together"),
    "landmark_maps": ("place", ["Mountain", "Mesa", "Canyon", "Karst", "Danxia", "WhiteCliffs"], "explore"),
    "shelter_resting": ("place", ["Reef", "Cave"], "rest"),
    "nocturnal_refuge": ("place", ["Cave", "Karst", "BroadleafForest", "ConiferForest", "Jungle"], "rest"),
    # special actions used
    "threat_display": ("use", ["threat_display"], "action"),
    "tail_weapons": ("use", ["tail_sweep", "tail_slap"], "defend"),
    "mud_wallowing": ("use", ["wallow"], "fresh"),
    "nomadic_herds": ("use", ["stampede"], "plains"),
    "pack_hunting": ("use", ["howl"], "kill"),
    "mobbing": ("use", ["alarm_call"], "attack"),
    "male_combat": ("use", ["kick", "threat_display"], "rival"),
    "whale_song": ("use", ["bubble_net", "lunge_feed", "tail_slap"], "reproduce"),
    "infrasound": ("use", ["threat_display", "stampede"], "together"),
}

TASKS = {
    # ------------------------------------------------------------ Functions (morphology)
    # nervous
    "nerve_cords": "move", "chemoreceptors": "fed", "cephalisation": "explore", "ganglia": "move",
    "compound_eyes": "explore", "dorsal_nerve_cord": "move", "giant_axons": "escape",
    "three_part_brain": "explore", "camera_eyes": "attack", "lateral_line_organ": "water",
    "myelin": "move", "cerebellum": "move_rough", "electroreceptors": "eat", "pallium": "explore",
    "eardrums": "land", "large_brain": "fed",              # an expensive organ needs rich food
    "neocortex": "explore", "echolocating_ears": "attack", "prefrontal_cortex": "together",
    "electric_organs": "subdue",
    # circulatory
    "pulsing_vessel": "move", "open_circulation": "live", "closed_circulation": "move",
    "haemocyanin": "cold",                                   # copper blood works in cold, thin water
    "haemoglobin": "move", "two_chambered_heart": "move_water", "three_hearts": "move_water",
    "capillaries": "move", "accessory_hearts": "live", "red_blood_cells": "move",
    "hepatic_portal": "fed", "three_chambered_heart": "shore", "blood_clotting": "defend",
    "four_chambered_heart": "move_land", "coronary_arteries": "move",
    "countercurrent_exchange": "cold", "high_blood_pressure": "move_rough",
    "diving_reflex": "water", "myoglobin_stores": "move_water",
    # digestive
    "through_gut": "fed", "filter_apparatus": "fed", "radula": "fed", "mandibles": "fed",
    "gizzard": "fed", "venom_glands": "subdue", "jaws": "attack", "gastroliths": "fed",
    "acid_stomach": "eat", "teeth": "attack", "spiral_valve": "fed", "tooth_replacement": "attack",
    "hindgut_fermentation": "fed", "differentiated_teeth": "fed", "beak": "fed",
    "rumen": "hunger",                                       # gets by on poor food
    "dental_batteries": "fed", "cusped_molars": "fed", "secondary_palate": "fed",
    # endocrine
    "neurosecretory_cells": "live", "insulin_signalling": "fed", "diapause": "hunger",
    "moulting_hormone": "live", "pituitary": "reproduce", "pineal_clock": "rest",
    "antifreeze_proteins": "cold", "stress_hormones": "defend", "thyroid": "live",
    "sex_hormones": "reproduce", "juvenile_hormone": "reproduce", "prolactin": "reproduce",
    "aestivation": "dry", "metamorphosis_hormones": "reproduce", "raised_metabolism": "move",
    "oxytocin_bonding": "together", "endothermy_node": "cold", "brown_fat": "cold",
    "torpor": "hunger", "hibernation_node": "cold",
    # excretory
    "osmoconformity": "water", "nephridia": "live", "flame_cells": "fresh",
    "antennal_glands": "water", "ammonia_excretion": "water", "pronephros": "fresh",
    "malpighian_tubules": "land", "detox_liver": "poison", "gill_salt_cells": "water",
    "glomerular_kidney": "fresh", "water_saving_rectum": "dry", "rectal_gland": "water",
    "urea_cycle": "land", "urinary_bladder": "land", "metanephros": "land", "salt_glands": "water",
    "uric_acid": "dry", "loop_of_henle": "dry", "desert_kidneys": "dry",
    # immune: wounds, poison and infection lived through
    "antimicrobial_peptides": "hurt", "pattern_receptors": "hurt", "encapsulation": "hurt",
    "variable_receptors": "hurt", "complement": "hurt", "melanisation": "defend",
    "inflammation": "defend", "fever": "poison", "adaptive_immunity": "hurt", "thymus": "live",
    "antibodies": "hurt", "spleen": "defend", "mhc": "reproduce",  # mates chosen by their MHC
    "immune_memory": "hurt", "lymphatic_system": "live", "bone_marrow": "defend",
    "maternal_antibodies": "reproduce", "lymph_nodes": "hurt", "germinal_centres": "hurt",
    # integument
    "mucus_coat": "defend", "chitin_cuticle": "defend", "chromatophores": "escape",
    "dermal_armour": "defend", "keratin_scales": "dry", "warning_colours": "defend",
    "countershading": "water", "chemical_spray": "defend", "waterproof_cuticle": "land",
    "spines": "defend", "bioluminescence": "water", "placoid_scales": "move_water",
    "toxic_skin": "defend", "osteoderms": "defend", "protofeathers": "cold",
    "fur_and_glands": "cold", "horns": "rival", "ink_cloud": "escape", "mimicry": "escape",
    "quills": "defend", "feathers": "move", "sweat_glands": "dry",
    "blubber": "hunger",                                     # a store against lean times
    "structural_colour": "reproduce",
    # locomotor
    "muscle_bands": "move", "segmentation": "move", "coelom": "move", "tail_weapons": "defend",
    "gliding": "move_rough", "exoskeleton": "defend", "notochord": "move_water",
    "jointed_limbs": "move", "myomeres": "move_water", "vertebral_column": "move",
    "terrestrial_legs": "move_land", "tail_fin": "move_water", "endochondral_bone": "move",
    "insect_wings": "explore", "paired_fins": "move_water",
    "weight_bearing_girdles": "fresh",                      # lobe fins in shallow fresh water
    "hollow_bones": "move", "lobe_fins": "fresh", "digits": "shore",
    "upright_stance": "move_land", "feathered_wings": "explore",
    # respiratory
    "gills": "water", "tracheae": "land", "pharyngeal_slits": "fed", "book_gills": "water",
    "spiracles": "land", "gill_arches": "move_water", "book_lungs": "land", "plastron_gill": "fresh",
    "gill_cover": "water", "lungs": "fresh",                # gulping air in stagnant fresh water
    "throat_pumping": "shore", "swim_bladder": "move_water", "larynx": "together",
    "labyrinth_organ": "fresh", "rib_breathing": "move_land", "diaphragm": "move_land",
    "air_sacs": "move_rough", "turbinates": "cold", "syrinx": "reproduce",
    # reproductive
    "budding": "reproduce", "planktonic_larvae": "explore", "yolky_eggs": "reproduce",
    "hermaphroditism": "reproduce", "regeneration_node": "hurt", "spermatophores": "reproduce",
    "internal_fertilisation": "reproduce", "parthenogenesis": "reproduce", "egg_cases": "reproduce",
    "aquatic_larvae": "fresh", "complete_metamorphosis": "reproduce", "colonial_living": "groups",
    "live_birth": "reproduce", "claspers": "reproduce", "amniotic_egg": "land",
    "hard_eggshell": "dry", "temperature_sex": "reproduce", "mammary_glands": "reproduce",
    "pouch": "reproduce", "placenta": "reproduce", "long_childhood": "together",

    # ------------------------------------------------------------ Behaviors (ethology)
    # agonistic
    "retreat": "escape", "overgrowth_fights": "defend", "threat_display": "action",
    "territoriality": "home", "siblicide": "reproduce", "food_stealing": "attack",
    "submission": "defend", "ritualised_fighting": "rival", "claw_duels": "rival",
    "rival_assessment": "rival", "dear_enemy": "home", "border_patrols": "home",
    "winner_effect": "kill", "male_combat": "rival", "harems": "groups", "head_butting": "rival",
    "antler_tournaments": "rival", "rutting_season": "reproduce", "infanticide": "kill",
    # antipredator
    "hiding": "escape", "burrowing_escape": "escape", "rolling_up": "defend", "autotomy": "escape",
    "startle_escape": "escape", "freezing": "defend", "selfish_herd": "together",
    "stotting": "escape", "playing_dead": "escape", "group_vigilance": "together",
    "eyespot_display": "defend", "mobbing": "attack", "distraction_display": "defend",
    # communication
    "pheromones": "reproduce", "substrate_vibration": "together", "colour_signals": "reproduce",
    "electric_signals": "together", "scent_marking": "home", "stridulation": "reproduce",
    "light_signals": "reproduce", "display_postures": "rival", "waggle_dance": "fed",
    "vocal_communication": "together", "facial_expressions": "together", "learned_song": "reproduce",
    "alarm_calls": "defend", "infrasound": "together", "gestures": "together", "duets": "together",
    "referential_calls": "defend", "whale_song": "reproduce", "language": "together",
    # foraging
    "scavenging": "fed", "active_predation": "eat", "patch_foraging": "explore",
    "pursuit_hunting": "eat", "ambush_hunting": "eat", "plant_feeding": "fed",
    "food_caching": "hunger", "silk_traps": "build", "omnivory_node": "fed", "stalking": "eat",
    "nectar_feeding_node": "fed", "fruit_eating": "forest", "fungus_farming": "build",
    "grass_grazing": "plains", "tool_use": "eat", "persistence_hunting": "move_land",
    "pack_hunting": "kill",
    # maintenance
    "moulting_behaviour": "live", "basking": "rest", "antenna_grooming": "rest", "scratching": "rest",
    "cleaning_stations": "together", "nest_sanitation": "home", "skin_shedding": "live",
    "shade_seeking": "dry", "wound_licking": "rest", "skin_rubbing": "rest", "preening": "rest",
    "huddling": "cold", "latrines": "home", "self_medication": "poison", "panting": "dry",
    "anting": "forest", "mud_wallowing": "fresh", "dust_bathing": "dry", "bathing": "fresh",
    # migration
    "light_following": "move", "home_range": "found", "facing_current": "move_water",
    "vertical_migration": "move_water", "land_excursions": "shore", "seasonal_migration": "away",
    "sun_compass": "explore", "landmark_maps": "explore", "mass_dispersal": "explore",
    "natal_homing": "home", "path_integration": "explore", "star_navigation": "away",
    "rafting": "shore", "nomadic_herds": "plains", "altitudinal_migration": "move_rough",
    "ballooning": "explore", "magnetic_navigation": "away", "ocean_migration": "move_water",
    # nest building: building its bioworks (a reef, a mound, a web, a nest...)
    "tube_building": "build", "burrow_systems": "build", "reef_building": "build",
    "rock_boring": "build", "burrow_nests": "build", "silk_shelters": "build",
    "termite_mounds": "build", "dam_building": "build", "provisioned_cells": "build",
    "nesting": "build", "mud_nests": "build", "incubation": "reproduce", "nest_defence": "defend",
    "woven_nests": "build", "paper_nests": "build", "wax_combs": "build", "bubble_nests": "build",
    "colonial_nesting": "groups", "bowers": "build",
    # reproductive
    "synchronised_spawning": "reproduce", "egg_sites": "reproduce", "mate_guarding": "reproduce",
    "egg_guarding": "defend", "sperm_competition": "reproduce", "courtship": "reproduce",
    "mouthbrooding": "reproduce", "feeding_young": "fed", "female_choice": "reproduce",
    "nuptial_gifts": "eat", "courtship_dance": "reproduce", "pair_bonds": "together",
    "biparental_care": "reproduce", "brood_parasitism": "reproduce", "leks": "groups",
    "alloparenting": "together", "teaching": "together",
    # resting
    "daily_rhythm": "rest", "shelter_resting": "rest", "sleep": "rest", "mucus_cocoon": "dry",
    "nocturnal_refuge": "rest", "roosting": "rest", "crepuscular_activity": "move",
    "winter_dens": "cold", "deep_sleep": "rest", "hanging_roost": "rest",
    "communal_roosts": "together", "sleeping_nests": "build", "dreaming_sleep": "rest",
    "half_brain_sleep": "move", "rafting_rest": "together", "sentinels": "defend",
    "sleeping_on_the_wing": "move",
    # social
    "schooling": "together", "kin_recognition": "together", "family_groups": "reproduce",
    "herding": "together", "cooperative_breeding": "reproduce", "eusociality": "groups",
    "creches": "reproduce", "mixed_species_flocks": "together", "social_hierarchy": "rival",
    "castes": "groups", "coalitions": "attack", "social_grooming": "together",
    "superorganism": "groups", "fission_fusion": "together", "reciprocal_altruism": "together",
    "matriarchs": "groups", "traditions": "home", "large_societies": "groups",
}


def count(kind, cost):
    if kind == "groups":
        return 2 + round(cost / 6)  # groups alive at once: 3 for the first items, up to 5 or 6
    return max(1, round(cost * KIND[kind]))


def main():
    unknown = [k for k in TASKS.values() if k not in KIND] + [w[2] for w in WITH.values() if w[2] not in KIND]
    if unknown:
        raise SystemExit(f"unknown kinds: {sorted(set(unknown))}")
    seen = set()
    for tree in ("morphology", "ethology"):
        path = DATA / f"{tree}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        missing = []
        for node in data["nodes"]:
            seen.add(node["id"])
            if node.get("cost", 0) <= 0:
                node.pop("task", None)
                continue
            kind = TASKS.get(node["id"])
            if kind is None:
                missing.append(node["id"])
                continue
            if node["id"] in WITH:
                kind, what, fallback = WITH[node["id"]]
                n = 1 if kind == "item" else count(kind, node["cost"])
                node["task"] = {"kind": kind, "count": n, "what": what, "or": fallback}
            else:
                node["task"] = {"kind": kind, "count": count(kind, node["cost"])}
        if missing:
            raise SystemExit(f"{tree}: no task for {missing}")
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    stale = sorted((set(TASKS) | set(WITH)) - seen)
    if stale:
        raise SystemExit(f"tasks for unknown items: {stale}")


if __name__ == "__main__":
    main()
