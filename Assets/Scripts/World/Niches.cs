using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;

namespace NaturalHistory.World
{
    // The slots an animal group can hold on a tile. Which ones a tile has depends on the layer and
    // on whether the tile is land or water; a niche holds one group, and groups in different niches
    // share the tile. A group is in one layer at a time: fliers, burrowers and air-breathers of
    // the water start in their own niche and rise or sink to the next layer (In, the unit panel's
    // Rise / Sink), so the surface's fliers and the sky's, the land's burrowers and the
    // underground's, the water's air-breathers and the sea surface's are separate groups.
    //  Surface: land tiles have Microbe, Herbivore, Carnivore and Scavenger, plus Pollinator from the
    //           Cretaceous on, where flowering plants grow; water tiles have the Sea surface (mountain
    //           tiles are land like any other: their animals live on the slopes, in the surface layer)
    //  Under:   land tiles have Underground; water tiles have Plankton, Filter feeder, Predator and
    //           Benthic, plus Grazer from the Jurassic on, where large seaweeds grow
    //  Sky:     the Air over every tile, for high fliers that have taken off (birds, pterosaurs,
    //           bats and a few migrant insects, from the Triassic on)
    public enum Niche
    {
        Microbe,      // land animals < 1 cm
        Herbivore,
        Carnivore,    // hunters, and parasites that live on their host
        Scavenger,    // carrion and detritus eaters
        Pollinator,   // nectar feeders, on tiles with flowering plants (Cretaceous on)
        SeaSurface,   // floating on the water: ducks, pelicans, Portuguese man o' war
        Underground,  // in the soil under land
        Plankton,     // water animals < 1 cm
        FilterFeeder,
        Predator,
        Benthic,      // living on the sea floor or lakebed
        Grazer,       // seaweed eaters, on tiles with large seaweeds (Jurassic on)
        Air,          // on the wing over a tile (fliers that have risen into the sky)
    }

    // Which layer the map shows (see UnderView)
    public enum MapLayer { Surface, Under, Sky }

    public static class Niches
    {
        public static readonly Niche[] All = (Niche[])Enum.GetValues(typeof(Niche));

        // Species groups that live in the soil
        private static readonly HashSet<string> SoilDwellers = new(StringComparer.OrdinalIgnoreCase) { "Annelid", "Early bilaterian" };

        // Sea animals that live on the seafloor rather than in open water (trilobites, lobopodians,
        // the Ediacaran biota)
        private static readonly HashSet<string> SeafloorDwellers = new(StringComparer.OrdinalIgnoreCase)
        {
            "Trilobite", "Arthropod", "Lobopodian", "Proarticulate", "Stem mollusc", "Rangeomorph", "Trilobozoan", "Tubular animal",
            "Parvancorinomorph", "King crab", "Spiny lobster", "Horseshoe crab", "Prawn", "Lobster",
        };

        private const float MicrobeCm = 1f;

        // The niche a species takes on a tile (on its usual kind of tile when `cell` is null)
        public static Niche Of(SpeciesDefinition def, HexCell cell)
        {
            if (def == null) return Niche.Herbivore;
            bool water = cell != null ? cell.IsWater : LivesOnlyInWater(def);
            var style = StyleOf(def);
            if (water)
            {
                if (style == ColonyStyle.Float || (IsFlyer(def) && style != ColonyStyle.Swim)) return Niche.SeaSurface; // on the water, or flying over it
                if (def.sizeCm < MicrobeCm) return Niche.Plankton;
                if (def.diet == "Filter feeder") return Niche.FilterFeeder;
                if (MainDiet(def) == Niche.Herbivore && GrazersOn(cell)) return Niche.Grazer;
                if (OnSeabed(def) || SoilDwellers.Contains(def.group ?? "") || MainDiet(def) is Niche.Scavenger or Niche.Herbivore) return Niche.Benthic;
                return Niche.Predator;
            }
            if (SoilDwellers.Contains(def.group ?? "")) return Niche.Underground;
            if (def.sizeCm < MicrobeCm) return Niche.Microbe;
            if (IsPollinator(def) && PollinatorsOn(cell)) return Niche.Pollinator;
            return MainDiet(def);
        }

