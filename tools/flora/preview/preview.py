#!/usr/bin/env python3
"""Renders a plant, alga or fungus exactly as the game's C# mesh code builds it, without Unity.

    python3 tools/flora/preview/preview.py <mode> <plant id[,...]> <out.png> [--seed N] [--count N]
                                           [--views quarter,side,top] [--res 900] [--zoom 1.0]

Modes (see Harness.cs):
  specimen  several individuals of one plant side by side (MapFeatureMeshes.CreateSpecimen,
            the encyclopedia/specimen build) - the best view for judging the shape
  stand     a forest tile: "canopy[,climber[,understory]]" ids (CreatePlantStand)
  ground    an open-ground tile of a ground plant (CreatePlantGround)
  host      a host tree with a climber on it: "host,climber"
  under     a seabed / lakebed / cave tile of an under plant (CreateUnderDetail)
Views: quarter (25 deg up, from the front-left), side, front, top, low; written <out>_<view>.png.
Prints the triangle count (budget it against neighbouring plants of the same layer).

How it works: compiles Assets/Scripts/World's plant mesh files (FILES below) with a stand-in for
the UnityEngine types (UnityStub.cs) into a .NET program (cached in tools/flora/preview/.build,
rebuilt when a source changes), dumps the mesh to PLY with its vertex colours, and renders it
with Blender's workbench (render_ply.py), flat lit: colours look darker than in the game.
If the build fails because a plant file now uses a Unity API the stub lacks, add it to
UnityStub.cs; if it needs a new file, add the file to FILES.
"""
import glob, hashlib, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WORLD = os.path.join(ROOT, "Assets", "Scripts", "World")
BUILD = os.path.join(HERE, ".build")
UNITY = os.environ.get("UNITY_EDITOR", "/Applications/Unity/Hub/Editor/6000.5.10f1/Unity.app")
DOTNET_DIR = os.path.join(UNITY, "Contents", "Resources", "Scripting", "DotNetSdk")
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
FILES = ["UnderFlora", "BurntMeshes", "HerbShapes", "MapFeatureMeshes", "PlantSpecimens", "GeothermalMeshes",
         "PlantShapes", "ClimberShapes", "EarlyPlantShapes", "UnderMeshes", "UnderFloraForms", "EraFloraMeshes",
         "VolcanoMeshes", "VolcanoField", "PlantFlowers", "KarstMeshes", "PlantLooks", "PlantShapesExtra", "LandFungi",
         "PlantCatalog", "EarlyTrees", "LandformMeshes", "PlantShapesFine", "PlantShapesSpecies", "PlantShapesGround",
         "PlantShapesUnder", "PlantSpanCalibration", "HabitatCamp"]
VIEWS = {"quarter": (25, -30), "side": (5, -90), "front": (5, 0), "top": (80, -30), "low": (8, -40)}


def opt(name, default):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def build():
    os.makedirs(BUILD, exist_ok=True)
    srcs = [os.path.join(WORLD, f + ".cs") for f in FILES]
    srcs = [s for s in srcs if os.path.exists(s)]
    own = [os.path.join(HERE, f) for f in ("UnityStub.cs", "ProjStub.cs", "Harness.cs")]
    key = hashlib.sha1("".join(open(s, encoding="utf-8").read() for s in srcs + own).encode()).hexdigest()
    exe = os.path.join(BUILD, "flora.dll")
    stamp = os.path.join(BUILD, "stamp")
    if os.path.exists(exe) and os.path.exists(stamp) and open(stamp).read() == key:
        return exe
    files = []
    for s in srcs:
        if os.path.basename(s) == "EarlyTrees.cs":
            # its private Needle() clashes with another partial's in this flat build: rename it
            text = re.sub(r"\bNeedle\(", "NeedleX(", open(s, encoding="utf-8").read())
            s = os.path.join(BUILD, "EarlyTrees_copy.cs")
            open(s, "w", encoding="utf-8").write(text)
        files.append(s)
    sdk = sorted(glob.glob(os.path.join(DOTNET_DIR, "sdk", "*", "Roslyn", "bincore", "csc.dll")))[-1]
    ref = sorted(glob.glob(os.path.join(DOTNET_DIR, "packs", "Microsoft.NETCore.App.Ref", "*", "ref", "net8.0")))[-1]
    rsp = os.path.join(BUILD, "build.rsp")
    with open(rsp, "w") as f:
        f.write("-target:exe -nologo -langversion:latest -nowarn:CS0162,CS0219,CS0414,CS0649,CS0169,CS8632\n")
        for dll in sorted(glob.glob(os.path.join(ref, "*.dll"))):
            f.write(f'-r:"{dll}"\n')
        f.write(f'-out:"{exe}"\n')
        for s in own + files:
            f.write(f'"{s}"\n')
    r = subprocess.run([os.path.join(DOTNET_DIR, "dotnet"), sdk, "@" + rsp], capture_output=True, text=True)
    errs = [l for l in r.stdout.splitlines() if " error " in l]
    if r.returncode != 0 or errs:
        sys.exit("build failed:\n" + "\n".join(errs[:30] or r.stdout.splitlines()[-30:]))
    with open(os.path.join(BUILD, "flora.runtimeconfig.json"), "w") as f:
        f.write('{ "runtimeOptions": { "tfm": "net8.0", "framework": { "name": "Microsoft.NETCore.App", "version": "8.0.0" } } }\n')
    open(stamp, "w").write(key)
    return exe


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    mode, ids, out = sys.argv[1], sys.argv[2], sys.argv[3]
    seed, count = opt("--seed", "1"), opt("--count", "3")
    exe = build()
    base = os.path.splitext(os.path.abspath(out))[0]
    os.makedirs(os.path.dirname(base), exist_ok=True)
    ply = base + ".ply"
    args = [os.path.join(DOTNET_DIR, "dotnet"), "exec", "--runtimeconfig",
            os.path.join(BUILD, "flora.runtimeconfig.json"), exe, mode, ids, seed]
    if mode == "specimen":
        args.append(count)
    r = subprocess.run(args + [ply], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout.strip())
    if r.returncode != 0:
        sys.exit(r.stderr.strip()[-3000:])
    for v in opt("--views", "quarter").split(","):
        elev, azim = VIEWS[v]
        png = f"{base}_{v}.png"
        subprocess.run([BLENDER, "--background", "--python", os.path.join(HERE, "render_ply.py"), "--",
                        ply, png, str(elev), str(azim), opt("--res", "900"), opt("--zoom", "1.0")],
                       capture_output=True, text=True)
        print(png if os.path.exists(png) else f"render failed: {png}")


if __name__ == "__main__":
    main()
