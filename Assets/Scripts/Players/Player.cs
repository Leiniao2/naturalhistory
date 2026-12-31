using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Players
{
    // How a player is set up in the new-game screen, and how it is stored in a save.
    [Serializable]
    public class PlayerSetup
    {
        public string name;            // shown everywhere; defaults to the faction name
        public string faction;         // factions.json id
        public string primaryColor;    // colour band, hex
        public string secondaryColor;
        public bool human;
        public int startCol = -1;      // -1 = choose a start cell when the map is generated
        public int startRow = -1;
        public List<string> starters;  // the animals chosen to start with (StarterChoices); empty = picked for the player
        public List<int> centers;      // the player's habitat centers, column and row of each in turn (Player.Centers)
        public List<int> centerLayers; // ... and the layer of each (MapLayer; missing in older saves: the surface)
        public bool hasCenters;        // false in saves from before more centers could be founded (the start cell is the one)
        public List<string> centerBuilders; // ... and the species that founded each ("": the start center, or older saves: the first starter)
        public List<int> centerFounders; // ... and the player who founded each (Player.Index; missing in older saves: its owner)

        public static PlayerSetup For(FactionDefinition faction, bool human) => new()
        {
            name           = faction.displayName,
            faction        = faction.id,
            primaryColor   = faction.primaryColor,
            secondaryColor = faction.secondaryColor,
            human          = human,
        };

        public PlayerSetup Clone()
        {
            var copy = (PlayerSetup)MemberwiseClone();
            copy.starters = starters != null ? new List<string>(starters) : null;
            copy.centers  = centers != null ? new List<int>(centers) : null;
            copy.centerLayers = centerLayers != null ? new List<int>(centerLayers) : null;
            copy.centerFounders = centerFounders != null ? new List<int>(centerFounders) : null;
            copy.centerBuilders = centerBuilders != null ? new List<string>(centerBuilders) : null;
            return copy;
        }

        // The same player on a map still to be made: start cell and habitat centers chosen afresh
        public PlayerSetup ForNewMap()
        {
            var copy = Clone();
            copy.startCol = copy.startRow = -1;
            copy.centers = null;
            copy.centerLayers = null;
            copy.centerFounders = null;
            copy.centerBuilders = null;
            copy.hasCenters = false;
            return copy;
        }
    }

    // A habitat center's place: its tile and the layer of the map it is in (TerritoryManager). The
    // start center is on the surface (StartLayer), or the seabed for a start in the sea; a founded
    // one in the layer its founder lived in, so a tile can have a center in each layer.
    public readonly struct CenterSite : IEquatable<CenterSite>
    {
        public readonly HexCell Cell;
        public readonly MapLayer Layer;

        public CenterSite(HexCell cell, MapLayer layer) { Cell = cell; Layer = layer; }

        // The layer it holds: the surface of a sea before the Devonian is the seabed's (Niches.HoldLayer)
        public MapLayer HoldLayer => Niches.HoldLayer(Layer, Cell);

        public bool Equals(CenterSite o) => Cell == o.Cell && Layer == o.Layer;
        public override bool Equals(object o) => o is CenterSite c && Equals(c);
        public override int GetHashCode() => ((Cell != null ? Cell.GetHashCode() : 0) * 3) ^ (int)Layer;
    }

    // One of the 1–10 players on the map. Comparable to a civilization in Civ: the faction gives
    // the default name, colour band and iconic animals.
    public class Player
    {
        public int Index { get; }
        public string Name { get; }
        public FactionDefinition Faction { get; }
        public Color Primary { get; }
        public Color Secondary { get; }
        public bool IsHuman { get; }
        public HexCell StartCell { get; internal set; }
        public IReadOnlyList<string> Starters { get; } // chosen on the New Game screen; empty = picked for the player
        // Habitat centers (TerritoryManager): the start cell to begin with, more founded by the
        // player's animals, gone when a rival's animal walks in. Set when the map is made.
        public List<CenterSite> Centers { get; } = new();
        public const MapLayer StartLayer = MapLayer.Surface;
        // a start in the sea is a seabed center: from the Silurian the sea's surface is a layer of its
        // own (Niches.HoldLayer), and the game opens on the seabed with the animals there
        public CenterSite StartSite => new(StartCell, StartCell != null && StartCell.IsWater ? MapLayer.Under : StartLayer);
        // The start center is the player's cradle (TerritoryManager.CradleOf): a rival who holds it has
        // conquered them. Who founded each center the player holds, for those taken from another (Founder)
        public Dictionary<CenterSite, int> FoundedBy { get; } = new();
        // The species that founded each center (species id), for the camp it is drawn with (HabitatGrove);
        // the start center has none: its camp is the first starter's
        public Dictionary<CenterSite, string> Builders { get; } = new();
        public Data.SpeciesDefinition BuilderOf(CenterSite site)
        {
            if (Builders.TryGetValue(site, out var id) && !string.IsNullOrEmpty(id)) return Data.GameDataLoader.GetSpecies(id);
            return Starters.Select(Data.GameDataLoader.GetSpecies).FirstOrDefault(d => d != null);
        }
        public int Founder(CenterSite site) => FoundedBy.TryGetValue(site, out int i) ? i : Index;

        public Player(int index, PlayerSetup setup)
        {
            Index     = index;
            Faction   = GameDataLoader.GetFaction(setup.faction);
            Name      = string.IsNullOrWhiteSpace(setup.name) ? Faction?.displayName ?? $"Player {index + 1}" : setup.name.Trim();
            Primary   = ParseColor(setup.primaryColor, Faction?.primaryColor, Color.gray);
            Secondary = ParseColor(setup.secondaryColor, Faction?.secondaryColor, Color.white);
            IsHuman   = setup.human;
            Starters  = setup.starters?.ToList() ?? new List<string>();
        }

        public string FactionName => Loc.T(Faction?.displayName ?? "No faction");

        // An iconic animal is active once the game has reached its period
        public static bool IsActive(IconicAnimalDefinition animal)
        {
            if (!Enum.TryParse<GeologicalAge>(animal.age, out var age)) return false;
            var current = AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : GeologicalAge.Ediacaran;
            return age <= current;
        }

        public PlayerSetup ToSetup()
        {
            var setup = new PlayerSetup
            {
                name           = Name,
                faction        = Faction?.id,
                primaryColor   = "#" + ColorUtility.ToHtmlStringRGB(Primary),
                secondaryColor = "#" + ColorUtility.ToHtmlStringRGB(Secondary),
                human          = IsHuman,
                starters       = Starters.ToList(),
                centers        = new List<int>(),
                centerLayers   = new List<int>(),
                centerFounders = new List<int>(),
                centerBuilders = new List<string>(),
                hasCenters     = true,
            };
            if (StartCell != null) (setup.startCol, setup.startRow) = StartCell.Coordinates.ToOffsetCoordinates();
            foreach (var c in Centers.Where(c => c.Cell != null))
            {
                var (col, row) = c.Cell.Coordinates.ToOffsetCoordinates();
                setup.centers.Add(col);
                setup.centers.Add(row);
                setup.centerLayers.Add((int)c.Layer);
                setup.centerFounders.Add(Founder(c));
                setup.centerBuilders.Add(Builders.TryGetValue(c, out var bid) ? bid : "");
            }
            return setup;
        }

        private static Color ParseColor(string hex, string fallbackHex, Color fallback)
        {
            if (ColorUtility.TryParseHtmlString(hex, out var c)) return c;
            return ColorUtility.TryParseHtmlString(fallbackHex, out c) ? c : fallback;
        }
    }
}