        // Herbivore, Carnivore or Scavenger: what the species mostly lives on. Omnivores say so in
        // species.json "mainDiet"; parasites count as hunters; filter feeders on land (flamingos)
        // strain small animals.
        public static Niche MainDiet(SpeciesDefinition def)
        {
            var diet = def.diet == "Omnivore" && !string.IsNullOrEmpty(def.mainDiet) ? def.mainDiet : def.diet;
            return diet switch
            {
                "Herbivore" or "Omnivore" => Niche.Herbivore,
                "Scavenger" or "Detritivore" => Niche.Scavenger,
                _ => Niche.Carnivore,
            };
        }

        // The layer a niche belongs to
        public static MapLayer LayerOf(Niche niche) => niche switch
        {
            Niche.Underground or Niche.Plankton or Niche.FilterFeeder or Niche.Predator or Niche.Benthic or Niche.Grazer => MapLayer.Under,
            Niche.Air => MapLayer.Sky,
            _ => MapLayer.Surface,
        };

        // The layer a group in `layer` holds its tile in, for sides (one side a tile in each layer)
        // and territory (each layer has its own): its own, except that until the Silurian the sea's
        // surface and seabed are one, as the view shows them (UnderView.InLayer)
        public static MapLayer HoldLayer(MapLayer layer, HexCell cell) =>
            layer == MapLayer.Surface && cell != null && cell.IsWater && !UnderView.SurfaceOpen ? MapLayer.Under : layer;

        // ... and the layer `def` would hold `cell` in, placed there (its niche on the tile, Of)
        public static MapLayer HoldLayer(SpeciesDefinition def, HexCell cell) => HoldLayer(LayerOf(Of(def, cell)), cell);

        // The niches a tile has in a layer, in display order
        public static IEnumerable<Niche> On(HexCell cell, MapLayer layer)
        {
            if (cell == null) yield break;
            switch (layer)
            {
                case MapLayer.Surface when cell.IsWater:
                    yield return Niche.SeaSurface; break;
                case MapLayer.Surface:
                    yield return Niche.Microbe; yield return Niche.Herbivore; yield return Niche.Carnivore; yield return Niche.Scavenger;
                    if (PollinatorsOn(cell)) yield return Niche.Pollinator;
                    break;
                case MapLayer.Under when cell.IsWater:
                    yield return Niche.Plankton; yield return Niche.FilterFeeder; yield return Niche.Predator; yield return Niche.Benthic;
                    if (GrazersOn(cell)) yield return Niche.Grazer;
                    if (!UnderView.SurfaceOpen) yield return Niche.SeaSurface; // the surface can't be shown yet
                    break;
                case MapLayer.Under:
                    yield return Niche.Underground; break;
                case MapLayer.Sky when !UnderView.SkyViewOpen: break; // before the Triassic (for the view: the human's)
                case MapLayer.Sky:
                    yield return Niche.Air; break;
            }
        }

        // ---------- Moving between layers ----------

        // The niche a species takes on a tile in `layer`, or null if it can't be there: its own
        // niche's layer, or one it reaches by its tags: fliers rise from the surface (or the sea
        // surface) into the sky, air-breathers of the water come up to the sea surface, and
        // burrowers go down into the ground under land. Nothing reaches the surface or the sky
        // before the Silurian, nor the sky before the Triassic.
        // (`owner`: whose animal, for the realms that open the land and sky a period sooner)
        public static Niche? In(SpeciesDefinition def, HexCell cell, MapLayer layer, Players.Player owner = null)
        {
            var home = Of(def, cell);
            var at = LayerOf(home);
            if (layer == at) return home;
            if (def == null || cell == null || (layer != MapLayer.Under && !UnderView.LandOpenFor(owner))) return null;
            return layer switch
            {
                MapLayer.Sky when (IsFlyer(def) || IsGlider(def)) && UnderView.SkyOpenFor(owner) && (at == MapLayer.Surface || In(def, cell, MapLayer.Surface, owner) != null)
                    => Niche.Air,
                MapLayer.Surface when cell.IsWater && at == MapLayer.Under && IsSurfacer(def) => Niche.SeaSurface,
                MapLayer.Under when !cell.IsWater && at == MapLayer.Surface && IsBurrower(def) => Niche.Underground,
                _ => null,
            };
        }

