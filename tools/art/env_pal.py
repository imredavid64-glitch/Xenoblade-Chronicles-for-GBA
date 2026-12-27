"""Palette-bank fitting + metatile/tileset construction for the environment maps.

The artwork is painted as true RGB (snapped to RGB555) with a limited set of ramp colours.  This module
packs the tile colour sets into <=12 banks of 15 colours (index 0 = transparent / shared) and emits the
4bpp tiles + tilemap entries.  Everything is exact when the art fits; otherwise the rarest/closest colours
are merged globally (so palette entries are always original art colours).
"""
import random
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gbalib import dedupe_tiles4, image_to_tiles4, rgb555


def snap_arr(a):
    a = np.asarray(a).astype(np.uint16)
    v = a >> 3
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def pack_int(rgb):
    return (rgb[..., 0].astype(np.int32) << 16) | (rgb[..., 1].astype(np.int32) << 8) | rgb[..., 2].astype(np.int32)


def unpack_int(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def cdist(a, b):
    ar, ag, ab = unpack_int(a)
    br, bg, bb = unpack_int(b)
    # slightly perceptual weights
    return 2 * (ar - br) ** 2 + 4 * (ag - bg) ** 2 + 3 * (ab - bb) ** 2


def try_pack(sets, nbanks, ncol, tries, rng):
    order0 = sorted(range(len(sets)), key=lambda i: -len(sets[i]))
    for t in range(tries):
        order = order0 if t == 0 else sorted(order0, key=lambda i: -len(sets[i]) + rng.random() * (0.2 + t * 0.03))
        banks = []
        ok = True
        for i in order:
            s = sets[i]
            best = None
            bgrow = 99
            for bi, b in enumerate(banks):
                u = len(b | s)
                if u <= ncol:
                    grow = u - len(b)
                    if grow < bgrow:
                        bgrow, best = grow, bi
            if best is None:
                if len(banks) < nbanks:
                    banks.append(set(s))
                else:
                    ok = False
                    break
            else:
                banks[best] |= s
        if ok:
            return banks
    return None


def fit_banks(tile_rgb, tile_mask, tile_w, nbanks=12, ncol=15, seed=7, verbose=True, protect=()):
    """tile_rgb (N,8,8,3) uint8 snapped, tile_mask (N,8,8) bool opaque, tile_w (N,) usage weights.
    Returns (bank_colours list[list[int packed]], tile_bank (N,), tile_idx (N,8,8) uint8, stats)."""
    rng = random.Random(seed)
    N = len(tile_rgb)
    packed = pack_int(tile_rgb)
    tsets = []
    cw = {}
    for i in range(N):
        vals, cnt = np.unique(packed[i][tile_mask[i]], return_counts=True)
        tsets.append(frozenset(int(v) for v in vals))
        for v, c in zip(vals, cnt):
            cw[int(v)] = cw.get(int(v), 0) + int(c) * float(tile_w[i])
    for p in protect:
        if p in cw:
            cw[p] *= 50
    remap = {c: c for c in cw}

    def current_sets():
        out = set()
        for s in tsets:
            out.add(frozenset(remap[c] for c in s))
        # drop subsets
        lst = sorted(out, key=lambda s: -len(s))
        keep = []
        for s in lst:
            if not any(s <= k for k in keep):
                keep.append(s)
        return [set(s) for s in keep]

    sets = current_sets()
    banks = try_pack(sets, nbanks, ncol, 40, rng)
    merges = []
    if banks is None:
        # precompute merge sequence incrementally
        live = dict(cw)
        seq = []
        while len(live) > 1:
            keys = list(live.keys())
            arr = np.array(keys, dtype=np.int64)
            wts = np.array([live[k] for k in keys])
            best = None
            # restrict: consider each colour's nearest neighbours
            for i in range(len(keys)):
                d = cdist(arr[i], arr[i + 1:]) if i + 1 < len(keys) else None
                if d is None or len(d) == 0:
                    continue
                cost = d * (wts[i] * wts[i + 1:]) / (wts[i] + wts[i + 1:])
                j = int(np.argmin(cost))
                if best is None or cost[j] < best[0]:
                    best = (cost[j], i, i + 1 + j)
            _, a, b = best
            if wts[a] < wts[b]:
                a, b = b, a  # a survives (heavier)
            seq.append((keys[b], keys[a]))
            live[keys[a]] += live[keys[b]]
            del live[keys[b]]
            if len(seq) > len(cw) - 8:
                break

        def apply(m):
            rm = {c: c for c in cw}
            for (gone, surv) in seq[:m]:
                for k in rm:
                    if rm[k] == gone:
                        rm[k] = surv
            return rm

        lo, hi = 0, len(seq)
        best_banks = None
        best_rm = None
        while lo < hi:
            mid = (lo + hi) // 2
            remap = apply(mid)
            sets = current_sets()
            bk = try_pack(sets, nbanks, ncol, 30, rng)
            if bk is not None:
                hi = mid
                best_banks, best_rm = bk, remap
            else:
                lo = mid + 1
        remap = apply(lo)
        sets = current_sets()
        banks = try_pack(sets, nbanks, ncol, 80, rng)
        assert banks is not None, "palette packing failed"
        merges = seq[:lo]
        if verbose:
            print(f"  palette fit: merged {lo} colours of {len(cw)}")
    elif verbose:
        print(f"  palette fit: exact, {len(cw)} colours, {len(banks)} banks")
    # assign tiles
    bank_cols = [sorted(b) for b in banks]
    tile_bank = np.zeros(N, np.int32)
    tile_idx = np.zeros((N, 8, 8), np.uint8)
    err_total = 0
    for i in range(N):
        m = tile_mask[i]
        rmcols = frozenset(remap[c] for c in tsets[i])
        cand = [bi for bi, b in enumerate(banks) if rmcols <= b]
        if not cand:
            raise RuntimeError("tile fits no bank")
        # choose the bank with most overlap in total (prefers specific bank); first is fine
        bi = cand[0]
        tile_bank[i] = bi
        cols = bank_cols[bi]
        carr = np.array(cols, dtype=np.int64)
        px = np.vectorize(lambda v: remap[int(v)])(packed[i]) if merges else packed[i]
        # idx: position in cols + 1
        lut = {c: k + 1 for k, c in enumerate(cols)}
        idx = np.zeros((8, 8), np.uint8)
        for y in range(8):
            for x in range(8):
                if m[y, x]:
                    idx[y, x] = lut[int(px[y, x])]
        tile_idx[i] = idx
    return bank_cols, tile_bank, tile_idx, dict(ncolours=len(cw), merged=len(merges))


class TileSet:
    """Build a tileset + metatile table from ground (RGB) and over (RGBA) canvases."""

    def __init__(self, G, O, attr_cells, ncolor_protect=(), nbanks=12, cell=16, verbose=True):
        self.cell = cell
        H, W = G.shape[:2]
        self.w, self.h = W // cell, H // cell
        G = snap_arr(G)
        O = O.copy()
        O[..., :3] = snap_arr(O[..., :3])
        O[O[..., 3] < 128] = 0
        O[..., 3] = np.where(O[..., 3] >= 128, 255, 0)
        # metatiles: key -> id (ground key includes attr)
        self.metas_rgb = [np.zeros((16, 16, 3), np.uint8)]
        self.metas_a = [np.zeros((16, 16), bool)]
        self.attr = [0]
        gid = {}
        oid = {}
        ground = np.zeros((self.h, self.w), np.uint16)
        over = np.zeros((self.h, self.w), np.uint16)
        for cy in range(self.h):
            for cx in range(self.w):
                g = G[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16]
                at = int(attr_cells[cy, cx])
                key = (g.tobytes(), at)
                if key not in gid:
                    gid[key] = len(self.metas_rgb)
                    self.metas_rgb.append(g.copy())
                    self.metas_a.append(np.ones((16, 16), bool))
                    self.attr.append(at)
                ground[cy, cx] = gid[key]
                o = O[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16]
                if o[..., 3].any():
                    key = o.tobytes()
                    if key not in oid:
                        oid[key] = len(self.metas_rgb)
                        self.metas_rgb.append(o[..., :3].copy())
                        self.metas_a.append(o[..., 3] > 0)
                        self.attr.append(0)
                    over[cy, cx] = oid[key]
        self.ground, self.over = ground, over
        # usage counts per metatile
        use = np.zeros(len(self.metas_rgb))
        for arr in (ground, over):
            ids, cnt = np.unique(arr, return_counts=True)
            for i, c in zip(ids, cnt):
                if i:
                    use[i] += c
        # unique 8x8 tiles
        tiles = {}
        tlist = []
        tw = []
        mt_tiles = []
        for m in range(len(self.metas_rgb)):
            lst = []
            if m == 0:
                mt_tiles.append(None)
                continue
            for ty in range(2):
                for tx in range(2):
                    rgb = self.metas_rgb[m][ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
                    a = self.metas_a[m][ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
                    rgbz = np.where(a[..., None], rgb, 0).astype(np.uint8)
                    key = rgbz.tobytes() + a.tobytes()
                    if key not in tiles:
                        tiles[key] = len(tlist)
                        tlist.append((rgbz, a))
                        tw.append(0.0)
                    k = tiles[key]
                    tw[k] += use[m]
                    lst.append(k)
            mt_tiles.append(lst)
        trgb = np.stack([t[0] for t in tlist])
        tmask = np.stack([t[1] for t in tlist])
        self.n_unique_rgb_tiles = len(tlist)
        bank_cols, tile_bank, tile_idx, stats = fit_banks(trgb, tmask, np.array(tw), nbanks=nbanks, protect=ncolor_protect,
                                                           verbose=verbose)
        self.bank_cols = bank_cols
        self.stats = stats
        # build 4bpp tile bytes in order of tlist, dedupe with flips
        raw = b"".join(image_to_tiles4(tile_idx[i]) for i in range(len(tlist)))
        uniq, entries = dedupe_tiles4(raw, first_blank=True)
        self.tiles = uniq
        self.ntiles = len(uniq) // 32
        meta = [0] * 4
        for m in range(1, len(self.metas_rgb)):
            for k in mt_tiles[m]:
                meta.append(entries[k] | (int(tile_bank[k]) << 12))
        self.meta = meta
        self.nmeta = len(self.metas_rgb)
        # palette words
        pal_rgb = [0] * 256
        for bi, cols in enumerate(bank_cols):
            for k, c in enumerate(cols):
                r, g, b = unpack_int(c)
                pal_rgb[bi * 16 + k + 1] = c
        self.pal_int = pal_rgb  # packed ints, 0 for unused (note 0 = black)

    def pal_words(self, mapper=None):
        out = []
        for v in self.pal_int:
            if v == 0:
                out.append(0)
                continue
            r, g, b = unpack_int(v)
            if mapper:
                r, g, b = mapper((r, g, b))
            out.append(rgb555(int(r), int(g), int(b)))
        return out
