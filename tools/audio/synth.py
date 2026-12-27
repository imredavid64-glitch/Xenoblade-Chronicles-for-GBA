"""Instrument, drum and effect synthesis for the procedural score (13379 Hz mono).

Everything is band-limited additive synthesis (partials above ~6.1 kHz are dropped), so
there is no aliasing and the 4-bit ADPCM encoder only has to deal with smooth material.
Notes are rendered once per (instrument, pitch, length, velocity) and cached.

New in this version:
- Richer instrument set (cello, panflute, kalimba, dulcimer, vox, spiccato strings)
- Chorus/widening effect via detuned copies
- Better reverb with early reflections
- DC removal and loop-safe limiter with soft knee
- Filter sweep automation helpers
"""
import zlib
import numpy as np
from scipy import signal, fft

RATE = 13379
NYQ = RATE / 2.0
TOP = 6000.0                       # highest partial frequency we synthesise


def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def _t(n):
    return np.arange(n, dtype=np.float64) / RATE


def _env(n, dur_n, a, r, curve=1.0):
    """Linear-ish attack, flat sustain, release that ends at the tail of the buffer."""
    e = np.ones(n)
    an = max(1, min(int(a * RATE), n - 1))  # cap attack to buffer length
    e[:an] = (np.arange(an) / an) ** curve
    rn = max(1, int(r * RATE))
    s = max(an, dur_n)
    seg = np.arange(n - s) if n > s else np.arange(0)
    if len(seg):
        e[s:] = np.maximum(0, 1.0 - seg / rn) ** 1.5
        if rn < len(seg): e[s + rn:] = 0
    return e


def _phase(f0, t, vib_rate=0.0, vib_cents=0.0, vib_delay=0.0, detune_cents=0.0):
    f = f0 * 2.0 ** (detune_cents / 1200.0)
    if vib_cents:
        ramp = np.clip((t - vib_delay) / 0.3, 0, 1)
        fr = f * 2.0 ** (vib_cents * ramp * np.sin(2 * np.pi * vib_rate * t) / 1200.0)
    else:
        fr = np.full_like(t, f)
    return 2 * np.pi * np.cumsum(fr) / RATE


def _harm_count(f0, cap=48):
    return max(1, min(cap, int(TOP / f0)))


def _sustained(ph, f0, t, p, b0, b1, bt, nmax=48):
    """Sawtooth-like stack with a brightness (harmonic count) that glides from b0 to b1."""
    br = b0 + (b1 - b0) * (1 - np.exp(-t / max(bt, 1e-3)))
    out = np.zeros_like(t)
    for h in range(1, _harm_count(f0, nmax) + 1):
        out += (h ** -p) * np.exp(-(h - 1) / br) * np.sin(h * ph)
    return out


def _lp_noise(n, lo, hi, rng, order=2):
    x = rng.standard_normal(n)
    lo = max(20.0, lo); hi = min(hi, NYQ * 0.95)
    sos = signal.butter(order, [lo / NYQ, hi / NYQ], "band", output="sos")
    return signal.sosfilt(sos, x)


# ---------------------------------------------------------------- pitched instruments
def _inst_strings(f0, n, dn, v, rng):
    t = _t(n); out = 0
    for d in (-9, 0, 8):
        ph = _phase(f0, t, 5.0 + d * .01, 11, .25, d)
        out = out + _sustained(ph, f0, t, 1.0, 2.4, 6.5, .35, 36)
    return out * _env(n, dn, .16, .3, 1.4) * .38


def _inst_pizz(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t)
    out = _sustained(ph, f0, t, 1.2, 3, 3, 1, 20)
    return out * np.exp(-9 * t) * _env(n, n, .002, .02) * .8


def _inst_brass(f0, n, dn, v, rng):
    t = _t(n); out = 0
    for d in (-4, 4):
        ph = _phase(f0, t, 5.4, 7, .4, d)
        out = out + _sustained(ph, f0, t, .95, 1.6, 8.5 * (.6 + .4 * v), .09, 40)
    return out * _env(n, dn, .035, .1) * .5


