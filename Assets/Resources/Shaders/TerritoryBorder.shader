// Territory border bands (see TerritoryBorders.cs): unlit vertex colour with alpha, drawn over the
// tiles. No LightMode tag and plain UnityCG, so it renders in both the built-in pipeline and URP.
// Lives in Resources so it is included in builds and found by Resources.Load.
Shader "NaturalHistory/TerritoryBorder"
{
    Properties
    {
        // 0: plain (territory borders); 1: pulse the alpha (MapLensOverlay, one legend entry singled out)
        _Flash ("Flash", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            Offset -1, -1
            // not over the animals (they mark themselves 1, see MapFeature), so they stand on top of
            // the border even where it lies above them, as over the sea
            Stencil { Ref 1 Comp NotEqual }

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            struct appdata
            {
                float4 vertex : POSITION;
                fixed4 color  : COLOR;
            };

            struct v2f
            {
                float4 pos   : SV_POSITION;
                fixed4 color : COLOR;
            };

            float _Flash;

            v2f vert(appdata v)
            {
                v2f o;
                o.pos   = UnityObjectToClipPos(v.vertex);
                o.color = v.color;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                fixed4 c = i.color;
                if (_Flash > 0.5) c.a *= lerp(0.4, 1.0, 0.5 + 0.5 * sin(_Time.y * 6.0));
                return c;
            }
            ENDCG
        }
    }
}