        // The same for a group: its species' items may open more layers to it (TraitEffects):
        // underAccess down into the ground under land, skyAccess up into the sky, shallowSea out onto
        // the shallow sea (at its surface)
        public static Niche? In(ColonyGroup g, HexCell cell, MapLayer layer)
        {
            var def = g?.Definition;
            // the water under a swimmer is the water animals' own: a land or sky animal only gets down
            // to the bed of shallow water by diving (below), however it stands in the surface layer
            if (layer == MapLayer.Under && cell != null && cell.IsWater && Visitor(def))
                return TraitBonuses.Effects(g).dive && Swimmable(cell) ? Niche.Benthic : null;
            var n = In(def, cell, layer, g.Owner);
            if (n != null || def == null || cell == null) return n;
            if (layer != MapLayer.Under && !UnderView.LandOpenFor(g.Owner)) return null;
            var e = TraitBonuses.Effects(g);
            var at = LayerOf(Of(def, cell));
            bool onSurface = at == MapLayer.Surface || (e.swim && Swimmable(cell));
            return layer switch
            {
                MapLayer.Under when e.underAccess && !cell.IsWater && at == MapLayer.Surface && (!UnderView.Blocks(cell.Under) || Bioworks.DugUnder(cell)) => Niche.Underground, // (an ant nest or warren digs through)
                MapLayer.Sky when e.skyAccess && onSurface && UnderView.SkyOpenFor(g.Owner)
                    => Niche.Air,
                MapLayer.Surface when e.swim && Swimmable(cell) && !LivesOnlyInWater(def) => Niche.SeaSurface,
                MapLayer.Under when e.dive && Swimmable(cell) && Visitor(def) => Niche.Benthic, // down to the bed (and back up: Combat.BeginTurn)
                _ => null,
            };
        }

        // The sunlit shallow sea: salt water over a shallow seabed
        public static bool ShallowSea(HexCell cell) =>
            cell?.Terrain != null && cell.Terrain.kind == TerrainKind.SaltWater && cell.Under == UnderKind.Seabed;

        // The water a land animal can swim on (items' swim) and dive in (dive): the shallow sea along
        // the continental margin, and lakes. Never the open ocean or the deep seabed.
        public static bool Swimmable(HexCell cell) =>
            ShallowSea(cell) || (cell?.Terrain != null && cell.Terrain.kind == TerrainKind.FreshWater);

        // Animals that move about on land or in the air (map style Ground, Soar or Swarm) and are not
        // the water's own: in the water they are visitors, on its surface or, diving, on its bed
        public static bool Visitor(SpeciesDefinition def) =>
            def != null && !LivesOnlyInWater(def) && StyleOf(def) is ColonyStyle.Ground or ColonyStyle.Soar or ColonyStyle.Swarm;

        // A visitor that is on the bed of the water, down for the turn: it drowns (or is held under
        // for good) if it is still there when the turn ends, losing all its HP (Combat.BeginTurn)
        public static bool Submerged(ColonyGroup g) =>
            g != null && g.Layer == MapLayer.Under && g.Cell != null && g.Cell.IsWater && Visitor(g.Definition);

        // The layer above / below (null at the top / bottom)
        public static MapLayer? Above(MapLayer layer) => layer switch { MapLayer.Under => MapLayer.Surface, MapLayer.Surface => MapLayer.Sky, _ => null };
        public static MapLayer? Below(MapLayer layer) => layer switch { MapLayer.Sky => MapLayer.Surface, MapLayer.Surface => MapLayer.Under, _ => null };

        // ---------- Tags: animals that can go into another layer than their niche's ----------

        // Fliers (species.json tag "Flyer", or soaring/swarming, or a good flier by its genes): can rise into the sky
        public static bool IsFlyer(SpeciesDefinition def) =>
            HasTag(def, "Flyer") || StyleOf(def) is ColonyStyle.Soar or ColonyStyle.Swarm || Gene(def, "flight_capability") >= 0.4f;