def _inst_horn(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t, 5.0, 6, .35)
    return _sustained(ph, f0, t, 1.1, 1.4, 4.5, .14, 30) * _env(n, dn, .07, .14) * .9


def _inst_flute(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t, 5.0, 14, .25)
    out = np.sin(ph) + .28 * np.sin(2 * ph) + .08 * np.sin(3 * ph) + .03 * np.sin(4 * ph)
    breath = _lp_noise(n, 1800, 4800, rng) * .045 * np.exp(-t * 3) + _lp_noise(n, 1800, 4800, rng) * .012
    return (out + breath) * _env(n, dn, .05, .09) * .85


def _inst_ocarina(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t, 5.2, 10, .3)
    out = np.sin(ph) + .12 * np.sin(2 * ph) + .04 * np.sin(3 * ph)
    return out * _env(n, dn, .04, .1) * .95


def _inst_choir(f0, n, dn, v, rng):
    t = _t(n); out = np.zeros(n)
    forms = ((780, 140, 1.0), (1220, 180, .55), (2600, 300, .22))
    for d in (-12, 0, 13):
        ph = _phase(f0, t, 4.8 + d * .01, 14, .3, d)
        for h in range(1, _harm_count(f0, 40) + 1):
            fh = h * f0
            g = sum(a * np.exp(-0.5 * ((fh - c) / w) ** 2) for c, w, a in forms) + .05
            out += g / h ** .35 * np.sin(h * ph)
    out *= _env(n, dn, .3, .35, 1.5)
    breath = _lp_noise(n, 900, 3200, rng) * .02
    return (out * .075 + breath * _env(n, dn, .3, .3))


def _inst_organ(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t, 6.0, 4, .1)
    out = 0
    for h, a in ((1, 1.0), (2, .75), (3, .5), (4, .38), (6, .2), (8, .14)):
        if h * f0 < TOP: out = out + a * np.sin(h * ph)
    return out * _env(n, dn, .012, .06) * .33


def _partials(f0, n, ratios, amps, decays, B=0.0):
    t = _t(n); out = np.zeros(n)
    for r, a, d in zip(ratios, amps, decays):
        r2 = r * (1 + B * r * r) ** .5 if B else r
        if f0 * r2 > TOP: continue
        out += a * np.sin(2 * np.pi * f0 * r2 * t + .3 * r) * np.exp(-d * t)
    return out


def _inst_pluck(f0, n, dn, v, rng):
    N = _harm_count(f0, 14)
    r = list(range(1, N + 1))
    out = _partials(f0, n, r, [h ** -1.15 for h in r], [3.2 + .8 * h for h in r])
    return out * _env(n, n, .002, .03) * 1.05


def _inst_harp(f0, n, dn, v, rng):
    N = _harm_count(f0, 12)
    r = list(range(1, N + 1))
    out = _partials(f0, n, r, [h ** -1.6 for h in r], [1.8 + .55 * h for h in r])
    return out * _env(n, n, .002, .04) * 1.2


def _inst_piano(f0, n, dn, v, rng):
    N = _harm_count(f0, 20)
    r = list(range(1, N + 1))
    amps = [h ** -1.0 * abs(np.sin(np.pi * h * .13)) + .02 for h in r]
    dec = [1.1 + .22 * h + f0 / 600 for h in r]
    out = _partials(f0, n, r, amps, dec, B=.0004)
    out += _lp_noise(n, 600, 3000, rng) * .03 * np.exp(-_t(n) * 60)
    return out * _env(n, n, .002, .05) * 1.6


def _inst_bell(f0, n, dn, v, rng):
    out = _partials(f0, n, [1, 2.0, 2.76, 5.4, 8.93], [1, .35, .55, .25, .12], [1.1, 1.5, 1.9, 3.2, 5])
    return out * _env(n, n, .001, .05) * .75


def _inst_glock(f0, n, dn, v, rng):
    out = _partials(f0, n, [1, 2.76, 5.4, 8.9], [1, .5, .25, .1], [2.4, 3.6, 6, 9])
    return out * _env(n, n, .001, .03) * .8


