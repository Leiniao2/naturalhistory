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
        public bool hasCenters;        // false in saves from before more centers could be founded (the start cell is the one)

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
            return copy;
        }

        // The same player on a map still to be made: start cell and habitat centers chosen afresh
        public PlayerSetup ForNewMap()
        {
            var copy = Clone();
            copy.startCol = copy.startRow = -1;
            copy.centers = null;
            copy.hasCenters = false;
            return copy;
        }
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
        public List<HexCell> Centers { get; } = new();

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
                hasCenters     = true,
            };
            if (StartCell != null) (setup.startCol, setup.startRow) = StartCell.Coordinates.ToOffsetCoordinates();
            foreach (var c in Centers.Where(c => c != null))
            {
                var (col, row) = c.Coordinates.ToOffsetCoordinates();
                setup.centers.Add(col);
                setup.centers.Add(row);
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
