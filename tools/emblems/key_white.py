# Keys the white background out of Flow emblem JPGs: python key_white.py <in_dir> <out_dir> (needs pillow, numpy, scipy)
import sys, glob, os
import numpy as np
from PIL import Image
from scipy import ndimage
src, dst = sys.argv[1], sys.argv[2]
for f in sorted(glob.glob(os.path.join(src, '*.jpg'))):
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    # distance from white
    d = 255 - a.min(axis=2)
    near = d < 40
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # soft edge: background pixels get alpha from their distance to white, fade 1px band
    alpha = np.where(bg, np.clip((d - 8) / 32, 0, 1), 1.0)
    grown = ndimage.binary_dilation(~bg, iterations=2)
    alpha = np.where(grown, np.maximum(alpha, 0), 0)  # far background fully clear
    alpha = np.where(~bg, 1.0, alpha)
    # un-premultiply against white for the fringe so it doesn't leave a white halo
    rgb = a.copy()
    m = (alpha > 0) & (alpha < 1)
    for c in range(3):
        ch = rgb[..., c]
        ch[m] = np.clip((ch[m] - 255 * (1 - alpha[m])) / alpha[m], 0, 255)
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    # crop to badge and re-centre in a 1024 square
    bb = im.getbbox()
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    side = max(w, h)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.paste(im.crop(bb), ((side - w) // 2, (side - h) // 2))
    sq = sq.resize((1024, 1024), Image.LANCZOS)
    name = os.path.splitext(os.path.basename(f))[0]
    sq.save(os.path.join(dst, name + '.png'), optimize=True)
    print(name, bb, f'{bg.mean():.2f}')
