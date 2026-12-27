"""Shared helpers for the asset generators (Python 3 + Pillow + numpy).

    rgb555(r, g, b)                      -> GBA colour word
    pal_words(palette_rgb_list)          -> list[int] of GBA colours
    quantize_rgba(img, ncolors)          -> (palette[ncolors] as (r,g,b), idx HxW uint8); idx 0 = transparent
    image_to_tiles4(idx, w, h)           -> bytes, 8x8 tiles row-major, 4bpp (32 B/tile)
    image_to_tiles8(idx, w, h)           -> bytes, 8x8 tiles row-major, 8bpp (64 B/tile)
    lz77(data)                           -> bytes in BIOS LZ77 format (SWI 0x11/0x12), 4-byte padded,
                                            VRAM-safe (displacement >= 2)
    lz77_decompress(blob)                -> bytes (round-trip check)
    dedupe_tiles4(tiles_bytes)           -> (unique_tiles_bytes, entries[u16]) with H/V flip reuse
    Emitter                              -> collects C arrays/structs and writes src/gen/<name>.{c,h}
"""
import os
import struct

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "src", "gen")


# ---------------------------------------------------------------- colour
def rgb555(r, g, b):
    return ((r >> 3) & 31) | (((g >> 3) & 31) << 5) | (((b >> 3) & 31) << 10)


def pal_words(pal):
    return [rgb555(*c[:3]) for c in pal]


