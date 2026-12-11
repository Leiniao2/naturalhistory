// Minimal stand-in for the UnityEngine types the map-feature mesh code uses, so it can run under
// plain .NET and dump meshes to OBJ for a Blender preview.
using System;
using System.Collections.Generic;

namespace UnityEngine
{
    public struct Vector2
    {
        public float x, y;
        public Vector2(float x, float y) { this.x = x; this.y = y; }
        public static Vector2 zero => new(0, 0);
        public static Vector2 one => new(1, 1);
        public static Vector2 up => new(0, 1);
        public float magnitude => MathF.Sqrt(x * x + y * y);
        public float sqrMagnitude => x * x + y * y;
        public Vector2 normalized { get { float m = magnitude; return m > 1e-5f ? new(x / m, y / m) : zero; } }
        public static Vector2 operator +(Vector2 a, Vector2 b) => new(a.x + b.x, a.y + b.y);
        public static Vector2 operator -(Vector2 a, Vector2 b) => new(a.x - b.x, a.y - b.y);
        public static Vector2 operator -(Vector2 a) => new(-a.x, -a.y);
        public static Vector2 operator *(Vector2 a, float k) => new(a.x * k, a.y * k);
        public static Vector2 operator *(float k, Vector2 a) => new(a.x * k, a.y * k);
        public static Vector2 operator /(Vector2 a, float k) => new(a.x / k, a.y / k);
        public static float Dot(Vector2 a, Vector2 b) => a.x * b.x + a.y * b.y;
        public static Vector2 Lerp(Vector2 a, Vector2 b, float t) { t = Mathf.Clamp01(t); return a + (b - a) * t; }
        public static float Distance(Vector2 a, Vector2 b) => (a - b).magnitude;
        public static Vector2 Min(Vector2 a, Vector2 b) => new(MathF.Min(a.x, b.x), MathF.Min(a.y, b.y));
        public static Vector2 Max(Vector2 a, Vector2 b) => new(MathF.Max(a.x, b.x), MathF.Max(a.y, b.y));
        public static implicit operator Vector3(Vector2 v) => new(v.x, v.y, 0);
        public static implicit operator Vector2(Vector3 v) => new(v.x, v.y);
        public static bool operator ==(Vector2 a, Vector2 b) => (a - b).sqrMagnitude < 1e-10f;
        public static bool operator !=(Vector2 a, Vector2 b) => !(a == b);
        public override bool Equals(object o) => o is Vector2 v && v == this;
        public override int GetHashCode() => x.GetHashCode() ^ y.GetHashCode();
        public float this[int i] { get => i == 0 ? x : y; set { if (i == 0) x = value; else y = value; } }
    }

    public struct Vector4
    {
        public float x, y, z, w;
        public Vector4(float x, float y, float z, float w) { this.x = x; this.y = y; this.z = z; this.w = w; }
        public static implicit operator Vector4(Color c) => new(c.r, c.g, c.b, c.a);
    }