def _inst_mbox(f0, n, dn, v, rng):
    out = _partials(f0, n, [1, 3.0, 6.1, 9.3], [1, .22, .1, .05], [3.0, 5, 8, 12])
    return out * _env(n, n, .001, .03) * .9


def _inst_marimba(f0, n, dn, v, rng):
    out = _partials(f0, n, [1, 3.94, 9.2], [1, .35, .08], [4.2, 14, 28])
    return out * _env(n, n, .001, .03) * .95


def _inst_bass(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t)
    out = _sustained(ph, f0, t, 1.15, 3.2, 1.8, .15, 14) + .65 * np.sin(ph)
    return out * (.45 + .55 * np.exp(-6 * t)) * _env(n, dn, .006, .06) * .55


def _inst_sbass(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t)
    out = np.zeros(n)
    for h in range(1, _harm_count(f0, 16) + 1, 2):
        out += np.sin(h * ph) / h * np.exp(-(h - 1) / 4.0)
    out += .8 * np.sin(ph)
    return out * _env(n, dn, .004, .05) * .6


def _inst_sub(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t)
    return (np.sin(ph) + .25 * np.sin(2 * ph)) * _env(n, dn, .01, .08) * .75


def _inst_pulse(f0, n, dn, v, rng):
    t = _t(n)
    ph = _phase(f0, t, 5.5, 9, .3)
    duty = .25 + .08 * np.sin(2 * np.pi * .7 * t)
    out = np.zeros(n)
    for h in range(1, _harm_count(f0, 30) + 1):
        out += np.sin(np.pi * h * duty) / h * np.cos(h * ph - np.pi * h * duty)
    return out * _env(n, dn, .006, .06) * .55


def _inst_saw(f0, n, dn, v, rng):
    t = _t(n); out = 0
    for d in (-6, 6):
        ph = _phase(f0, t, 5.3, 8, .3, d)
        out = out + _sustained(ph, f0, t, 1.0, 4, 11, .12, 44)
    return out * _env(n, dn, .012, .07) * .42


def _inst_pad(f0, n, dn, v, rng):
    t = _t(n); out = 0
    for d in (-11, -3, 4, 12):
        ph = _phase(f0, t, 0, 0, 0, d)
        out = out + _sustained(ph, f0, t, 1.0, 1.6, 3.4, .6, 24)
    return out * _env(n, dn, .45, .55, 1.6) * .3


def _inst_glass(f0, n, dn, v, rng):
    t = _t(n)
    out = 0
    for d in (-6, 6):
        ph = _phase(f0, t, 4.4, 6, .5, d)
        out = out + np.sin(ph) + .3 * np.sin(2 * ph + .4) + .35 * np.sin(3.0 * ph) + .1 * np.sin(5 * ph)
    return out * _env(n, dn, .35, .5, 1.5) * .3


def _inst_metal(f0, n, dn, v, rng):
    t = _t(n)
    mod = np.sin(2 * np.pi * f0 * 1.414 * t) * 2.6 * np.exp(-3 * t)
    out = np.sin(2 * np.pi * f0 * t + mod) + .4 * np.sin(2 * np.pi * f0 * 2.01 * t + mod * .7)
    return out * np.exp(-2.4 * t) * _env(n, n, .001, .05) * .7


def _inst_chime(f0, n, dn, v, rng):
    out = _partials(f0, n, [1, 2.0, 3.0, 4.2, 5.4], [1, .6, .35, .2, .1], [.9, 1.2, 1.6, 2.2, 3.0])
    return out * _env(n, n, .002, .06) * .7


def _inst_cello(f0, n, dn, v, rng):
    """Rich cello with body resonance and gentle bow noise."""
    t = _t(n)
    out = 0
    for d in (-7, 0, 7):
        ph = _phase(f0, t, 4.8 + d * .008, 9, .2, d)
        out = out + _sustained(ph, f0, t, 1.1, 2.8, 7.2, .3, 32)
    # Body resonance around 220 Hz
    body = _lp_noise(n, 180, 280, rng) * .03 * np.exp(-t * 2)
    return (out + body) * _env(n, dn, .12, .25, 1.3) * .42