def quantize_rgba(img, ncolors=16, transparent=True):
    """Quantize an RGBA image to <= ncolors (index 0 reserved for transparent when `transparent`).

    Returns (palette list of ncolors (r,g,b), indices uint8 [h][w]).  Colours are snapped to the
    GBA's 5 bits/channel first so the preview equals what the hardware shows.
    """
    img = img.convert("RGBA")
    a = np.array(img)
    a[..., :3] = (a[..., :3] >> 3) << 3
    a[..., :3] |= a[..., :3] >> 5
    alpha = a[..., 3] >= 128
    opaque = Image.fromarray(a[..., :3], "RGB")
    n = ncolors - 1 if transparent else ncolors
    q = opaque.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    qp = q.getpalette()[: 3 * n]
    idx = np.array(q, dtype=np.uint8)
    pal = [(0, 0, 0)] if transparent else []
    pal += [tuple(qp[i * 3: i * 3 + 3]) for i in range(len(qp) // 3)]
    while len(pal) < ncolors:
        pal.append((0, 0, 0))
    if transparent:
        idx = np.where(alpha, idx + 1, 0).astype(np.uint8)
    return pal, idx


# ---------------------------------------------------------------- tiles
def image_to_tiles4(idx, w=None, h=None):
    idx = np.asarray(idx, dtype=np.uint8)
    h, w = idx.shape
    assert w % 8 == 0 and h % 8 == 0, (w, h)
    out = bytearray()
    for ty in range(h // 8):
        for tx in range(w // 8):
            t = idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            assert t.max() < 16
            for y in range(8):
                for x in range(0, 8, 2):
                    out.append(int(t[y, x]) | (int(t[y, x + 1]) << 4))
    return bytes(out)


def image_to_tiles8(idx, w=None, h=None):
    idx = np.asarray(idx, dtype=np.uint8)
    h, w = idx.shape
    assert w % 8 == 0 and h % 8 == 0
    out = bytearray()
    for ty in range(h // 8):
        for tx in range(w // 8):
            out += idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].tobytes()
    return bytes(out)


def sprite_tiles4(idx):
    """Alias: for 1D-mapped OBJ the sprite's tiles are exactly image_to_tiles4 (row-major)."""
    return image_to_tiles4(idx)


def _flip4(tile, hflip, vflip):
    rows = [tile[i * 4:(i + 1) * 4] for i in range(8)]
    out = []
    for r in rows:
        px = []
        for b in r:
            px += [b & 15, b >> 4]
        if hflip:
            px.reverse()
        out.append(px)
    if vflip:
        out.reverse()
    res = bytearray()
    for px in out:
        for x in range(0, 8, 2):
            res.append(px[x] | (px[x + 1] << 4))
    return bytes(res)


def dedupe_tiles4(tiles, first_blank=True):
    """Dedupe 32-byte tiles allowing flips. Returns (unique bytes, entries) where entries[i] is a GBA
    tilemap word *without* palette bits: tile index | hflip<<10 | vflip<<11.  If first_blank, tile 0
    of the output is an all-zero tile."""
    n = len(tiles) // 32
    uniq = []
    seen = {}
    if first_blank:
        z = bytes(32)
        uniq.append(z)
        seen[z] = (0, 0, 0)
    entries = []
    for i in range(n):
        t = tiles[i * 32:(i + 1) * 32]
        if t in seen:
            k, hf, vf = seen[t]
        else:
            k = len(uniq)
            uniq.append(t)
            for hf in (0, 1):
                for vf in (0, 1):
                    seen.setdefault(_flip4(t, hf, vf), (k, hf, vf))
            k, hf, vf = k, 0, 0
        entries.append(k | (hf << 10) | (vf << 11))
    return b"".join(uniq), entries


# ---------------------------------------------------------------- LZ77 (BIOS)
def lz77(data, vram_safe=True):
    """BIOS LZ77 (type 0x10).  Flags MSB first, 1 = (len-3)<<4 | disp_hi, disp_lo; len 3..18,
    disp 1..4096 (stored disp-1).  vram_safe: never emit disp==1 (VRAM variant writes halfwords)."""
    data = bytes(data)
    n = len(data)
    out = bytearray(struct.pack("<I", (n << 8) | 0x10))
    min_disp = 2 if vram_safe else 1
    heads = {}
    i = 0
    flags_pos = None
    flag_bit = 0
    while i < n:
        if flag_bit == 0:
            flags_pos = len(out)
            out.append(0)
        best_len = 0
        best_disp = 0
        if i + 3 <= n:
            key = data[i:i + 3]
            cands = heads.get(key, ())
            for j in reversed(cands[-48:]):
                d = i - j
                if d > 4096:
                    break
                if d < min_disp:
                    continue
                l = 3
                while l < 18 and i + l < n and data[j + l] == data[i + l]:
                    l += 1
                if l > best_len:
                    best_len, best_disp = l, d
                    if l == 18:
                        break
        if best_len >= 3:
            out[flags_pos] |= 0x80 >> flag_bit
            out.append(((best_len - 3) << 4) | ((best_disp - 1) >> 8))
            out.append((best_disp - 1) & 0xFF)
            adv = best_len
        else:
            out.append(data[i])
            adv = 1
        for k in range(i, min(i + adv, n - 2)):
            heads.setdefault(data[k:k + 3], []).append(k)
        i += adv
        flag_bit = (flag_bit + 1) & 7
    while len(out) % 4:
        out.append(0)
    return bytes(out)


def lz77_decompress(blob):
    assert blob[0] == 0x10
    size = int.from_bytes(blob[1:4], "little")
    out = bytearray()
    p = 4
    while len(out) < size:
        flags = blob[p]
        p += 1
        for b in range(8):
            if len(out) >= size:
                break
            if flags & (0x80 >> b):
                l = (blob[p] >> 4) + 3
                d = (((blob[p] & 15) << 8) | blob[p + 1]) + 1
                p += 2
                for _ in range(l):
                    out.append(out[-d])
            else:
                out.append(blob[p])
                p += 1
    return bytes(out[:size])


# ---------------------------------------------------------------- C emitter
class Emitter:
    """Collect const arrays and write src/gen/<name>.c + .h.

        e = Emitter("chars")
        e.array("u32", "shulk_gfx", words)        # extern const u32 shulk_gfx[N]; in header
        e.raw_c("const SpriteSheet spr_shulk = { ... };")   # free-form; e.raw_h("extern ...;")
        e.write()
    """

    def __init__(self, name, includes=("gba.h",)):
        self.name = name
        self.includes = list(includes)
        self.c = []
        self.h = []

    def array(self, ctype, ident, values, align4=True, section=None):
        n = len(values)
        attr = " __attribute__((aligned(4)))" if align4 else ""
        sec = f' __attribute__((section("{section}")))' if section else ""
        body = []
        line = []
        for v in values:
            line.append(str(int(v)))
            if len(line) == 16:
                body.append(",".join(line))
                line = []
        if line:
            body.append(",".join(line))
        self.c.append(f"const {ctype} {ident}[{n}]{attr}{sec} = {{\n" + ",\n".join(body) + "\n};\n")
        self.h.append(f"extern const {ctype} {ident}[{n}];")

    def blob(self, ident, data, section=None):
        """Emit raw bytes as a u32 array (little-endian), padded to 4 bytes.  Defines <ident>_size."""
        data = bytes(data) + bytes((-len(data)) % 4)
        words = struct.unpack("<%dI" % (len(data) // 4), data)
        self.array("u32", ident, [w for w in words], section=section)

    def raw_c(self, text):
        self.c.append(text + "\n")

    def raw_h(self, text):
        self.h.append(text)

    def write(self):
        os.makedirs(GEN, exist_ok=True)
        guard = f"GEN_{self.name.upper()}_H"
        inc = "".join(f'#include "{i}"\n' for i in self.includes)
        with open(os.path.join(GEN, self.name + ".h"), "w", newline="\n") as f:
            f.write(f"/* GENERATED by tools - do not edit */\n#ifndef {guard}\n#define {guard}\n{inc}\n")
            f.write("\n".join(self.h) + f"\n\n#endif\n")
        with open(os.path.join(GEN, self.name + ".c"), "w", newline="\n") as f:
            f.write(f'/* GENERATED by tools - do not edit */\n{inc}#include "{self.name}.h"\n\n')
            f.write("\n".join(self.c))


def preview_sheet(images, path, scale=4, bg=(255, 0, 255), cols=8, pad=2):
    """Save a contact sheet of PIL images for eyeballing."""
    if not images:
        return
    w = max(i.width for i in images)
    h = max(i.height for i in images)
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + pad) + pad), bg)
    for k, im in enumerate(images):
        sheet.paste(im.convert("RGBA"), (pad + (k % cols) * (w + pad), pad + (k // cols) * (h + pad)),
                    im.convert("RGBA"))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)


if __name__ == "__main__":
    import random
    random.seed(1)
    for trial in range(30):
        n = random.randint(1, 3000)
        d = bytes(random.choice([0, 0, 0, 1, 2, 17, 255]) if trial % 2 else random.randrange(256)
                  for _ in range(n))
        z = lz77(d)
        assert lz77_decompress(z) == d, trial
    print("gbalib self-test ok")