    public struct Vector3
    {
        public float x, y, z;
        public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
        public Vector3(float x, float y) { this.x = x; this.y = y; z = 0; }
        public static Vector3 zero => new(0, 0, 0);
        public static Vector3 one => new(1, 1, 1);
        public static Vector3 up => new(0, 1, 0);
        public static Vector3 down => new(0, -1, 0);
        public static Vector3 right => new(1, 0, 0);
        public static Vector3 left => new(-1, 0, 0);
        public static Vector3 forward => new(0, 0, 1);
        public static Vector3 back => new(0, 0, -1);
        public float magnitude => MathF.Sqrt(x * x + y * y + z * z);
        public float sqrMagnitude => x * x + y * y + z * z;
        public Vector3 normalized { get { float m = magnitude; return m > 1e-5f ? new(x / m, y / m, z / m) : zero; } }
        public void Normalize() => this = normalized;
        public static Vector3 operator +(Vector3 a, Vector3 b) => new(a.x + b.x, a.y + b.y, a.z + b.z);
        public static Vector3 operator -(Vector3 a, Vector3 b) => new(a.x - b.x, a.y - b.y, a.z - b.z);
        public static Vector3 operator -(Vector3 a) => new(-a.x, -a.y, -a.z);
        public static Vector3 operator *(Vector3 a, float k) => new(a.x * k, a.y * k, a.z * k);
        public static Vector3 operator *(float k, Vector3 a) => new(a.x * k, a.y * k, a.z * k);
        public static Vector3 operator /(Vector3 a, float k) => new(a.x / k, a.y / k, a.z / k);
        public static bool operator ==(Vector3 a, Vector3 b) => (a - b).sqrMagnitude < 1e-10f;
        public static bool operator !=(Vector3 a, Vector3 b) => !(a == b);
        public override bool Equals(object o) => o is Vector3 v && v == this;
        public override int GetHashCode() => x.GetHashCode() ^ y.GetHashCode() ^ z.GetHashCode();
        public static float Dot(Vector3 a, Vector3 b) => a.x * b.x + a.y * b.y + a.z * b.z;
        public static Vector3 Cross(Vector3 a, Vector3 b) => new(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
        public static Vector3 Lerp(Vector3 a, Vector3 b, float t) { t = Mathf.Clamp01(t); return a + (b - a) * t; }
        public static Vector3 LerpUnclamped(Vector3 a, Vector3 b, float t) => a + (b - a) * t;
        public static Vector3 Scale(Vector3 a, Vector3 b) => new(a.x * b.x, a.y * b.y, a.z * b.z);
        public static float Distance(Vector3 a, Vector3 b) => (a - b).magnitude;
        public static Vector3 Normalize(Vector3 v) => v.normalized;
        public static Vector3 ProjectOnPlane(Vector3 v, Vector3 n) { float s = Dot(n, n); return s < 1e-12f ? v : v - n * (Dot(v, n) / s); }
        public static Vector3 Project(Vector3 v, Vector3 n) { float s = Dot(n, n); return s < 1e-12f ? zero : n * (Dot(v, n) / s); }
        public static float Angle(Vector3 a, Vector3 b) { float d = MathF.Sqrt(a.sqrMagnitude * b.sqrMagnitude); return d < 1e-15f ? 0 : MathF.Acos(Mathf.Clamp(Dot(a, b) / d, -1, 1)) * Mathf.Rad2Deg; }
        public static Vector3 Min(Vector3 a, Vector3 b) => new(MathF.Min(a.x, b.x), MathF.Min(a.y, b.y), MathF.Min(a.z, b.z));
        public static Vector3 Max(Vector3 a, Vector3 b) => new(MathF.Max(a.x, b.x), MathF.Max(a.y, b.y), MathF.Max(a.z, b.z));
        public static Vector3 Slerp(Vector3 a, Vector3 b, float t) => Lerp(a, b, t);
        public float this[int i] { get => i == 0 ? x : i == 1 ? y : z; set { if (i == 0) x = value; else if (i == 1) y = value; else z = value; } }
        public override string ToString() => $"({x:F3}, {y:F3}, {z:F3})";
    }