def _inst_panflute(f0, n, dn, v, rng):
    """Breathy panflute with strong even harmonics and air noise."""
    t = _t(n)
    ph = _phase(f0, t, 5.5, 18, .15)
    out = np.sin(ph) + .45 * np.sin(2 * ph) + .15 * np.sin(3 * ph) + .05 * np.sin(4 * ph)
    # Breath noise band
    breath = _lp_noise(n, 2000, 5500, rng) * .07 * np.exp(-t * 2.5)
    return (out + breath) * _env(n, dn, .04, .08) * .9


def _inst_kalimba(f0, n, dn, v, rng):
    """African thumb piano - inharmonic partials, fast decay."""
    out = _partials(f0, n, [1, 2.76, 5.4, 8.93, 13.34], [1, .4, .25, .12, .05],
                    [2.5, 4.5, 7.0, 11.0, 18.0])
    return out * _env(n, n, .001, .03) * .8


def _inst_dulcimer(f0, n, dn, v, rng):
    """Hammered dulcimer - bright, metallic, many harmonics."""
    N = _harm_count(f0, 18)
    r = list(range(1, N + 1))
    amps = [h ** -0.8 for h in r]
    dec = [1.2 + .3 * h for h in r]
    out = _partials(f0, n, r, amps, dec)
    return out * _env(n, n, .002, .04) * .9


def _inst_vox(f0, n, dn, v, rng):
    """Wordless vocal pad - vowel formant shaping, very smooth."""
    t = _t(n)
    out = np.zeros(n)
    # Formants for 'ah' vowel
    forms = ((730, 110, 1.0), (1090, 140, .6), (2440, 220, .25))
    for d in (-10, 0, 11):
        ph = _phase(f0, t, 4.5 + d * .01, 12, .4, d)
        for h in range(1, _harm_count(f0, 36) + 1):
            fh = h * f0
            g = sum(a * np.exp(-0.5 * ((fh - c) / w) ** 2) for c, w, a in forms) + .03
            out += g / h ** .4 * np.sin(h * ph)
    out *= _env(n, dn, .5, .6, 1.8)
    breath = _lp_noise(n, 800, 2800, rng) * .015
    return (out * .06 + breath * _env(n, dn, .5, .5)) * .85


def _inst_spiccato(f0, n, dn, v, rng):
    """Short bowed strings - sharp attack, no sustain, for rhythmic ostinatos."""
    t = _t(n)
    ph = _phase(f0, t)
    out = _sustained(ph, f0, t, 1.3, 4.0, 2.5, .05, 20)
    return out * np.exp(-18 * t) * _env(n, min(n, int(.12 * RATE)), .001, .015) * 1.1


INSTS = {
    "strings": _inst_strings, "pizz": _inst_pizz, "brass": _inst_brass, "horn": _inst_horn,
    "flute": _inst_flute, "ocarina": _inst_ocarina, "choir": _inst_choir, "organ": _inst_organ,
    "pluck": _inst_pluck, "harp": _inst_harp, "piano": _inst_piano, "bell": _inst_bell,
    "glock": _inst_glock, "mbox": _inst_mbox, "marimba": _inst_marimba, "bass": _inst_bass,
    "sbass": _inst_sbass, "sub": _inst_sub, "pulse": _inst_pulse, "saw": _inst_saw, "pad": _inst_pad,
    "glass": _inst_glass, "metal": _inst_metal, "chime": _inst_chime, "anvil": _inst_metal,
    "cello": _inst_cello, "panflute": _inst_panflute, "kalimba": _inst_kalimba,
    "dulcimer": _inst_dulcimer, "vox": _inst_vox, "spiccato": _inst_spiccato,
}
_note_cache = {}


def _add(buf, src, pos, gain=1.0):
    """Add src to buf at position pos with gain. Handles boundaries."""
    if gain == 0.0 or len(src) == 0:
        return
    end = pos + len(src)
    if pos >= len(buf):
        return
    if end > len(buf):
        src = src[:len(buf) - pos]
    buf[pos:pos+len(src)] += src * gain