        // ... that fly high and far: birds, pterosaurs and bats, and the insects that migrate on the
        // high winds (HighMigrants). Other insects fly low, in the still air near the ground and
        // plants: they can be carried up into the sky, but are only blown about there (WindBorne)
        public static bool IsHighFlyer(SpeciesDefinition def)
        {
            if (def == null || !IsFlyer(def)) return false;
            if (HighMigrants.Contains(def.id ?? "")) return true;
            var tags = EvolutionData.TagsOf(def);
            return System.Linq.Enumerable.Contains(tags, "Bird") || System.Linq.Enumerable.Contains(tags, "Pterosaur") || System.Linq.Enumerable.Contains(tags, "Bat");
        }
        // monarchs ride the winds a kilometre and more up on their way to Mexico
        private static readonly HashSet<string> HighMigrants = new() { "monarch_butterfly" };

        private static bool IsInsect(SpeciesDefinition def) => System.Linq.Enumerable.Contains(EvolutionData.TagsOf(def), "Insect") && !HighMigrants.Contains(def.id ?? "");

        // Gliders (species.json mapGlide: weigeltisaurids, Icarosaurus, Volaticotherium, flying lizards): rise into the sky too
        public static bool IsGlider(SpeciesDefinition def) => def != null && def.mapGlide;

        // Up in the sky but only blown about there: insects (but the high-wind migrants) can rise into
        // it, yet not move about in it
        public static bool WindBorne(SpeciesDefinition def) => def != null && IsInsect(def);

        // Up in the sky without wings to stay there: insects blown about, and gliders and ballooners
        // (a glide or a silk thread, not flight) that must come down again by the end of the turn:
        // one still up there when it ends loses all its HP (Combat.BeginTurn)
        public static bool Stranded(ColonyGroup g) =>
            g != null && g.Layer == MapLayer.Sky && g.Definition != null && (WindBorne(g.Definition) || IsGlider(g.Definition) || !IsFlyer(g.Definition));

        // Air-breathers of the water that come up to the surface (tag "Surfacer", or water tetrapods):
        // whales, turtles, crocodiles, otters, the platypus; flying fish by tag
        public static bool IsSurfacer(SpeciesDefinition def) =>
            HasTag(def, "Surfacer") || (LivesInWater(def) && System.Linq.Enumerable.Contains(EvolutionData.TagsOf(def), "Tetrapod") && StyleOf(def) != ColonyStyle.Float);

        // Land animals that dig or go into burrows (tag "Burrower", or by their genes): rats, ants, termites
        public static bool IsBurrower(SpeciesDefinition def) =>
            HasTag(def, "Burrower") || (!LivesOnlyInWater(def) && def.diet != "Parasite" && Gene(def, "burrowing") >= 0.5f);

        // Nectar feeders (tag "Pollinator", or by their genes): bees, butterflies, hummingbirds
        public static bool IsPollinator(SpeciesDefinition def) => HasTag(def, "Pollinator") || Gene(def, "nectar_feeding") >= 0.5f;

        // ---------- Niches that need plants ----------

        // Flowering plants (and so pollinators) from the Cretaceous on
        public static bool PollinatorsOn(HexCell cell)
        {
            if (cell == null || cell.IsWater || Age < GeologicalAge.Cretaceous) return false;
            foreach (var p in cell.Plants) if (IsFlowering(p)) return true;
            return false;
        }

        // Large seaweeds (and so grazers) from the Jurassic on
        public static bool GrazersOn(HexCell cell)
        {
            if (cell == null || !cell.IsWater || Age < GeologicalAge.Jurassic) return false;
            foreach (var p in cell.UnderPlants) if (IsSeaweed(p)) return true;
            return false;
        }

        private static readonly HashSet<string> FloweringGroups = new(StringComparer.OrdinalIgnoreCase) { "Flowering plant", "Grass", "Palm", "Sedge", "Cactus" };
        public static bool IsFlowering(PlantDefinition p) => p != null && FloweringGroups.Contains(p.group ?? "");

        // Medium and large algae: not crusts, mats, stromatolites or calcified microbes
        private static readonly HashSet<string> SeaweedForms = new(StringComparer.OrdinalIgnoreCase)
            { "Algae", "Kelp", "SeaLettuce", "Ribbon", "Fan", "Feather", "Grape", "Bubble", "Fingers", "Tubes", "Tuft", "Whorl", "Rosette", "Wineglass", "Cushion" };
        public static bool IsSeaweed(PlantDefinition p) =>
            p != null && p.group != null && p.group.IndexOf("alga", StringComparison.OrdinalIgnoreCase) >= 0 && SeaweedForms.Contains(p.form ?? "");

