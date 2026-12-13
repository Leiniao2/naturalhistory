"""Packs PNGs into one Windows .ico (each size stored as PNG, as Windows Vista and later read it).

Usage: python3 tools/logo/make_ico.py out.ico in16.png in32.png in48.png in256.png
"""
import struct, sys

def size_of(png):
    """Width and height from a PNG's IHDR."""
    assert png[:8] == b'\x89PNG\r\n\x1a\n', 'not a PNG'
    return struct.unpack('>II', png[16:24])

out, ins = sys.argv[1], sys.argv[2:]
pngs = [open(p, 'rb').read() for p in ins]
header = struct.pack('<HHH', 0, 1, len(pngs))
entries, offset = b'', 6 + 16 * len(pngs)
for png in pngs:
    w, h = size_of(png)
    entries += struct.pack('<BBBBHHII', w % 256, h % 256, 0, 0, 1, 32, len(png), offset)  # 256 is stored as 0
    offset += len(png)
open(out, 'wb').write(header + entries + b''.join(pngs))
print(out, [size_of(p)[0] for p in pngs])