def note(inst, midi, dur, vel=1.0):
    """One rendered note (float32), length = dur + release tail."""
    key = (inst, int(midi), round(dur, 3), round(vel, 1))
    w = _note_cache.get(key)
    if w is None:
        tail = {"strings": .35, "choir": .45, "pad": .6, "glass": .55, "brass": .12, "horn": .18}.get(inst, .12)
        if inst in ("pluck", "harp", "piano", "bell", "glock", "mbox", "marimba", "pizz", "metal", "chime"):
            tail = max(.05, min(dur * .6, .5)) if inst != "pizz" else .05
            n = int((dur + tail) * RATE) + 8
            if inst in ("bell", "chime", "glock", "mbox"): n = int(min(max(dur + tail, 1.4), 2.4) * RATE)
        else:
            n = int((dur + tail) * RATE) + 8
        rng = np.random.default_rng(zlib.crc32(("%s%d" % (inst, int(midi))).encode()))
        w = (INSTS[inst](hz(midi), n, int(dur * RATE), vel, rng) * vel).astype(np.float32)
        _note_cache[key] = w
    return w


# ---------------------------------------------------------------- percussion
def _noise(n, rng): return rng.standard_normal(n)


def _hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc / NYQ, "high", output="sos"), x)


def _lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, min(fc, NYQ * .95) / NYQ, "low", output="sos"), x)


def drum(kind, vel=1.0, seed=0):
    key = ("drum", kind, round(vel, 1), seed)
    w = _note_cache.get(key)
    if w is not None:
        return w
    rng = np.random.default_rng(1234 + seed)
    if kind == "kick":
        n = int(.32 * RATE); t = _t(n)
        f = 46 + 130 * np.exp(-t * 42)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 11) + .4 * _lp(_noise(n, rng), 1800) * np.exp(-t * 90)
        x *= 1.25
    elif kind == "kick2":                       # softer, rounder
        n = int(.3 * RATE); t = _t(n)
        f = 52 + 70 * np.exp(-t * 30)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 10) * 1.1
    elif kind == "snare":
        n = int(.24 * RATE); t = _t(n)
        x = _hp(_noise(n, rng), 1200) * np.exp(-t * 20) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * .65
        x += np.sin(2 * np.pi * 330 * t) * np.exp(-t * 40) * .3
    elif kind == "rim":
        n = int(.06 * RATE); t = _t(n)
        x = (np.sin(2 * np.pi * 480 * t) + .7 * np.sin(2 * np.pi * 1150 * t)) * np.exp(-t * 90) * .6
    elif kind == "clap":
        n = int(.2 * RATE); t = _t(n)
        e = np.exp(-t * 28)
        for k in (.011, .022):
            e = e + np.exp(-np.maximum(t - k, 0) * 28) * (t >= k)
        x = _lp(_hp(_noise(n, rng), 900), 4500) * e * .5
    elif kind == "hat":
        n = int(.05 * RATE); t = _t(n)
        x = _hp(_noise(n, rng), 4200) * np.exp(-t * 85) * .55
    elif kind == "ohat":
        n = int(.22 * RATE); t = _t(n)
        x = _hp(_noise(n, rng), 3600) * np.exp(-t * 14) * .45
    elif kind == "shaker":
        n = int(.09 * RATE); t = _t(n)
        x = _lp(_hp(_noise(n, rng), 3000), 5800) * np.sin(np.pi * np.minimum(t / .09, 1)) ** 1.5 * .4
    elif kind == "tom":
        n = int(.35 * RATE); t = _t(n)
        f = 95 + 60 * np.exp(-t * 18)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 8) + .15 * _lp(_noise(n, rng), 1500) * np.exp(-t * 60)
    elif kind == "tom_hi":
        n = int(.28 * RATE); t = _t(n)
        f = 150 + 80 * np.exp(-t * 18)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 10)
    elif kind == "taiko":
        n = int(.7 * RATE); t = _t(n)
        f = 62 + 55 * np.exp(-t * 14)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 4.2) + .5 * np.sin(2 * np.pi * 108 * t) * np.exp(-t * 7)
        x += .35 * _lp(_noise(n, rng), 1400) * np.exp(-t * 45)
        x *= 1.1
    elif kind == "timp":
        n = int(.9 * RATE); t = _t(n)
        x = np.sin(2 * np.pi * (82 + 25 * np.exp(-t * 10)) * t) * np.exp(-t * 3.0) + .3 * np.sin(2 * np.pi * 165 * t) * np.exp(-t * 4)
        x *= 1.0
    elif kind == "crash":
        n = int(1.1 * RATE); t = _t(n)
        x = _hp(_noise(n, rng), 2600) * np.exp(-t * 3.6) * .5
    elif kind == "cym":
        n = int(2.0 * RATE); t = _t(n)
        x = _hp(_noise(n, rng), 3000) * (np.minimum(t * 5, 1)) * np.exp(-t * 2.0) * .38
    elif kind == "anvil":
        n = int(.5 * RATE); t = _t(n)
        x = (np.sin(2 * np.pi * 740 * t) + .8 * np.sin(2 * np.pi * 1330 * t) + .5 * np.sin(2 * np.pi * 2210 * t)) * np.exp(-t * 11) * .5
        x += _hp(_noise(n, rng), 1500) * np.exp(-t * 60) * .3
    elif kind == "clank":
        n = int(.18 * RATE); t = _t(n)
        x = (np.sin(2 * np.pi * 530 * t) + .7 * np.sin(2 * np.pi * 810 * t + 2) + .5 * np.sin(2 * np.pi * 1520 * t)) * np.exp(-t * 28) * .5
    else:
        raise KeyError(kind)
    w = (x * vel).astype(np.float32)
    _note_cache[key] = w
    return w


