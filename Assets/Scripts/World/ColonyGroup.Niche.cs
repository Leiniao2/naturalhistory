using UnityEngine;

namespace NaturalHistory.World
{
    public partial class ColonyGroup
    {
        private Niche? niche;

        // The niche the group holds on its tile (see Niches): one group per niche per tile. Set by
        // SpeciesColonies when it takes the slot; it depends on the tile (land or water, plants).
        public Niche Niche
        {
            get => niche ??= Niches.Of(Definition, Cell);
            internal set => niche = value;
        }

        // The layer the group is in: its niche's. It keeps to it as it moves (NicheAt) until it
        // rises or sinks (SpeciesColonies.Shift).
        public MapLayer Layer => Niches.LayerOf(Niche);
        // The layer it holds its tile in, for sides and territory (Niches.HoldLayer)
        public MapLayer HoldLayer => Niches.HoldLayer(Layer, Cell);

        // The niche the group would take on `cell`: the one in its layer there, else its own there
        public Niche NicheAt(HexCell cell) => Niches.In(Definition, cell, Layer) ?? Niches.Of(Definition, cell);

        // The layer it can rise / sink to on its tile (null if none)
        public MapLayer? LayerAbove => Niches.Above(Layer) is MapLayer up && Niches.In(Definition, Cell, up) != null ? up : null;
        public MapLayer? LayerBelow => Niches.Below(Layer) is MapLayer down && Niches.In(Definition, Cell, down) != null ? down : null;

        // Back to its niche's spot on its tile after changing niche there
        internal void Resettle()
        {
            if (!IsBusy && Cell != null) transform.localPosition = Spot + Vector3.up * Cell.SurfaceHeight;
        }

        // Where on its tile the group stands (offset from the tile centre), so groups in different
        // niches of the same tile don't pile up on each other.
        private Vector3 Spot => Niches.Spot(Niche);

        // How far below its tile's surface the group is drawn: in the under view, seafloor dwellers
        // sit on the seabed and swimmers in the water column; in the sky view fliers rise above the
        // clouds (negative) (set by HexGrid.Under)
        public float DepthOffset { get; set; }
        // ...down on the seabed itself (under view, a water tile): its members follow the floor's
        // relief (HexGrid.UnderFloorAt) as the seabed's plants do, instead of the tile's one depth,
        // which left the flat ones (Tribrachidium, Dickinsonia...) under the floor where it rises
        public bool OnSeabed { get; set; }
    }
}