    public struct Quaternion
    {
        public float x, y, z, w;
        public Quaternion(float x, float y, float z, float w) { this.x = x; this.y = y; this.z = z; this.w = w; }
        public static Quaternion identity => new(0, 0, 0, 1);
        public static Quaternion AngleAxis(float deg, Vector3 axis)
        {
            axis = axis.normalized; float h = deg * Mathf.Deg2Rad * 0.5f, s = MathF.Sin(h);
            return new(axis.x * s, axis.y * s, axis.z * s, MathF.Cos(h));
        }
        // Unity: Z, then X, then Y
        public static Quaternion Euler(float x, float y, float z) => AngleAxis(y, Vector3.up) * AngleAxis(x, Vector3.right) * AngleAxis(z, Vector3.forward);
        public static Quaternion Euler(Vector3 e) => Euler(e.x, e.y, e.z);
        public static Quaternion operator *(Quaternion a, Quaternion b) => new(
            a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
            a.w * b.y + a.y * b.w + a.z * b.x - a.x * b.z,
            a.w * b.z + a.z * b.w + a.x * b.y - a.y * b.x,
            a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z);
        public static Vector3 operator *(Quaternion q, Vector3 v)
        {
            var u = new Vector3(q.x, q.y, q.z);
            var t = Vector3.Cross(u, v) * 2f;
            return v + t * q.w + Vector3.Cross(u, t);
        }
        public static Quaternion Inverse(Quaternion q) => new(-q.x, -q.y, -q.z, q.w);
        public static Quaternion FromToRotation(Vector3 a, Vector3 b)
        {
            a = a.normalized; b = b.normalized;
            float d = Vector3.Dot(a, b);
            if (d > 0.999999f) return identity;
            if (d < -0.999999f)
            {
                var ax = Vector3.Cross(Vector3.right, a); if (ax.sqrMagnitude < 1e-6f) ax = Vector3.Cross(Vector3.up, a);
                return AngleAxis(180f, ax);
            }
            var c = Vector3.Cross(a, b);
            var q = new Quaternion(c.x, c.y, c.z, 1f + d);
            float m = MathF.Sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
            return new(q.x / m, q.y / m, q.z / m, q.w / m);
        }
        public static Quaternion LookRotation(Vector3 fwd) => LookRotation(fwd, Vector3.up);
        public static Quaternion LookRotation(Vector3 fwd, Vector3 up)
        {
            fwd = fwd.normalized;
            var right = Vector3.Cross(up, fwd); if (right.sqrMagnitude < 1e-8f) right = Vector3.Cross(Vector3.right, fwd);
            right = right.normalized; up = Vector3.Cross(fwd, right);
            float m00 = right.x, m01 = up.x, m02 = fwd.x, m10 = right.y, m11 = up.y, m12 = fwd.y, m20 = right.z, m21 = up.z, m22 = fwd.z;
            float tr = m00 + m11 + m22;
            if (tr > 0) { float s = MathF.Sqrt(tr + 1) * 2; return new((m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, 0.25f * s); }
            if (m00 > m11 && m00 > m22) { float s = MathF.Sqrt(1 + m00 - m11 - m22) * 2; return new(0.25f * s, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s); }
            if (m11 > m22) { float s = MathF.Sqrt(1 + m11 - m00 - m22) * 2; return new((m01 + m10) / s, 0.25f * s, (m12 + m21) / s, (m02 - m20) / s); }
            { float s = MathF.Sqrt(1 + m22 - m00 - m11) * 2; return new((m02 + m20) / s, (m12 + m21) / s, 0.25f * s, (m10 - m01) / s); }
        }
    }

    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b, float a = 1f) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static Color white => new(1, 1, 1);
        public static Color black => new(0, 0, 0);
        public static Color clear => new(0, 0, 0, 0);
        public static Color gray => new(0.5f, 0.5f, 0.5f);
        public static Color red => new(1, 0, 0);
        public float grayscale => 0.299f * r + 0.587f * g + 0.114f * b;
        public float maxColorComponent => MathF.Max(r, MathF.Max(g, b));
        public static Color operator *(Color c, float k) => new(c.r * k, c.g * k, c.b * k, c.a * k);
        public static Color operator *(float k, Color c) => c * k;
        public static Color operator /(Color c, float k) => new(c.r / k, c.g / k, c.b / k, c.a / k);
        public static Color operator *(Color a, Color b) => new(a.r * b.r, a.g * b.g, a.b * b.b, a.a * b.a);
        public static Color operator +(Color a, Color b) => new(a.r + b.r, a.g + b.g, a.b + b.b, a.a + b.a);
        public static Color operator -(Color a, Color b) => new(a.r - b.r, a.g - b.g, a.b - b.b, a.a - b.a);
        public static Color Lerp(Color a, Color b, float t) { t = Mathf.Clamp01(t); return a + (b - a) * t; }
        public static bool operator ==(Color a, Color b) => a.r == b.r && a.g == b.g && a.b == b.b && a.a == b.a;
        public static bool operator !=(Color a, Color b) => !(a == b);
        public override bool Equals(object o) => o is Color c && c == this;
        public override int GetHashCode() => r.GetHashCode();
        public static void RGBToHSV(Color c, out float h, out float s, out float v)
        {
            float max = MathF.Max(c.r, MathF.Max(c.g, c.b)), min = MathF.Min(c.r, MathF.Min(c.g, c.b)), d = max - min;
            v = max; s = max > 0 ? d / max : 0; h = 0;
            if (d > 0) { if (max == c.r) h = ((c.g - c.b) / d) % 6; else if (max == c.g) h = (c.b - c.r) / d + 2; else h = (c.r - c.g) / d + 4; h /= 6; if (h < 0) h += 1; }
        }
        public static Color HSVToRGB(float h, float s, float v)
        {
            h = (h % 1 + 1) % 1 * 6; int i = (int)h; float f = h - i, p = v * (1 - s), q = v * (1 - s * f), t = v * (1 - s * (1 - f));
            return i switch { 0 => new(v, t, p), 1 => new(q, v, p), 2 => new(p, v, t), 3 => new(p, q, v), 4 => new(t, p, v), _ => new(v, p, q) };
        }
    }

