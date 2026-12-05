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
    # moving about (tiles); after a hard pass, few items still ask for plain moving
    "move": 3.0, "move_land": 2.5, "move_water": 2.5, "move_rough": 1.4, "shore": 0.7, "explore": 2.0,
    # fights
    "attack": 0.8, "kill": 0.35, "eat": 0.6, "defend": 0.7, "escape": 0.6, "subdue": 0.45,
    "rival": 0.6, "hurt": 0.9, "poison": 0.5,
    # turns lived by its groups (each group each turn)
    "live": 3.0, "fed": 2.0, "hunger": 0.5, "rest": 1.0, "together": 1.8, "home": 2.0, "away": 1.8,
    "water": 2.0, "fresh": 1.4, "land": 2.0, "cold": 1.2, "dry": 1.2, "plains": 1.5, "forest": 1.4,
    # life events
    "reproduce": 0.6, "groups": 0.0, "build": 0.3, "found": 0.15, "action": 0.7,
    # with what (WITH): an item (once), turns by plants or a place, uses of an action
    "item": 0.0, "plants": 1.4, "place": 1.4, "use": 0.6,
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
    "filter_apparatus": ("plants", ALGAE + ["Haptophyte alga", "Prasinophyte"], "hunger"),
    "gizzard": ("plants", LAND_PLANTS + ALGAE, "hunger"),
    "waggle_dance": ("plants", ["Flowering plant"], "groups"),
    "gill_salt_cells": ("place", ["Coast"], "hurt"),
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
    "nerve_cords": "escape", "chemoreceptors": "eat", "cephalisation": "eat", "ganglia": "attack",
    "compound_eyes": "attack", "dorsal_nerve_cord": "escape", "giant_axons": "escape",
    "three_part_brain": "kill", "camera_eyes": "attack", "lateral_line_organ": "escape",
    "myelin": "escape", "cerebellum": "move_rough", "electroreceptors": "eat", "pallium": "kill",
    "eardrums": "escape", "large_brain": "kill",              # an expensive organ needs rich food
    "neocortex": "groups", "echolocating_ears": "attack", "prefrontal_cortex": "together",
    "electric_organs": "subdue",
    # circulatory
    "pulsing_vessel": "hurt", "open_circulation": "hurt", "closed_circulation": "attack",
    "haemocyanin": "cold",                                   # copper blood works in cold, thin water
    "haemoglobin": "hurt", "two_chambered_heart": "rival", "three_hearts": "eat",
    "capillaries": "hurt", "accessory_hearts": "defend", "red_blood_cells": "rival",
    "hepatic_portal": "poison", "three_chambered_heart": "shore", "blood_clotting": "defend",
    "four_chambered_heart": "kill", "coronary_arteries": "rival",
    "countercurrent_exchange": "cold", "high_blood_pressure": "move_rough",
    "diving_reflex": "eat", "myoglobin_stores": "eat",
    # digestive
    "through_gut": "hunger", "filter_apparatus": "fed", "radula": "fed", "mandibles": "attack",
    "gizzard": "fed", "venom_glands": "subdue", "jaws": "attack", "gastroliths": "fed",
    "acid_stomach": "eat", "teeth": "attack", "spiral_valve": "eat", "tooth_replacement": "attack",
    "hindgut_fermentation": "fed", "differentiated_teeth": "eat", "beak": "fed",
    "rumen": "hunger",                                       # gets by on poor food
    "dental_batteries": "fed", "cusped_molars": "eat", "secondary_palate": "eat",
    # endocrine
    "neurosecretory_cells": "reproduce", "insulin_signalling": "hunger", "diapause": "hunger",
    "moulting_hormone": "hurt", "pituitary": "reproduce", "pineal_clock": "reproduce",
    "antifreeze_proteins": "cold", "stress_hormones": "defend", "thyroid": "groups",
    "sex_hormones": "reproduce", "juvenile_hormone": "reproduce", "prolactin": "reproduce",
    "aestivation": "dry", "metamorphosis_hormones": "reproduce", "raised_metabolism": "cold",
    "oxytocin_bonding": "together", "endothermy_node": "cold", "brown_fat": "cold",
    "torpor": "hunger", "hibernation_node": "cold",
    # excretory
    "osmoconformity": "hurt", "nephridia": "poison", "flame_cells": "fresh",
    "antennal_glands": "hurt", "ammonia_excretion": "poison", "pronephros": "fresh",
    "malpighian_tubules": "dry", "detox_liver": "poison", "gill_salt_cells": "water",
    "glomerular_kidney": "fresh", "water_saving_rectum": "dry", "rectal_gland": "hunger",
    "urea_cycle": "dry", "urinary_bladder": "dry", "metanephros": "dry", "salt_glands": "water",
    "uric_acid": "dry", "loop_of_henle": "dry", "desert_kidneys": "dry",
    # immune: wounds, poison and infection lived through
    "antimicrobial_peptides": "hurt", "pattern_receptors": "hurt", "encapsulation": "hurt",
    "variable_receptors": "hurt", "complement": "hurt", "melanisation": "defend",
    "inflammation": "defend", "fever": "poison", "adaptive_immunity": "hurt", "thymus": "poison",
    "antibodies": "hurt", "spleen": "defend", "mhc": "reproduce",  # mates chosen by their MHC
    "immune_memory": "hurt", "lymphatic_system": "poison", "bone_marrow": "defend",
    "maternal_antibodies": "reproduce", "lymph_nodes": "hurt", "germinal_centres": "hurt",
    # integument
    "mucus_coat": "defend", "chitin_cuticle": "defend", "chromatophores": "escape",
    "dermal_armour": "defend", "keratin_scales": "dry", "warning_colours": "defend",
    "countershading": "escape", "chemical_spray": "defend", "waterproof_cuticle": "land",
    "spines": "defend", "bioluminescence": "water", "placoid_scales": "defend",
    "toxic_skin": "defend", "osteoderms": "defend", "protofeathers": "cold",
    "fur_and_glands": "cold", "horns": "rival", "ink_cloud": "escape", "mimicry": "escape",
    "quills": "defend", "feathers": "cold", "sweat_glands": "dry",
    "blubber": "hunger",                                     # a store against lean times
    "structural_colour": "reproduce",
    # locomotor
    "muscle_bands": "escape", "segmentation": "escape", "coelom": "defend", "tail_weapons": "defend",
    "gliding": "move_rough", "exoskeleton": "defend", "notochord": "escape",
    "jointed_limbs": "attack", "myomeres": "escape", "vertebral_column": "rival",
    "terrestrial_legs": "shore", "tail_fin": "eat", "endochondral_bone": "hurt",
    "insect_wings": "explore", "paired_fins": "escape",
    "weight_bearing_girdles": "fresh",                      # lobe fins in shallow fresh water
    "hollow_bones": "move_rough", "lobe_fins": "fresh", "digits": "shore",
    "upright_stance": "kill", "feathered_wings": "move_rough",
    # respiratory
    "gills": "escape", "tracheae": "shore", "pharyngeal_slits": "hunger", "book_gills": "escape",
    "spiracles": "shore", "gill_arches": "eat", "book_lungs": "shore", "plastron_gill": "fresh",
    "gill_cover": "escape", "lungs": "fresh",                # gulping air in stagnant fresh water
    "throat_pumping": "shore", "swim_bladder": "escape", "larynx": "together",
    "labyrinth_organ": "fresh", "rib_breathing": "rival", "diaphragm": "rival",
    "air_sacs": "move_rough", "turbinates": "cold", "syrinx": "reproduce",
    # reproductive
    "budding": "reproduce", "planktonic_larvae": "reproduce", "yolky_eggs": "reproduce",
    "hermaphroditism": "reproduce", "regeneration_node": "hurt", "spermatophores": "reproduce",
    "internal_fertilisation": "reproduce", "parthenogenesis": "reproduce", "egg_cases": "reproduce",
    "aquatic_larvae": "fresh", "complete_metamorphosis": "reproduce", "colonial_living": "groups",
    "live_birth": "reproduce", "claspers": "reproduce", "amniotic_egg": "reproduce",
    "hard_eggshell": "dry", "temperature_sex": "reproduce", "mammary_glands": "reproduce",
    "pouch": "reproduce", "placenta": "reproduce", "long_childhood": "together",

    # ------------------------------------------------------------ Behaviors (ethology)
    # agonistic
    "retreat": "escape", "overgrowth_fights": "defend", "threat_display": "action",
    "territoriality": "rival", "siblicide": "reproduce", "food_stealing": "attack",
    "submission": "defend", "ritualised_fighting": "rival", "claw_duels": "rival",
    "rival_assessment": "rival", "dear_enemy": "rival", "border_patrols": "kill",
    "winner_effect": "kill", "male_combat": "rival", "harems": "groups", "head_butting": "rival",
    "antler_tournaments": "rival", "rutting_season": "reproduce", "infanticide": "kill",
    # antipredator
    "hiding": "escape", "burrowing_escape": "escape", "rolling_up": "defend", "autotomy": "escape",
    "startle_escape": "escape", "freezing": "defend", "selfish_herd": "together",
    "stotting": "escape", "playing_dead": "escape", "group_vigilance": "together",
    "eyespot_display": "defend", "mobbing": "attack", "distraction_display": "defend",
    # communication
    "pheromones": "reproduce", "substrate_vibration": "together", "colour_signals": "reproduce",
    "electric_signals": "together", "scent_marking": "rival", "stridulation": "reproduce",
    "light_signals": "reproduce", "display_postures": "rival", "waggle_dance": "fed",
    "vocal_communication": "together", "facial_expressions": "together", "learned_song": "reproduce",
    "alarm_calls": "defend", "infrasound": "together", "gestures": "together", "duets": "together",
    "referential_calls": "defend", "whale_song": "reproduce", "language": "together",
    # foraging
    "scavenging": "hunger", "active_predation": "eat", "patch_foraging": "away",
    "pursuit_hunting": "eat", "ambush_hunting": "eat", "plant_feeding": "fed",
    "food_caching": "hunger", "silk_traps": "build", "omnivory_node": "eat", "stalking": "eat",
    "nectar_feeding_node": "fed", "fruit_eating": "forest", "fungus_farming": "build",
    "grass_grazing": "plains", "tool_use": "eat", "persistence_hunting": "kill",
    "pack_hunting": "kill",
    # maintenance
    "moulting_behaviour": "live", "basking": "cold", "antenna_grooming": "poison", "scratching": "poison",
    "cleaning_stations": "together", "nest_sanitation": "build",
    "shade_seeking": "dry", "wound_licking": "hurt", "skin_rubbing": "poison", "preening": "rest",
    "huddling": "cold", "latrines": "groups", "self_medication": "poison", "panting": "dry",
    "anting": "forest", "mud_wallowing": "fresh", "dust_bathing": "dry", "bathing": "fresh",
    # migration
    "light_following": "escape", "home_range": "found", "facing_current": "move_water",
    "vertical_migration": "escape", "land_excursions": "shore", "seasonal_migration": "away",
    "sun_compass": "explore", "landmark_maps": "explore", "mass_dispersal": "groups",
    "natal_homing": "home", "path_integration": "away", "star_navigation": "away",
    "rafting": "shore", "nomadic_herds": "plains", "altitudinal_migration": "move_rough",
    "ballooning": "away", "magnetic_navigation": "away", "ocean_migration": "away",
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
    "mouthbrooding": "reproduce", "feeding_young": "reproduce", "female_choice": "reproduce",
    "nuptial_gifts": "eat", "courtship_dance": "reproduce", "pair_bonds": "together",
    "biparental_care": "reproduce", "brood_parasitism": "reproduce", "leks": "groups",
    "alloparenting": "together", "teaching": "together",
    # resting
    "daily_rhythm": "hunger", "shelter_resting": "rest", "sleep": "hurt", "mucus_cocoon": "dry",
    "nocturnal_refuge": "rest", "roosting": "together", "crepuscular_activity": "escape",
    "winter_dens": "cold", "deep_sleep": "hurt", "hanging_roost": "rest",
    "communal_roosts": "together", "sleeping_nests": "build", "dreaming_sleep": "together",
    "half_brain_sleep": "escape", "rafting_rest": "together", "sentinels": "defend",
    "sleeping_on_the_wing": "move",
    # social
    "schooling": "together", "kin_recognition": "together", "family_groups": "reproduce",
    "herding": "together", "cooperative_breeding": "reproduce", "eusociality": "groups",
    "creches": "reproduce", "mixed_species_flocks": "together", "social_hierarchy": "rival",
    "castes": "groups", "coalitions": "attack", "social_grooming": "together",
    "superorganism": "groups", "fission_fusion": "together", "reciprocal_altruism": "together",
    "matriarchs": "groups", "traditions": "groups", "large_societies": "groups",
}


def count(kind, cost):
    if kind == "groups":
        return 3 + round(cost / 4)  # groups alive at once: 4 for the first items, up to 8
    return max(3, round(cost * KIND[kind]))  # never a token task, even for the first items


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
