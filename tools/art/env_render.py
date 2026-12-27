"""Hardware-equivalent preview renderer for the generated tile maps.

Works purely from the emitted data (4bpp tiles, tilemap entries, palette, ground/over layers), i.e. what
BG1 (ground) + BG2 (over, index 0 transparent) show on the GBA.  Usable later to compare with the engine:

    from env_render import render_map_data
    img = render_map_data(tiles_bytes, meta_u16, pal_u16, ground, over, w, h)
"""
from pathlib import Path
import numpy as np
from PIL import Image


def bgr555_to_rgb(v):
    r, g, b = (v & 31), ((v >> 5) & 31), ((v >> 10) & 31)
    return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2)


def decode_tiles4(tiles):
    a = np.frombuffer(tiles, dtype=np.uint8)
    n = len(a) // 32
    a = a.reshape(n, 8, 4)
    out = np.zeros((n, 8, 8), np.uint8)
    out[:, :, 0::2] = a & 15
    out[:, :, 1::2] = a >> 4
    return out


def metatile_pe(tiles, meta):
    """Return (pe (nmeta,16,16) = bank*16+idx, trans (nmeta,16,16) bool idx==0)."""
    t = decode_tiles4(tiles)
    meta = np.asarray(meta, dtype=np.uint16).reshape(-1, 4)
    nm = len(meta)
    pe = np.zeros((nm, 16, 16), np.int32)
    tr = np.zeros((nm, 16, 16), bool)
    for q in range(4):
        e = meta[:, q].astype(np.int32)
        tile = t[e & 1023]
        hf = (e >> 10) & 1
        vf = (e >> 11) & 1
        bank = (e >> 12) & 15
        tile = np.where(hf[:, None, None] == 1, tile[:, :, ::-1], tile)
        tile = np.where(vf[:, None, None] == 1, tile[:, ::-1, :], tile)
        ty, tx = q // 2, q % 2
        pe[:, ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = bank[:, None, None] * 16 + tile
        tr[:, ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = tile == 0
    return pe, tr


def render_map_data(tiles, meta, pal, ground, over, w, h, backdrop=0):
    pe, tr = metatile_pe(tiles, meta)
    rgb = np.array([bgr555_to_rgb(int(c)) for c in pal], dtype=np.uint8)
    bd = rgb[backdrop]
    ground = np.asarray(ground).reshape(h, w)
    over = np.asarray(over).reshape(h, w)
    def lay(ids):
        p = pe[ids]  # h,w,16,16
        t = tr[ids]
        img = rgb[p]  # h,w,16,16,3
        img = np.where(t[..., None], bd, img)
        return img.transpose(0, 2, 1, 3, 4).reshape(h * 16, w * 16, 3), (~t).transpose(0, 2, 1, 3).reshape(h * 16, w * 16)
    g, gm = lay(ground)
    o, om = lay(over)
    om &= (over != 0).repeat(16, 0).repeat(16, 1)
    out = np.where(om[..., None], o, g)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def save_preview(im, path, crops=(), scale=2, extra=None):
    """Write full map at 1x (top) followed by 2x crops, each (x0,y0,x1,y1) in pixels."""
    parts = [im]
    for c in crops:
        cr = im.crop(c)
        parts.append(cr.resize((cr.width * scale, cr.height * scale), Image.NEAREST))
    W = max(p.width for p in parts)
    H = sum(p.height for p in parts) + 6 * (len(parts) - 1)
    canvas = Image.new("RGB", (W, H), (24, 20, 36))
    y = 0
    for p in parts:
        canvas.paste(p, (0, y))
        y += p.height + 6
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def render_map_from_gen(data, alt=False):
    """Composite a map from the generator's intermediate data (before LZ77).

    data = dict with: metas (nmeta,16,16) uint8, banks (nmeta,) int,
    ground (h,w) uint16, over (h,w) uint16, w, h, pal, pal_alt
    """
    pal = data['pal_alt'] if alt and data.get('pal_alt') is not None else data['pal']
    rgb = np.array([bgr555_to_rgb(c) for c in pal], dtype=np.uint8)
    h, w = data['h'], data['w']
    out = np.zeros((h * 16, w * 16, 3), dtype=np.uint8)
    for layer, transparent in ((data['ground'], False), (data['over'], True)):
        for y in range(h):
            for x in range(w):
                mid = int(layer[y, x])
                if transparent and mid == 0:
                    continue
                mt = data['metas'][mid]
                bank = data['banks'][mid]
                pix = mt.reshape(16, 16)
                if transparent:
                    mask = pix != 0
                    dst = out[y*16:y*16+16, x*16:x*16+16]
                    dst[mask] = rgb[bank * 16 + pix[mask]]
                else:
                    out[y*16:y*16+16, x*16:x*16+16] = rgb[bank * 16 + pix]
    return Image.fromarray(out, 'RGB')