# ---------------------------------------------------------------- effects / master
def reverb(x, t60=1.4, mix=.2, lp=3200, predelay=.014, seed=7, early_reflections=True):
    """Circular (loop-safe) convolution reverb with optional early reflections."""
    L = len(x)
    rng = np.random.default_rng(seed)
    n = min(int(t60 * 1.3 * RATE), L // 2)
    t = _t(n)
    ir = rng.standard_normal(n) * np.exp(-t * 6.91 / t60)
    ir = _lp(ir, lp, 2)
    ir *= np.minimum(t / .02, 1)

    # Early reflections (simulated room boundaries)
    if early_reflections:
        er_delays = [int(d * RATE) for d in [.007, .012, .018, .025, .033, .042]]
        er_gains = [0.35, 0.25, 0.18, 0.12, 0.08, 0.05]
        for d, g in zip(er_delays, er_gains):
            if d < n:
                ir[d] += g

    pd = int(predelay * RATE)
    full = np.zeros(L)
    full[pd:pd + n] = ir[:max(0, min(n, L - pd))]
    full /= np.sqrt(np.sum(full ** 2)) + 1e-9
    wet = fft.irfft(fft.rfft(x) * fft.rfft(full), n=L)
    return x * (1 - mix * .5) + wet * mix * 1.5


def reverb_oneshot(x, t60=1.4, mix=.2, lp=3200, predelay=.014, seed=7):
    """Non-circular reverb for one-shot tracks (fanfares, defeat)."""
    L = len(x)
    rng = np.random.default_rng(seed)
    n = int(t60 * 1.3 * RATE)
    t = _t(n)
    ir = rng.standard_normal(n) * np.exp(-t * 6.91 / t60)
    ir = _lp(ir, lp, 2)
    ir *= np.minimum(t / .02, 1)
    pd = int(predelay * RATE)
    full = np.zeros(L + n + pd)
    full[pd:pd + n] = ir
    full /= np.sqrt(np.sum(full ** 2)) + 1e-9
    xp = np.concatenate([x, np.zeros(n + pd)])
    wet = fft.irfft(fft.rfft(xp) * fft.rfft(full), n=len(xp))
    return x * (1 - mix * .5) + wet[:L] * mix * 1.5


def chorus(x, rate=1.2, depth=.003, mix=.3, voices=3, seed=13):
    """Stereo widening via detuned chorus (mono-friendly: summed to mono)."""
    L = len(x)
    rng = np.random.default_rng(seed)
    out = x.copy()
    for v in range(voices):
        delay = int(rng.uniform(1.5, 4.5) * RATE / 1000)  # 1.5-4.5ms base
        mod_depth = int(depth * RATE)
        t = _t(L)
        mod = mod_depth * np.sin(2 * np.pi * rate * t + rng.uniform(0, 2 * np.pi))
        # fractional delay via linear interp
        idx = np.arange(L) - delay - mod
        idx_f = np.floor(idx).astype(int)
        frac = idx - idx_f
        idx_f = np.clip(idx_f, 0, L - 2)
        wet = x[idx_f] * (1 - frac) + x[idx_f + 1] * frac
        out += wet * (mix / voices)
    return out


def echo(x, delay_s, fb=.3, taps=3, tone=2800):
    out = x.copy(); d = int(delay_s * RATE); cur = x
    for k in range(1, taps + 1):
        cur = _lp(np.roll(cur, d), tone, 1) * fb
        out += cur
    return out


def filter_sweep(x, start_hz, end_hz, dur_sec, mode="lowpass"):
    """Apply a time-varying filter sweep (for transitions, buildups)."""
    L = len(x)
    t = np.linspace(0, 1, L)
    # Exponential curve for more natural feel
    t = t ** 1.5
    freqs = start_hz * (end_hz / start_hz) ** t
    out = np.zeros_like(x)
    block = 512
    for i in range(0, L, block):
        end = min(i + block, L)
        fc = freqs[i]
        if mode == "lowpass":
            out[i:end] = _lp(x[i:end], fc, 2)
        elif mode == "highpass":
            out[i:end] = _hp(x[i:end], fc, 2)
        else:  # bandpass
            out[i:end] = _lp(_hp(x[i:end], fc * 0.5, 2), fc * 2, 2)
    return out


def remove_dc(x, fc=38):
    """Remove DC offset with a gentle high-pass."""
    return _hp(x, fc, 2)


def limiter(x, ceiling=0.9, knee=1.5, attack_ms=0.5, release_ms=50):
    """Soft-knee limiter with envelope follower."""
    L = len(x)
    env = np.abs(x)
    # Envelope follower
    atk = np.exp(-1 / (attack_ms * 1e-3 * RATE))
    rel = np.exp(-1 / (release_ms * 1e-3 * RATE))
    env_f = np.zeros(L)
    e = 0.0
    for i in range(L):
        if env[i] > e:
            e = atk * e + (1 - atk) * env[i]
        else:
            e = rel * e + (1 - rel) * env[i]
        env_f[i] = e
    # Soft knee gain reduction
    over = np.maximum(env_f - ceiling + knee, 0)
    gain = np.where(over > 0, (ceiling - knee) / (ceiling - knee + over) ** (1/3), 1.0)
    return x * gain


def master(x, target_rms=.2, ceiling=.9):
    """Loop-safe leveling: tile x three times so filters see no seam, keep the centre copy.
    Now includes DC removal, soft-knee limiter, and lower ceiling for headroom."""
    L = len(x)
    y = np.tile(x.astype(np.float64), 3)
    y = _hp(y, 38, 2)  # DC removal
    # gentle RMS-ish compressor
    env = signal.sosfilt(signal.butter(1, 9.0 / NYQ, "low", output="sos"), y * y)
    rms = np.sqrt(np.maximum(env, 1e-9))
    thr = np.percentile(rms[L:2 * L], 85)
    gain = np.where(rms > thr, (rms / thr) ** (1 / 2.2 - 1), 1.0)
    y = y * gain
    y = y[L:2 * L]
    y -= y.mean()
    y *= target_rms / (np.sqrt(np.mean(y ** 2)) + 1e-9)
    y = np.tanh(y * 1.5) / np.tanh(1.5) * 1.0
    # Soft-knee limiter
    y = limiter(y, ceiling=ceiling, knee=ceiling * 0.15)
    pk = np.max(np.abs(y)) + 1e-9
    if pk > ceiling: y *= ceiling / pk
    return y.astype(np.float32)
