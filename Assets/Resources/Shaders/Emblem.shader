// Faction emblems over the habitat centers (see Players/PlayerMarker.cs): the emblem texture times
// the vertex colour and _Color, cut to a round medallion (_Round = 1), so a square picture on a plain
// background still reads as a badge. Unlit with alpha, depth tested but not written, so trees and
// hills in front hide it and the badge's own parts layer by render queue. No LightMode tag and plain
// UnityCG, so it renders in both the built-in pipeline and URP. Lives in Resources so it is included
// in builds and found by Resources.Load.
Shader "NaturalHistory/Emblem"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Color", Color) = (1, 1, 1, 1)
        _Round ("Round", Float) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }

        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_ST;
            fixed4 _Color;
            float _Round;

            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };

            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.color = v.color * _Color;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv) * i.color;
                if (_Round > 0.5)
                {
                    float d = length(i.uv - 0.5) * 2.0;
                    c.a *= 1.0 - smoothstep(0.97, 1.0, d); // soft rim, no jaggies
                }
                return c;
            }
            ENDCG
        }
    }
}