        private static GeologicalAge Age => HexGrid.Instance != null ? HexGrid.Instance.DisplayedAge : GeologicalAge.Quaternary;

        // ---------- Helpers ----------

        // Sessile and bottom-living animals of the water (sponges, corals, urchins, trilobites…):
        // they live on the seabed or lakebed, not in caves or rock
        public static bool OnSeabed(SpeciesDefinition def)
        {
            if (def == null || !LivesOnlyInWater(def)) return false;
            return StyleOf(def) == ColonyStyle.Fixed || SoilDwellers.Contains(def.group ?? "") || SeafloorDwellers.Contains(def.group ?? "");
        }

        // Soil animals under land: they can't get into solid bedrock
        public static bool InSoil(SpeciesDefinition def) => def != null && SoilDwellers.Contains(def.group ?? "") && !LivesOnlyInWater(def);

        public static bool LivesOnlyInWater(SpeciesDefinition def)
        {
            if (def.habitats == null || def.habitats.Count == 0) return false;
            foreach (var h in def.habitats)
                if (h != nameof(TerrainKind.SaltWater) && h != nameof(TerrainKind.FreshWater)) return false;
            return true;
        }

        private static bool LivesInWater(SpeciesDefinition def) =>
            def.habitats != null && (def.habitats.Contains(nameof(TerrainKind.SaltWater)) || def.habitats.Contains(nameof(TerrainKind.FreshWater)));

        private static ColonyStyle StyleOf(SpeciesDefinition def) =>
            Enum.TryParse(def.mapStyle, true, out ColonyStyle style) ? style : ColonyStyle.Drift;

        private static bool HasTag(SpeciesDefinition def, string tag) =>
            def.tags != null && def.tags.Exists(t => string.Equals(t, tag, StringComparison.OrdinalIgnoreCase));

        private static float Gene(SpeciesDefinition def, string gene)
        {
            if (def.genes != null) foreach (var g in def.genes) if (g.gene == gene) return g.expression;
            return 0f;
        }

        // Each niche's spot on a tile (offset from the centre, in cells), so groups sharing a tile
        // stand apart; big animals keep near the middle.
        public static Vector3 Spot(Niche niche) => niche switch
        {
            Niche.Microbe or Niche.Plankton     => new Vector3(-0.30f, 0f,  0.20f),
            Niche.Herbivore or Niche.FilterFeeder => new Vector3( 0.30f, 0f,  0.20f),
            Niche.Carnivore or Niche.Predator   => new Vector3(-0.22f, 0f, -0.26f),
            Niche.Scavenger or Niche.Benthic    => new Vector3( 0.12f, 0f, -0.12f),
            Niche.Pollinator or Niche.Grazer    => new Vector3( 0.05f, 0f,  0.38f),
            _                                   => Vector3.zero,
        };

        // bounds: with the size limit of the size-bound niches ("Microbes (<1 cm)")
        public static string Name(Niche niche, bool bounds = true) => Loc.T(niche switch
        {
            Niche.Microbe      => bounds ? "Microbes (<1 cm)" : "Microbes",
            Niche.Herbivore    => "Herbivores",
            Niche.Carnivore    => "Carnivores",
            Niche.Scavenger    => "Scavengers",
            Niche.Pollinator   => "Pollinators",
            Niche.SeaSurface   => "Sea surface",
            Niche.Underground  => "Underground",
            Niche.Plankton     => bounds ? "Plankton (<1 cm)" : "Plankton",
            Niche.FilterFeeder => "Filter feeders",
            Niche.Predator     => "Predators",
            Niche.Benthic      => "Bottom dwellers",
            Niche.Grazer       => "Grazers",
            Niche.Air          => "Air",
            _                  => niche.ToString(),
        });

        // Microbes and plankton: hidden on a selected tile unless they are all it has
        public static bool IsTiny(Niche niche) => niche is Niche.Microbe or Niche.Plankton;
    }
}