    public struct Color32 { public byte r, g, b, a; }

    public static class ColorUtility
    {
        public static bool TryParseHtmlString(string s, out Color c)
        {
            c = Color.white;
            if (string.IsNullOrEmpty(s) || s[0] != '#' || (s.Length != 7 && s.Length != 9)) return false;
            try
            {
                float H(int i) => Convert.ToInt32(s.Substring(i, 2), 16) / 255f;
                c = new Color(H(1), H(3), H(5), s.Length == 9 ? H(7) : 1f);
                return true;
            }
            catch { return false; }
        }
    }

    public static class Mathf
    {
        public const float PI = MathF.PI, Deg2Rad = MathF.PI / 180f, Rad2Deg = 180f / MathF.PI, Epsilon = 1e-45f, Infinity = float.PositiveInfinity;
        public static float Sin(float a) => MathF.Sin(a);
        public static float Cos(float a) => MathF.Cos(a);
        public static float Tan(float a) => MathF.Tan(a);
        public static float Atan(float a) => MathF.Atan(a);
        public static float Atan2(float y, float x) => MathF.Atan2(y, x);
        public static float Acos(float a) => MathF.Acos(a);
        public static float Asin(float a) => MathF.Asin(a);
        public static float Sqrt(float a) => MathF.Sqrt(a);
        public static float Pow(float a, float b) => MathF.Pow(a, b);
        public static float Exp(float a) => MathF.Exp(a);
        public static float Log(float a) => MathF.Log(a);
        public static float Abs(float a) => MathF.Abs(a);
        public static int Abs(int a) => Math.Abs(a);
        public static float Sign(float a) => a >= 0 ? 1f : -1f;
        public static float Max(float a, float b) => MathF.Max(a, b);
        public static float Min(float a, float b) => MathF.Min(a, b);
        public static float Max(params float[] v) { float m = v[0]; foreach (var x in v) m = MathF.Max(m, x); return m; }
        public static float Min(params float[] v) { float m = v[0]; foreach (var x in v) m = MathF.Min(m, x); return m; }
        public static int Max(int a, int b) => Math.Max(a, b);
        public static int Min(int a, int b) => Math.Min(a, b);
        public static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
        public static int Clamp(int v, int a, int b) => v < a ? a : v > b ? b : v;
        public static float Clamp01(float v) => Clamp(v, 0, 1);
        public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t);
        public static float LerpUnclamped(float a, float b, float t) => a + (b - a) * t;
        public static float InverseLerp(float a, float b, float v) => a != b ? Clamp01((v - a) / (b - a)) : 0f;
        public static float SmoothStep(float a, float b, float t) { t = Clamp01(t); t = -2f * t * t * t + 3f * t * t; return b * t + a * (1f - t); }
        public static int RoundToInt(float a) => (int)MathF.Round(a, MidpointRounding.ToEven);
        public static int FloorToInt(float a) => (int)MathF.Floor(a);
        public static int CeilToInt(float a) => (int)MathF.Ceiling(a);
        public static float Round(float a) => MathF.Round(a, MidpointRounding.ToEven);
        public static float Floor(float a) => MathF.Floor(a);
        public static float Ceil(float a) => MathF.Ceiling(a);
        public static float Repeat(float t, float l) => Clamp(t - MathF.Floor(t / l) * l, 0f, l);
        public static float PingPong(float t, float l) { t = Repeat(t, l * 2f); return l - MathF.Abs(t - l); }
        public static float DeltaAngle(float a, float b) { float d = Repeat(b - a, 360f); if (d > 180f) d -= 360f; return d; }
        public static bool Approximately(float a, float b) => MathF.Abs(b - a) < MathF.Max(1e-6f * MathF.Max(MathF.Abs(a), MathF.Abs(b)), 1e-45f * 8f);
        public static float PerlinNoise(float x, float y)
        {
            static float Fade(float t) => t * t * t * (t * (t * 6 - 15) + 10);
            static float Grad(int h, float x, float y) { h &= 7; float u = h < 4 ? x : y, v = h < 4 ? y : x; return ((h & 1) != 0 ? -u : u) + ((h & 2) != 0 ? -2f * v : 2f * v); }
            static int Hash(int i) { unchecked { i = (i << 13) ^ i; return (i * (i * i * 15731 + 789221) + 1376312589) & 0x7fffffff; } }
            int xi = (int)MathF.Floor(x), yi = (int)MathF.Floor(y);
            float xf = x - xi, yf = y - yi, u = Fade(xf), v = Fade(yf);
            int H(int a, int b) => Hash(a * 57 + b * 131);
            float n00 = Grad(H(xi, yi), xf, yf), n10 = Grad(H(xi + 1, yi), xf - 1, yf), n01 = Grad(H(xi, yi + 1), xf, yf - 1), n11 = Grad(H(xi + 1, yi + 1), xf - 1, yf - 1);
            float r = LerpUnclamped(LerpUnclamped(n00, n10, u), LerpUnclamped(n01, n11, u), v);
            return Clamp01(0.5f + r * 0.35f);
        }
    }

    public struct Bounds
    {
        public Vector3 center, size;
        public Vector3 min => center - size * 0.5f;
        public Vector3 max => center + size * 0.5f;
        public Vector3 extents => size * 0.5f;
    }

    public class Object { public string name; }
    public class TextAsset : Object { public string text = ""; }

    public class Mesh : Object
    {
        public Rendering.IndexFormat indexFormat;
        public List<Vector3> V = new(), N = new();
        public List<Color> C = new();
        public List<int> T = new();
        public Bounds bounds;
        public Vector3[] vertices => V.ToArray();
        public int vertexCount => V.Count;
        public void SetVertices(List<Vector3> v) => V = new(v);
        public void SetNormals(List<Vector3> n) => N = new(n);
        public void SetColors(List<Color> c) => C = new(c);
        public void SetUVs(int ch, Vector2[] uv) { }
        public void SetUVs(int ch, List<Vector2> uv) { }
        public void SetTriangles(List<int> t, int sub) => T = new(t);
        public void RecalculateBounds()
        {
            if (V.Count == 0) return;
            Vector3 lo = V[0], hi = V[0];
            foreach (var p in V) { lo = Vector3.Min(lo, p); hi = Vector3.Max(hi, p); }
            bounds = new Bounds { center = (lo + hi) * 0.5f, size = hi - lo };
        }
        public void RecalculateNormals() { }
    }

    public static class Debug
    {
        public static void Log(object o) => Console.Error.WriteLine(o);
        public static void LogWarning(object o) => Console.Error.WriteLine(o);
        public static void LogError(object o) => Console.Error.WriteLine(o);
    }

    public static class Resources
    {
        public static string Root = "";
        public static T Load<T>(string path) where T : Object
        {
            if (typeof(T) != typeof(TextAsset)) return null;
            var f = System.IO.Path.Combine(Root, path + ".json");
            return System.IO.File.Exists(f) ? new TextAsset { text = System.IO.File.ReadAllText(f) } as T : null;
        }
    }

    public static class JsonUtility
    {
        public static T FromJson<T>(string s) => System.Text.Json.JsonSerializer.Deserialize<T>(s, new System.Text.Json.JsonSerializerOptions { IncludeFields = true });
    }

    public class SerializeField : Attribute { }
}

namespace UnityEngine.Rendering
{
    public enum IndexFormat { UInt16, UInt32 }
}
namespace UnityEngine
{
    public static class Shader
    {
        public static void SetGlobalVectorArray(string n, Vector4[] v) { }
        public static void SetGlobalVector(string n, Vector4 v) { }
    }
}
