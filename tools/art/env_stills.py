"""Cinematic story stills (240x112) for the GBA demake.

Each still is a procedural painting built with the shared kit in
env_stills_kit.py; the scene functions live in env_stills_a..e.py and each
returns a 240x112 RGB PIL image.  emit_all() pushes them through the same
quantise/tile-dedupe pipeline as the original stills (build_env.emit_still_im).
"""
import env_stills_a as _a
import env_stills_b as _b
import env_stills_c as _c
import env_stills_d as _d
import env_stills_e as _e

# (C identifier, draw function) -- order is the order of emission.
STILLS = [
    ('still_departure', _a.departure),
    ('still_tephra', _a.tephra),
    ('still_gaur', _a.gaur),
    ('still_frontier', _a.frontier),
    ('still_colony6', _a.colony6),
    ('still_makna', _b.makna),
    ('still_melia', _b.melia),
    ('still_satorl', _b.satorl),
    ('still_eryth', _b.eryth),
    ('still_alcamoth', _b.alcamoth),
    ('still_entia', _c.entia),
    ('still_mechonis', _c.mechonis),
    ('still_arm', _c.arm),
    ('still_galahad', _c.galahad),
    ('still_prison', _c.prison),
    ('still_core', _d.core),
    ('still_memory', _d.memory),
    ('still_egil', _d.egil),
    ('still_zanza', _d.zanza),
    ('still_fiora', _d.fiora),
    ('still_h2h', _d.h2h),
    ('still_night', _e.night),
    ('still_fall', _e.fall),
    ('still_final', _e.final),
    ('still_sunrise', _e.sunrise),
    ('still_battlend', _e.battlend),
    ('still_epilogue', _e.epilogue),
]


def emit_all(e, emit_still_im):
    """Render and emit every still; returns {name: emit_still_im result}."""
    stats = {}
    for name, fn in STILLS:
        im = fn()
        assert im.size == (240, 112), (name, im.size)
        stats[name] = emit_still_im(e, name, im)
    return stats
