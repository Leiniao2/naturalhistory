using System.Collections.Generic;
using NaturalHistory.Players;
using NaturalHistory.World;

namespace NaturalHistory.Territory
{
    // A player's home range: a named center hex and its 6 neighbours, which always belong to the
    // player. More hexes are claimed by the player's colonies, each its own (see TerritoryManager).
    public class HabitatCenter
    {
        public Player Owner { get; }
        public CenterSite Site { get; }
        public HexCell Cell => Site.Cell;
        public MapLayer Layer => Site.HoldLayer; // the layer it is in (another layer of its tile can have a center of its own)
        public IReadOnlyList<HexCell> Core { get; } // Cell and its neighbours (two rings with vast_heartland, TerritoryManager)
        public string Name { get; }

        public HabitatCenter(Player owner, CenterSite site, IReadOnlyList<HexCell> core, string name)
        {
            Owner = owner;
            Site  = site;
            Core  = core;
            Name  = name;
        }
    }
}
