"""
Lays images out in a grid on one sheet, for comparing reference photos with model renders.
Runs in Blender (no other Python packages needed):

  blender --background --python sheet.py -- <out.png> <columns> <image> [<image> ...]

Each image is scaled to fit a 600 px cell (aspect kept) on a dark grey sheet, row by row. Put the
photos in the first row(s) and the renders from matching angles below them, in the same order,
so each photo sits above the render it should look like.
"""

import sys

import bpy
import numpy as np

CELL = 600


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, cols, paths = argv[0], int(argv[1]), argv[2:]
    rows = (len(paths) + cols - 1) // cols
    sheet = np.full((rows * CELL, cols * CELL, 4), 0.12, dtype=np.float32)
    sheet[..., 3] = 1.0
    for i, path in enumerate(paths):
        img = bpy.data.images.load(path)
        w, h = img.size
        k = CELL / max(w, h)
        nw, nh = max(1, int(w * k)), max(1, int(h * k))
        img.scale(nw, nh)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(nh, nw, 4)
        r, c = i // cols, i % cols
        y0 = (rows - 1 - r) * CELL + (CELL - nh) // 2  # Blender images start at the bottom row
        x0 = c * CELL + (CELL - nw) // 2
        sheet[y0:y0 + nh, x0:x0 + nw] = px
        bpy.data.images.remove(img)
    res = bpy.data.images.new("sheet", cols * CELL, rows * CELL, alpha=False)
    res.pixels = sheet.ravel()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    print(f"sheet {out}: {rows}x{cols}")


main()
