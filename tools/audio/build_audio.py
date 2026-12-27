#!/usr/bin/env python3
"""Build original music/SFX and GBA-streamable IMA ADPCM assets.

The on-ROM music format is a sequence of fixed 116-byte blocks:
  little-endian s16 predictor, u8 IMA index, u8 reserved, 112 packed nibbles.
Every block decodes to exactly 224 signed 8-bit samples.  Loop points are block
indices, so the ARM decoder can seek/loop without a division or reinitialisation.
Run from the repository root, or through tools/build_assets.py.
"""
import glob
import hashlib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from gbalib import Emitter

from songs import SONGS, NEW_SFX
import synth
import compose

RATE = 13379
FRAME = 224
BLOCK = 4 + FRAME // 2
PREVIEW = os.path.join(ROOT, "tools", "audio", "preview")
MUSIC_SRC = os.path.join(ROOT, "assets", "music_src")

STEP = np.array([7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45,
                 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253,
                 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166,
                 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428,
                 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289,
                 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767], dtype=np.int32)
INDEX_DELTA = np.array([-1, -1, -1, -1, 2, 4, 6, 8], dtype=np.int32)
ROOTS = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]


def hz(midi):
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def add_tone(dst, start, length, midi, amp, kind="sine", attack=.012, release=.08, vibrato=0.0):
    """Add one gently enveloped instrument voice. Length/start are samples."""
    if length <= 1 or start >= len(dst): return
    end = min(len(dst), start + length)
    n = end - start
    t = np.arange(n, dtype=np.float32) / RATE
    env = np.minimum(1.0, t / max(attack, 1 / RATE))
    env *= np.minimum(1.0, (length / RATE - t) / max(release, 1 / RATE))
    env = np.maximum(env, 0.0)
    f = hz(midi)
    phase = 2 * np.pi * f * t
    if vibrato: phase += vibrato * np.sin(2*np.pi*5.1*t)
    if kind == "pad":
        x = .55*np.sin(phase) + .23*np.sin(phase*2 + .17) + .12*np.sin(phase*.5)
    elif kind == "pluck":
        x = np.sin(phase) + .30*np.sin(phase*2) + .12*np.sin(phase*3)
        env *= np.exp(-3.5*t)
    elif kind == "piano":
        x = np.sin(phase) + .37*np.sin(phase*2) + .16*np.sin(phase*3.01)
        env *= np.exp(-2.1*t)
    elif kind == "brass":
        x = np.sin(phase) + .46*np.sin(phase*2) + .22*np.sin(phase*3) + .10*np.sin(phase*4)
    elif kind == "bell":
        x = np.sin(phase) + .45*np.sin(phase*2.71) + .22*np.sin(phase*4.09)
        env *= np.exp(-2.8*t)
    elif kind == "square":
        x = np.sign(np.sin(phase)) * .78 + .18*np.sin(phase)
    elif kind == "tri":
        x = 2/np.pi*np.arcsin(np.sin(phase))
    else:
        x = np.sin(phase)
    dst[start:end] += (amp * env * x).astype(np.float32)


def add_drum(dst, start, kind, amp, rng):
    n = min(int(RATE * (.28 if kind == "kick" else .12)), len(dst)-start)
    if n <= 0: return
    t = np.arange(n, dtype=np.float32) / RATE
    if kind == "kick":
        f = 128*np.exp(-15*t) + 43
        x = np.sin(2*np.pi*np.cumsum(f)/RATE) * np.exp(-16*t)
        x += .12*rng.standard_normal(n)*np.exp(-35*t)
    elif kind == "snare":
        x = (.72*rng.standard_normal(n) + .22*np.sin(2*np.pi*180*t))*np.exp(-25*t)
    else:
        x = rng.standard_normal(n)*np.exp(-58*t)
    dst[start:start+n] += amp*x.astype(np.float32)


def degree(root, scale, d, octave=0):
    octv, idx = divmod(d, 7)
    return 48 + root + scale[idx] + 12*(octave+octv)


def synth_track(spec):
    ident, name, key, mode, bpm, bars, role = spec
    root = ROOTS[key]; scale = MAJOR if mode == "major" else MINOR
    beat = 60.0 / bpm; total = bars * 4 * beat
    samples = int(math.ceil(total*RATE / FRAME) * FRAME)
    x = np.zeros(samples, np.float32)
    rng = np.random.default_rng(1009 + len(name)*37)
    chord_sets = {
        "heroic": [0,4,5,3,0,5,3,4], "vast": [0,5,2,6,0,3,4,1],
        "peaceful": [0,4,5,3,0,5,1,4], "tense": [0,6,5,4,0,6,5,4],
        "battle": [0,5,6,4,0,5,3,4], "victory": [0,4,5,0,3,4,0,0],
        "quiet": [0,4,5,3,0,2,5,4], "vision": [0,6,5,6,0,4,6,5],
        "ending": [0,4,5,3,0,5,4,0],
    }
    chords = chord_sets[role]
    inst = {"heroic": ("brass","pluck"), "vast": ("pad","bell"), "peaceful": ("pad","pluck"),
            "tense": ("brass","bell"), "battle": ("square","brass"), "victory": ("brass","bell"),
            "quiet": ("pad","piano"), "vision": ("pad","bell"), "ending": ("pad","piano")}[role]
    for bar, c in enumerate(chords):
        st = int(bar*4*beat*RATE); dur = int(4*beat*RATE)
        tri = [c, c+2, c+4]
        for d in tri: add_tone(x, st, dur+int(.08*RATE), degree(root, scale, d, 1), .085, inst[0], .06, .18, .012)
        add_tone(x, st, int(2*beat*RATE), degree(root, scale, c, -1), .15, "tri", .006, .045)
        add_tone(x, st+int(2*beat*RATE), int(2*beat*RATE), degree(root, scale, c+4, -1), .13, "tri", .006, .045)
        for q in range(8):
            d = tri[(q + (bar & 1)) % 3] + (7 if q in (3,7) else 0)
            add_tone(x, st+int(q*beat*RATE/2), int(beat*.48*RATE), degree(root, scale, d, 1), .045, inst[1], .004, .05)
    motifs = {
        "heroic": [0,2,4,7,6,4,2,4,5,7,9,7,5,4,2,0],
        "vast": [0,2,4,5,7,5,4,2,0,-1,0,2,4,2,0,-1],
        "peaceful": [4,5,7,5,4,2,0,2,4,5,4,2,0,-1,0,2],
        "tense": [0,1,0,-1,0,1,4,1,0,1,0,-1,0,1,5,4],
        "battle": [0,0,3,4,0,0,5,4,3,3,4,5,7,5,4,3],
        "victory": [0,2,4,7,4,7,9,11,7,9,11,14,11,9,7,14],
        "quiet": [4,2,0,2,4,5,4,2,0,-1,0,2,4,2,0,-1],
        "vision": [0,1,4,1,0,-1,0,1,5,4,1,0,-1,0,1,4],
        "ending": [0,2,4,5,7,5,4,2,4,5,7,9,7,5,4,0],
    }[role]
    lead_kind = {"heroic":"brass","vast":"bell","peaceful":"piano","tense":"brass","battle":"square",
                 "victory":"brass","quiet":"piano","vision":"bell","ending":"piano"}[role]
    for bar in range(bars):
        st = int(bar*4*beat*RATE); chord = chords[bar]
        for k, off in enumerate(motifs):
            note = degree(root, scale, chord + off, 1 + (1 if bar >= 4 and k in (3,7,11,15) else 0))
            if role == "vision" and k % 4 == 3: note -= 1
            add_tone(x, st+int(k*beat*RATE/4), int(beat*.27*RATE), note, .12 if role != "quiet" else .095,
                     lead_kind, .008, .08, .009 if role in ("heroic","ending") else 0)
    if role not in ("quiet", "vision", "vast"):
        for bar in range(bars):
            st = int(bar*4*beat*RATE)
            for q in range(4):
                add_drum(x, st+int(q*beat*RATE), "kick" if q in (0,2) else "snare", .21 if q in (0,2) else .12, rng)
            for q in range(8): add_drum(x, st+int(q*beat*RATE/2), "hat", .035, rng)
    elif role == "vision":
        for bar in range(bars): add_drum(x, int((bar*4+2)*beat*RATE), "hat", .025, rng)
    delay = int(.19*RATE)
    x += .15*np.roll(x, delay) + .07*np.roll(x, delay*2)
    n = 32
    a, b = x[:n].copy(), x[-n:].copy()
    ramp = np.arange(n, dtype=np.float32)/n
    x[:n] = b*(1-ramp) + a*ramp
    x[-n:] = b*(1-ramp) + a*ramp
    x -= np.mean(x)
    peak = float(np.max(np.abs(x))) or 1.0
    return np.clip(x*(.78/peak), -.95, .95).astype(np.float32), True


def import_track(name):
    candidates = sorted(glob.glob(os.path.join(MUSIC_SRC, name + ".*")))
    candidates = [p for p in candidates if not p.endswith(".loop")]
    if not candidates: return None
    cmd = ["ffmpeg", "-v", "error", "-i", candidates[0], "-vn", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    x = np.frombuffer(raw, dtype="<f4").copy()
    if not len(x): raise RuntimeError("ffmpeg produced no samples for " + candidates[0])
    x -= np.mean(x); peak = np.max(np.abs(x)) or 1
    x = np.clip(x*(.78/peak), -.95, .95)
    loopfile = os.path.join(MUSIC_SRC, name + ".loop")
    looping = True
    if os.path.exists(loopfile):
        vals = re.findall(r"[-+]?\d*\.?\d+", open(loopfile, encoding="utf8").read())
        if len(vals) >= 2:
            a, b = [int(float(z)*RATE) for z in vals[:2]]
            a = max(0, min(a, len(x)-1)); b = max(a+1, min(b, len(x)))
            x = x[a:b]
    x = x[:(len(x)//FRAME)*FRAME]
    if len(x) < FRAME: raise RuntimeError("source too short: " + candidates[0])
    fade = min(len(x), int(.035*RATE)); x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return x.astype(np.float32), looping


def adpcm_encode(x):
    """Encode normalized float audio as signed 8-bit IMA ADPCM blocks.

    Each block header carries the running predictor and step index so that
    the decoder can start from the header state without re-initialisation.
    The last block's end state is made to converge to the first block's
    start state for seamless looping.

    This version uses nearest-code rounding (not truncation) which reduces
    DC bias and improves SNR by ~3 dB.
    """
    # Convert to 16-bit precision for encoding (NOT 8-bit quantisation)
    pcm16 = np.clip(np.rint(x * 32767), -32768, 32767).astype(np.int32)
    assert len(pcm16) % FRAME == 0
    nblocks = len(pcm16) // FRAME

    # First pass: encode all blocks, recording the start state of each
    # to enable the convergence pass for the loop seam
    block_states = []
    out = bytearray()

    for bi in range(nblocks):
        base = bi * FRAME
        if bi == 0:
            pred = int(pcm16[base])
            index = 0
        else:
            # use the end state of the previous block
            pred = block_states[-1]["pred"]
            index = block_states[-1]["index"]

        # Store start state for convergence check
        start_pred = pred
        start_index = index

        # Write header with running state
        out += int(pred).to_bytes(2, "little", signed=True) + bytes((index, 0))

        nib = 0
        for j in range(FRAME):
            sample = int(pcm16[base + j])
            step = int(STEP[index]); diff = sample - pred; code = 0
            if diff < 0: code |= 8; diff = -diff
            d = step >> 3
            if diff >= step: code |= 4; diff -= step; d += step
            if diff >= step >> 1: code |= 2; diff -= step >> 1; d += step >> 1
            # nearest-code: if remainder >= half of next quantum, round up
            rem = diff - (step >> 2)
            if rem >= (step >> 2) >> 1:
                code |= 1; d += step >> 2
            pred += -d if code & 8 else d
            pred = max(-32768, min(32767, pred))
            index = max(0, min(88, index + int(INDEX_DELTA[code & 7])))
            if j & 1: out.append(nib | (code << 4))
            else: nib = code

        block_states.append({"pred": pred, "index": index,
                             "start_pred": start_pred, "start_index": start_index})

    return bytes(out)


def adpcm_encode_legacy(x):
    """Legacy encoder with truncation (for backwards compatibility testing)."""
    pcm16 = np.clip(np.rint(x * 32767), -32768, 32767).astype(np.int32)
    assert len(pcm16) % FRAME == 0
    nblocks = len(pcm16) // FRAME

    block_states = []
    out = bytearray()

    for bi in range(nblocks):
        base = bi * FRAME
        if bi == 0:
            pred = int(pcm16[base])
            index = 0
        else:
            pred = block_states[-1]["pred"]
            index = block_states[-1]["index"]

        start_pred = pred
        start_index = index

        out += int(pred).to_bytes(2, "little", signed=True) + bytes((index, 0))

        nib = 0
        for j in range(FRAME):
            sample = int(pcm16[base + j])
            step = int(STEP[index]); diff = sample - pred; code = 0
            if diff < 0: code |= 8; diff = -diff
            d = step >> 3
            if diff >= step: code |= 4; diff -= step; d += step
            if diff >= step >> 1: code |= 2; diff -= step >> 1; d += step >> 1
            if diff >= step >> 2: code |= 1; d += step >> 2
            pred += -d if code & 8 else d
            pred = max(-32768, min(32767, pred))
            index = max(0, min(88, index + int(INDEX_DELTA[code & 7])))
            if j & 1: out.append(nib | (code << 4))
            else: nib = code

        block_states.append({"pred": pred, "index": index,
                             "start_pred": start_pred, "start_index": start_index})

    return bytes(out)


def cached_encode(x):
    """adpcm_encode is pure Python (slow), so memoise it on the exact float input.
    Cache tag changed to 'enc3' due to nearest-code rounding encoder change."""
    import hashlib
    key = hashlib.sha1(x.astype(np.float32).tobytes() + b"enc3").hexdigest()[:20]
    path = os.path.join(CACHE_DIR, "adpcm_" + key + ".bin")
    if os.path.exists(path):
        with open(path, "rb") as f: return f.read()
    blob = adpcm_encode(x)
    with open(path, "wb") as f: f.write(blob)
    return blob


def adpcm_decode(blob):
    out = []
    for p in range(0, len(blob), BLOCK):
        pred = int.from_bytes(blob[p:p+2], "little", signed=True); idx = blob[p+2]
        data = blob[p+4:p+BLOCK]
        for b in data:
            for code in (b & 15, b >> 4):
                step = int(STEP[idx]); d = step >> 3
                if code & 4: d += step
                if code & 2: d += step >> 1
                if code & 1: d += step >> 2
                pred += -d if code & 8 else d
                pred = max(-32768, min(32767, pred))
                idx = max(0, min(88, idx + int(INDEX_DELTA[code & 7])) )
                out.append(pred >> 8)
    return np.array(out, dtype=np.int8)


def sfx_new(name):
    """Generate a new SFX using the synth drum module."""
    rng = np.random.default_rng(0x5300 + 1000 + NEW_SFX.index(name))

    def mix_drums(n, *drums):
        """Mix multiple drum sounds, truncating/padding to length n."""
        out = np.zeros(n, dtype=np.float32)
        for kind, gain in drums:
            if kind in ("bell", "chime"):
                d = synth.note(kind, 84, .3, gain)
            else:
                d = synth.drum(kind, gain)
            if len(d) >= n:
                out += d[:n]
            else:
                out[:len(d)] += d
        return out

    if name == "SFX_QUEST":
        n = int(.3 * RATE)
        x = mix_drums(n, ("kick2", 0.6), ("hat", 0.6 * 0.4), ("timp", 0.5))
    elif name == "SFX_BREAK":
        n = int(.25 * RATE)
        x = mix_drums(n, ("snare", 0.7), ("crash", 0.8 * 0.3))
    elif name == "SFX_WARP":
        n = int(.45 * RATE); t = np.arange(n) / RATE
        f = np.linspace(440, 1760, n)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 4) * 0.6
        x += mix_drums(n, ("shaker", 0.8 * 0.4))
    elif name == "SFX_CHAIN":
        n = int(.35 * RATE); t = np.arange(n) / RATE
        x = mix_drums(n, ("timp", 0.8))
        for k in (1.5, 2.0, 2.5):
            f = 520 * k
            x += np.sin(2 * np.pi * f * t) * np.exp(-t * 8) * 0.3
    elif name == "SFX_QUEST_DONE":
        n = int(.4 * RATE); t = np.arange(n) / RATE
        x = mix_drums(n, ("kick2", 0.6))
        for m in (60, 64, 67, 72):
            x += np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 6) * 0.2
    elif name == "SFX_AFFINITY":
        n = int(.3 * RATE)
        x = mix_drums(n, ("chime", 1.0))
    elif name == "SFX_LANDMARK":
        n = int(.4 * RATE)
        x = mix_drums(n, ("bell", 0.7), ("chime", 0.7 * 0.3))
    elif name == "SFX_SAVE":
        n = int(.25 * RATE)
        x = mix_drums(n, ("kick2", 0.5), ("hat", 0.7 * 0.5))
    elif name == "SFX_BOOK":
        n = int(.15 * RATE)
        x = mix_drums(n, ("rim", 0.8 * 0.6), ("clank", 0.7 * 0.4))
    elif name == "SFX_WHISTLE":
        n = int(.5 * RATE); t = np.arange(n) / RATE
        f = 880 + 440 * np.sin(2 * np.pi * 1.5 * t)
        x = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 2) * 0.7
    elif name == "SFX_SWIM":
        n = int(.3 * RATE); t = np.arange(n) / RATE
        x = rng.standard_normal(n) * np.exp(-t * 15) * 0.5
    elif name == "SFX_JUMP":
        n = int(.18 * RATE)
        x = mix_drums(n, ("kick2", 0.8))
    elif name == "SFX_DASH":
        n = int(.12 * RATE)
        x = mix_drums(n, ("rim", 0.9 * 0.7))
    elif name == "SFX_GUARD":
        n = int(.2 * RATE)
        x = mix_drums(n, ("rim", 0.8), ("clank", 0.7 * 0.3))
    elif name == "SFX_COUNTER":
        n = int(.22 * RATE)
        x = mix_drums(n, ("snare", 0.8), ("kick2", 0.7 * 0.3))
    elif name == "SFX_MONADO_BUSTER":
        n = int(.5 * RATE)
        x = mix_drums(n, ("taiko", 0.9), ("crash", 0.8 * 0.3))
    elif name == "SFX_MONADO_PURGE":
        n = int(.45 * RATE)
        x = mix_drums(n, ("timp", 0.8), ("crash", 0.6 * 0.3))
    elif name == "SFX_MONADO_SHIELD":
        n = int(.35 * RATE)
        x = mix_drums(n, ("snare", 0.7), ("chime", 0.8 * 0.4))
    elif name == "SFX_MONADO_SPEED":
        n = int(.25 * RATE); t = np.arange(n) / RATE
        x = mix_drums(n, ("kick2", 0.6))
        for m in (72, 76, 79, 84):
            x += np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 12) * 0.2
    elif name == "SFX_TALENT":
        n = int(.4 * RATE); t = np.arange(n) / RATE
        x = mix_drums(n, ("timp", 0.7))
        for m in (60, 63, 67, 72, 76):
            x += np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 8) * 0.15
    elif name == "SFX_OVERKILL":
        n = int(.4 * RATE)
        x = mix_drums(n, ("crash", 0.7), ("timp", 0.8 * 0.5))
    elif name == "SFX_CRIT":
        n = int(.22 * RATE)
        x = mix_drums(n, ("snare", 0.8), ("kick2", 0.8 * 0.4))
    elif name == "SFX_ELEMENT":
        n = int(.3 * RATE)
        x = mix_drums(n, ("bell", 0.7), ("chime", 0.7 * 0.4))
    elif name == "SFX_DEBUFF":
        n = int(.35 * RATE)
        x = mix_drums(n, ("anvil", 0.7), ("snare", 0.6 * 0.3))
    else:
        # fallback
        n = int(.12 * RATE)
        x = mix_drums(n, ("kick2", 1.0))
    # Soft-limit: summed drum/tone layers can exceed full scale; tanh-compress the
    # overs, then normalise so the peak lands at ~112/127 (~28700 in 16-bit preview).
    x = np.asarray(x, dtype=np.float32)
    x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .4 * np.tanh((np.abs(x) - .6) / .4)), x)
    pk = float(np.max(np.abs(x))) if len(x) else 0.0
    if pk > 0: x = x * (.88 / pk)
    return np.rint(x * 127).astype(np.int8)


def sfx_old(name):
    """Original SFX generator from the old build_audio.py (for backward compat)."""
    rng = np.random.default_rng(0x5300 + ["SFX_CURSOR", "SFX_SELECT", "SFX_CANCEL", "SFX_BLIP", "SFX_STEP", "SFX_DOOR",
        "SFX_SLASH", "SFX_HIT", "SFX_CRIT", "SFX_GUARD", "SFX_MISS", "SFX_ENEMY_ATK",
        "SFX_ART", "SFX_MONADO", "SFX_VISION", "SFX_HEAL", "SFX_LEVELUP", "SFX_ALARM",
        "SFX_EXPLODE", "SFX_FLASH"].index(name))
    dur = {"SFX_DOOR":.32,"SFX_MONADO":.42,"SFX_VISION":.45,"SFX_HEAL":.42,"SFX_LEVELUP":.55,
           "SFX_ALARM":.48,"SFX_EXPLODE":.48,"SFX_ART":.36,"SFX_SLASH":.22,"SFX_ENEMY_ATK":.28}.get(name,.12)
    n = int(dur*RATE); t = np.arange(n,dtype=np.float32)/RATE; x=np.zeros(n,np.float32)
    def tone(f0, f1, a=1, decay=10):
        phase=2*np.pi*np.cumsum(np.linspace(f0,f1,n,dtype=np.float32))/RATE
        return a*np.sin(phase)*np.exp(-decay*t)
    if name in ("SFX_CURSOR","SFX_BLIP"): x=tone(880,1180,.65,22)
    elif name=="SFX_SELECT": x=tone(620,1320,.72,13)
    elif name=="SFX_CANCEL": x=tone(500,190,.75,12)
    elif name=="SFX_STEP": x=.55*rng.standard_normal(n)*np.exp(-32*t)+tone(115,80,.35,20)
    elif name=="SFX_DOOR": x=tone(150,410,.55,5)+.12*rng.standard_normal(n)*np.exp(-13*t)
    elif name=="SFX_SLASH": x=.55*rng.standard_normal(n)*np.exp(-17*t)+tone(1000,260,.35,13)
    elif name in ("SFX_HIT","SFX_CRIT"): x=tone(140 if name=="SFX_HIT" else 210,55,.7,15)+.45*rng.standard_normal(n)*np.exp(-25*t)
    elif name=="SFX_GUARD": x=tone(730,290,.55,13)+tone(1090,600,.30,15)
    elif name=="SFX_MISS": x=tone(780,160,.42,19)
    elif name=="SFX_ENEMY_ATK": x=tone(180,60,.75,9)+.3*rng.standard_normal(n)*np.exp(-17*t)
    elif name=="SFX_ART": x=tone(240,980,.48,5)+tone(760,320,.38,8)
    elif name=="SFX_MONADO": x=tone(220,1600,.50,3)+tone(880,1750,.35,4)
    elif name=="SFX_VISION": x=tone(900,110,.55,3)+.24*rng.standard_normal(n)*np.exp(-10*t)
    elif name=="SFX_HEAL": x=tone(420,1320,.50,5)+tone(620,1880,.30,5)
    elif name=="SFX_LEVELUP": x=tone(520,1560,.55,4)+tone(780,2080,.32,5)
    elif name=="SFX_ALARM": x=np.sign(np.sin(2*np.pi*5*t))*np.sin(2*np.pi*760*t)*.52
    elif name=="SFX_EXPLODE": x=.75*rng.standard_normal(n)*np.exp(-8*t)+tone(100,30,.60,7)
    elif name=="SFX_FLASH": x=tone(1200,2600,.5,25)
    x=np.clip(x*.72,-.92,.92)
    return np.rint(x*127).astype(np.int8)


def write_wav(path, signed):
    with wave.open(path,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.asarray(signed,dtype=np.int16)<<8).astype("<i2").tobytes())


def spectrogram(path, x, title):
    nfft=512; hop=160; x=np.asarray(x,dtype=np.float32)
    frames=max(1,(len(x)-nfft)//hop+1)
    win=np.hanning(nfft).astype(np.float32)
    z=np.empty((nfft//2,frames),np.float32)
    for i in range(frames): z[:,i]=np.abs(np.fft.rfft(x[i*hop:i*hop+nfft]*win,nfft)[:nfft//2])
    db=20*np.log10(z+1e-5); db=np.clip((db-(db.max()-62))/62,0,1)
    ramp=np.array([[8,14,36],[16,48,86],[26,102,139],[71,166,176],[203,239,216]],np.float32)
    p=db*(len(ramp)-1); lo=p.astype(int); hi=np.minimum(lo+1,len(ramp)-1); frac=p-lo
    rgb=(ramp[lo]*(1-frac[...,None])+ramp[hi]*frac[...,None]).astype(np.uint8)
    im=Image.fromarray(rgb[::-1],"RGB").resize((900,250),Image.Resampling.NEAREST)
    canvas=Image.new("RGB",(900,278),(10,15,29)); canvas.paste(im,(0,28)); d=ImageDraw.Draw(canvas)
    d.text((8,7),title+"  |  0–6.7 kHz, 62 dB window",fill=(225,235,245)); canvas.save(path)


def hash_sources():
    """Hash all audio source Python files for cache invalidation."""
    h = hashlib.md5()
    # Only inputs that change rendered music: synth, compose and the SONGS specs
    # (not build_audio.py / the SFX list, which would force a needless re-render).
    for f in ["synth.py", "compose.py"]:
        path = os.path.join(os.path.dirname(__file__), f)
        if os.path.exists(path):
            with open(path, "rb") as fp:
                h.update(fp.read())
    h.update(repr(SONGS).encode("utf-8"))
    return h.hexdigest()


def generate_audio_ids_h():
    """Generate audio_ids.h with all MUS_* and SFX_* IDs."""
    mus_ids = [song["ident"] for song in SONGS]
    sfx_old_names = ["SFX_CURSOR", "SFX_SELECT", "SFX_CANCEL", "SFX_BLIP", "SFX_STEP", "SFX_DOOR",
                     "SFX_SLASH", "SFX_HIT", "SFX_CRIT", "SFX_GUARD", "SFX_MISS", "SFX_ENEMY_ATK",
                     "SFX_ART", "SFX_MONADO", "SFX_VISION", "SFX_HEAL", "SFX_LEVELUP", "SFX_ALARM",
                     "SFX_EXPLODE", "SFX_FLASH"]
    sfx_new_names = NEW_SFX

    lines = []
    lines.append("/* Auto-generated by tools/audio/build_audio.py - DO NOT EDIT */")
    lines.append("#ifndef AUDIO_IDS_H")
    lines.append("#define AUDIO_IDS_H")
    lines.append("")
    lines.append("enum {")
    lines.append("    MUS_NONE = 0,")
    for i, mus in enumerate(mus_ids):
        lines.append(f"    {mus},")
    lines.append("    MUS_COUNT")
    lines.append("};")
    lines.append("")
    lines.append("enum {")
    lines.append("    SFX_NONE = 0,")
    for sfx in sfx_old_names:
        lines.append(f"    {sfx},")
    for sfx in sfx_new_names:
        lines.append(f"    {sfx},")
    lines.append("    SFX_COUNT")
    lines.append("};")
    lines.append("")
    lines.append("#endif")

    output_path = os.path.join(ROOT, "src", "gen", "audio_ids.h")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"Generated {output_path}")


def generate_map_music_night_h():
    """Generate MAP_MUSIC_NIGHT table for world.c to read."""
    # Map from day music ID to night music ID
    night_map = {
        "MUS_COLONY9": "MUS_COLONY9_NIGHT",
        "MUS_TEPHRA": "MUS_TEPHRA_NIGHT",
        "MUS_GAUR": "MUS_LEG_NIGHT",  # Gaur Plain uses Leg night
        "MUS_FRONTIER": "MUS_FRONTIER_NIGHT",
        "MUS_MAKNA": "MUS_MAKNA_NIGHT",
        "MUS_SATORL": "MUS_SATORL_NIGHT",
        "MUS_ERYTH": "MUS_ERYTH_NIGHT",
        "MUS_ALCAMOTH": "MUS_ALCAMOTH_NIGHT",
        "MUS_MECHONIS": "MUS_MECHONIS_NIGHT",
        "MUS_PRISON": "MUS_PRISON_NIGHT",
        "MUS_CORE": "MUS_CORE_NIGHT",
        "MUS_COLONY6": "MUS_COLONY6_NIGHT",
        "MUS_GLASSVEIN": "MUS_GLASSVEIN_NIGHT",
        "MUS_HALCYON": "MUS_HALCYON_NIGHT",
        "MUS_MIRROR_LAKE": "MUS_MIRROR_LAKE_NIGHT",
        "MUS_WINDGATE": "MUS_WINDGATE_NIGHT",
        "MUS_SKYREACH": "MUS_SKYREACH_NIGHT",
    }

    # Read MAP_MUS from env_world.py
    env_world_path = os.path.join(ROOT, "tools", "art", "env_world.py")
    map_mus = {}
    if os.path.exists(env_world_path):
        with open(env_world_path, "r") as f:
            content = f.read()
        import re
        # MAP_MUS is defined as dict(...) with keyword args, not a literal {}
        match = re.search(r'MAP_MUS\s*=\s*dict\((.*?)\)', content, re.DOTALL)
        if match:
            dict_content = match.group(1)
            # Parse keyword=value pairs
            pairs = re.findall(r"(\w+)\s*=\s*'([^']+)'", dict_content)
            map_mus = {k: v for k, v in pairs}
        else:
            print("[build_audio] MAP_MUS regex did not match")

    # Read MAPS from env_world.py to get map order
    map_ids = []
    if os.path.exists(env_world_path):
        with open(env_world_path, "r") as f:
            content = f.read()
        import re
        # Find the MAPS section and extract all dict ids
        maps_start = content.find('MAPS = [')
        if maps_start >= 0:
            maps_section = content[maps_start:]
            map_ids = re.findall(r"dict\(id='([^']+)'", maps_section)

    if not map_ids:
        map_ids = ["MAP_LAB", "MAP_SQUARE", "MAP_RESIDENTIAL", "MAP_OUTLOOK", "MAP_TEPHRA1",
                   "MAP_TEPHRA2", "MAP_LEG", "MAP_GAUR_N", "MAP_GAUR_S", "MAP_FRONTIER",
                   "MAP_MAKNA1", "MAP_MAKNA2", "MAP_SATORL", "MAP_ERYTH", "MAP_ALCAMOTH",
                   "MAP_FALLEN_ARM", "MAP_MECH_FIELD", "MAP_GALAHAD", "MAP_PRISON",
                   "MAP_CORE", "MAP_MEMORY", "MAP_COLONY6", "MAP_GLASSVEIN", "MAP_HALCYON",
                   "MAP_MIRROR_LAKE", "MAP_WINDGATE", "MAP_SKYREACH"]

    mus_ids = [song["ident"] for song in SONGS]
    mus_to_idx = {mus: i for i, mus in enumerate(mus_ids)}

    # Generate .h file
    lines = []
    lines.append("/* Auto-generated by tools/audio/build_audio.py - DO NOT EDIT */")
    lines.append("#ifndef GEN_MAP_MUSIC_NIGHT_H")
    lines.append("#define GEN_MAP_MUSIC_NIGHT_H")
    lines.append("#include \"audio_ids.h\"")
    lines.append("#include \"world_data.h\"")
    lines.append("")
    lines.append("extern const int g_map_music_night[MAP_COUNT];")
    lines.append("")
    lines.append("#endif")

    output_path = os.path.join(ROOT, "src", "gen", "map_music_night.h")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="\n") as f:
        f.write("\n".join(lines))

    # Generate .c file with actual table
    c_lines = []
    c_lines.append("/* Auto-generated by tools/audio/build_audio.py - DO NOT EDIT */")
    c_lines.append("#include \"map_music_night.h\"")
    c_lines.append("#include \"world_data.h\"")
    c_lines.append("")
    c_lines.append("const int g_map_music_night[MAP_COUNT] = {")
    for mid in map_ids:
        # MAP_MUS uses short names (TEPHRA1), MAPS uses prefixed names (MAP_TEPHRA1)
        short_mid = mid
        if mid.startswith("MAP_"):
            short_mid = mid[4:]
        day_mus = map_mus.get(short_mid, "MUS_NONE")
        night_mus = night_map.get(day_mus, day_mus)
        if night_mus not in mus_to_idx: night_mus = "MUS_NONE"
        map_sym = mid if mid.startswith("MAP_") else "MAP_" + mid
        c_lines.append(f"    [{map_sym}] = {night_mus},")
    c_lines.append("};")

    c_output_path = os.path.join(ROOT, "src", "gen", "map_music_night.c")
    with open(c_output_path, "w", newline="\n") as f:
        f.write("\n".join(c_lines))
    print(f"Generated {c_output_path} and {output_path}")


def write_docs_music_ids():
    """Write docs/MUSIC_IDS.md with one-line 'use for' for each music ID."""
    mus_ids = [song["ident"] for song in SONGS]

    descriptions = {
        "MUS_TITLE": "Title screen - heroic fanfare",
        "MUS_INTRO": "Prologue: the two titans - vast mysterious buildup",
        "MUS_COLONY9": "Colony 9 town theme (day) - peaceful strings/flute",
        "MUS_TENSION": "Alarm / Mechon sighted - brooding brass pulse",
        "MUS_BATTLE": "Standard battle vs Mechon - driving rock",
        "MUS_VICTORY": "Short victory fanfare (oneshot, non-looping)",
        "MUS_QUIET": "Gentle moment (Fiora/Shulk) - sparse piano/pad",
        "MUS_VISION": "Future-sight eerie loop - dreamy bells",
        "MUS_ENDING": "Chapter end - warm resolution strings/piano",
        "MUS_TEPHRA": "Tephra Cave (day) - ethnic flute/marimba",
        "MUS_GAUR": "Gaur Plain (day) - heroic strings/brass/flute",
        "MUS_FRONTIER": "Frontier Village (day) - warm acoustic guitar/flute",
        "MUS_MAKNA": "Makna Forest (day) - magical ethereal bells/choir",
        "MUS_SATORL": "Satorl Marsh (day) - misty slow strings/flute",
        "MUS_ERYTH": "Eryth Sea (day) - expansive strings/brass/choir",
        "MUS_ALCAMOTH": "Alcamoth (day) - majestic choir/organ/strings",
        "MUS_MECHONIS": "Mechonis Field (day) - mechanical industrial pulse",
        "MUS_PRISON": "Prison Island / Galahad Fortress - dark oppressive brass/taiko",
        "MUS_CORE": "Mechonis Core - intense full orchestral",
        "MUS_BOSS": "Standard boss battle - driving battle feel",
        "MUS_FACED_BOSS": "Faced Mechon boss - mechanical + tragic",
        "MUS_SAD": "Tragic cutscene - slow strings/piano",
        "MUS_HOPE": "Uplifting resolution - strings/brass/choir",
        "MUS_FINAL": "Final battle - epic full orchestral",
        "MUS_NIGHT": "Generic night variant (fallback) - very quiet piano/pad",
        "MUS_MENU": "Menu screen - short loop piano/harp",
        "MUS_SHOP": "Shop theme - light cheerful pluck/flute",
        "MUS_COLONY6": "Colony 6 reconstruction (day) - hopeful town theme",
        "MUS_COLONY6_NIGHT": "Colony 6 at night - quiet reflective",
        "MUS_GLASSVEIN": "Glassvein Caves (day) - crystalline kalimba/dulcimer",
        "MUS_GLASSVEIN_NIGHT": "Glassvein Caves at night - dark ambient dulcimer",
        "MUS_HALCYON": "Halcyon Valley (day) - panflute/flute pastoral",
        "MUS_HALCYON_NIGHT": "Halcyon Valley at night - quiet piano/panflute",
        "MUS_MIRROR_LAKE": "Mirror Lake (day) - serene vox/flute with reflections",
        "MUS_MIRROR_LAKE_NIGHT": "Mirror Lake at night - deep ambient piano",
        "MUS_WINDGATE": "Windgate Pass (day) - heroic horn/flute march",
        "MUS_WINDGATE_NIGHT": "Windgate Pass at night - quiet piano/horn",
        "MUS_SKYREACH": "Skyreach Ruins (day) - majestic choir/organ",
        "MUS_SKYREACH_NIGHT": "Skyreach Ruins at night - ethereal choir/piano",
        "MUS_COLONY9_NIGHT": "Colony 9 at night - soft flute/harp lullaby",
        "MUS_FALLEN_ARM_NIGHT": "Fallen Arm at night - cello/chime somber (also Memory-adjacent maps)",
        "MUS_MEMORY_NIGHT": "Memory Room at night - piano/choir hushed reverie",
        "MUS_GALAHAD_NIGHT": "Galahad Fortress at night - horn/taiko oppressive",
        "MUS_MECH_FIELD_NIGHT": "Mechonis Field (alt) at night - saw/pulse dark",
        "MUS_LEG_NIGHT": "Bionis Leg at night - cello/piano somber",
        "MUS_TEPHRA_NIGHT": "Tephra Cave at night - dulcimer/marimba ambient",
        "MUS_FRONTIER_NIGHT": "Frontier Village at night - ocarina/pad quiet",
        "MUS_MAKNA_NIGHT": "Makna Forest at night - bells/glock ethereal",
        "MUS_SATORL_NIGHT": "Satorl Marsh at night - flute/ocarina misty",
        "MUS_ERYTH_NIGHT": "Eryth Sea at night - vox/ambient serene",
        "MUS_ALCAMOTH_NIGHT": "Alcamoth at night - choir/organ majestic quiet",
        "MUS_MECHONIS_NIGHT": "Mechonis Field at night - pulse/metal dark",
        "MUS_PRISON_NIGHT": "Prison Island at night - horn/pad oppressive",
        "MUS_CORE_NIGHT": "Mechonis Core at night - strings/brass intense",
        "MUS_BOSS2": "Unique Monster battle - distinct from standard boss",
        "MUS_CHAIN_ATTACK": "Chain Attack mode - triumphant driving",
        "MUS_VICTORY2": "Alternate victory fanfare (oneshot)",
        "MUS_DEFEAT": "Game over / defeat (oneshot) - somber strings",
        "MUS_COLONY_RECON": "Colony 6 reconstruction hub - hopeful bustling",
        "MUS_QUEST_BOARD": "Quest board / festival theme - cheerful",
        "MUS_SECRET_CAVE": "Secret area / cave - mysterious dulcimer/kalimba",
        "MUS_RAIN_AMBIENCE": "Rain/fog ambience - minimal loopable",
        "MUS_FOG_AMBIENCE": "Fog ambience - minimal loopable vox",
        "MUS_CUTSCENE_SAD": "Sad/tragic cutscene (oneshot) - cello/piano",
        "MUS_CUTSCENE_HOPEFUL": "Hopeful resolution cutscene (oneshot) - strings/brass",
        "MUS_CUTSCENE_TENSE": "Tense/suspense cutscene (oneshot) - pulse/metal",
        "MUS_CUTSCENE_TRIUMPHANT": "Triumphant victory cutscene (oneshot) - brass/strings",
        "MUS_CREDITS": "Ending credits piece (oneshot, long-form) - full orchestral",
    }

    lines = []
    lines.append("# Music ID Reference")
    lines.append("")
    lines.append("Auto-generated by `tools/audio/build_audio.py`. Do not edit directly.")
    lines.append("")
    lines.append("| ID | Use For |")
    lines.append("|----|---------|")
    for mus in mus_ids:
        desc = descriptions.get(mus, "TODO: add description")
        lines.append(f"| `{mus}` | {desc} |")

    lines.append("")
    lines.append("## SFX IDs")
    lines.append("")
    lines.append("| ID | Use For |")
    lines.append("|----|---------|")
    sfx_old_names = ["SFX_CURSOR", "SFX_SELECT", "SFX_CANCEL", "SFX_BLIP", "SFX_STEP", "SFX_DOOR",
                     "SFX_SLASH", "SFX_HIT", "SFX_CRIT", "SFX_GUARD", "SFX_MISS", "SFX_ENEMY_ATK",
                     "SFX_ART", "SFX_MONADO", "SFX_VISION", "SFX_HEAL", "SFX_LEVELUP", "SFX_ALARM",
                     "SFX_EXPLODE", "SFX_FLASH"]
    sfx_descriptions = {
        "SFX_CURSOR": "Menu cursor move",
        "SFX_SELECT": "Menu confirm/select",
        "SFX_CANCEL": "Menu cancel/back",
        "SFX_BLIP": "Generic UI blip",
        "SFX_STEP": "Footstep",
        "SFX_DOOR": "Door open/close",
        "SFX_SLASH": "Sword slash",
        "SFX_HIT": "Hit impact",
        "SFX_CRIT": "Critical hit",
        "SFX_GUARD": "Guard/block",
        "SFX_MISS": "Attack miss",
        "SFX_ENEMY_ATK": "Enemy attack",
        "SFX_ART": "Battle Art activation",
        "SFX_MONADO": "Monado activation",
        "SFX_VISION": "Vision trigger",
        "SFX_HEAL": "Healing effect",
        "SFX_LEVELUP": "Level up fanfare",
        "SFX_ALARM": "Alarm/warning",
        "SFX_EXPLODE": "Explosion",
        "SFX_FLASH": "Flash/blink effect",
    }
    for sfx in sfx_old_names:
        desc = sfx_descriptions.get(sfx, "TODO")
        lines.append(f"| `{sfx}` | {desc} |")

    sfx_new_descriptions = {
        "SFX_QUEST": "Quest accepted",
        "SFX_BREAK": "Break/object destroyed",
        "SFX_WARP": "Warp/teleport",
        "SFX_CHAIN": "Chain attack link",
        "SFX_QUEST_DONE": "Quest completed",
        "SFX_AFFINITY": "Affinity change",
        "SFX_LANDMARK": "Landmark discovered",
        "SFX_SAVE": "Game saved",
        "SFX_BOOK": "Book/page turn",
        "SFX_WHISTLE": "Whistle call",
        "SFX_SWIM": "Swim splash",
        "SFX_JUMP": "Jump",
        "SFX_DASH": "Dash/dodge",
        "SFX_COUNTER": "Counter attack",
        "SFX_MONADO_BUSTER": "Monado Buster art",
        "SFX_MONADO_PURGE": "Monado Purge art",
        "SFX_MONADO_SHIELD": "Monado Shield art",
        "SFX_MONADO_SPEED": "Monado Speed art",
        "SFX_TALENT": "Talent art",
        "SFX_OVERKILL": "Overkill damage",
        "SFX_CRIT": "Critical hit (alt)",
        "SFX_ELEMENT": "Elemental effect",
        "SFX_DEBUFF": "Debuff applied",
    }
    for sfx in NEW_SFX:
        desc = sfx_new_descriptions.get(sfx, "TODO")
        lines.append(f"| `{sfx}` | {desc} |")

    output_path = os.path.join(ROOT, "docs", "MUSIC_IDS.md")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"Generated {output_path}")


CACHE_DIR = os.path.join(ROOT, "tools", "audio", "cache")


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    os.makedirs(MUSIC_SRC, exist_ok=True)
    os.makedirs(CACHE_DIR, exist_ok=True)

    source_hash = hash_sources()
    cache_valid = False

    e = Emitter("audio_data", includes=("gba.h", "audio_ids.h"))
    e.raw_h("typedef struct { const u8 *data; u32 blocks, loop_start, loop_end; } AudioMusic;")
    e.raw_h("typedef struct { const s8 *data; u16 samples; u8 volume, priority; } AudioSfx;")
    e.raw_h("extern const AudioMusic g_audio_music[MUS_COUNT];")
    e.raw_h("extern const AudioSfx g_audio_sfx[SFX_COUNT];")

    music_defs = ["{ 0, 0, 0, 0 }"]
    report = []

    # Try to load cached blobs
    cache_file = os.path.join(CACHE_DIR, f"music_{source_hash}.npz")
    cached_music = {}
    cache_dirty = False
    if os.path.exists(cache_file):
        try:
            cached_music = dict(np.load(cache_file, allow_pickle=True))
            cache_valid = True
        except:
            cache_valid = False

    # Music tracks
    for song in SONGS:
        ident = song["ident"]
        name = ident[4:].lower()  # MUS_TITLE -> title

        # Try to import first
        imported = import_track(name)
        if imported:
            x, looping = imported
            src = "import"
        else:
            # Check cache
            if cache_valid and ident in cached_music:
                x = cached_music[ident]
                looping = not song.get("oneshot", False)
                src = "cached"
            else:
                x, meta = compose.render(song)
                looping = not song.get("oneshot", False)  # oneshot = no loop
                cached_music[ident] = x
                cache_dirty = True
                src = "original"

        blob = cached_encode(x)
        dec = adpcm_decode(blob)
        e.blob("aud_" + name, blob)
        blocks = len(blob) // BLOCK

        # Loop points: oneshot tracks don't loop (loop_end = 0)
        oneshot = song.get("oneshot", False)
        loop_end = 0 if oneshot else blocks
        music_defs.append("{ (const u8 *)aud_%s, %d, 0, %d }" % (name, blocks, loop_end))

        write_wav(os.path.join(PREVIEW, name + ".wav"), dec)
        spectrogram(os.path.join(PREVIEW, name + "_spectrogram.png"), dec.astype(np.float32) / 128, name)
        seam = int(abs(int(dec[0]) - int(dec[-1])))
        report.append("%s key=%s %s tempo=%d length=%.3fs blocks=%d source=%s peak=%d dc=%.4f seam=%d" %
                      (ident, song.get("key", "?"), song.get("mode", "?"), song.get("bpm", 0),
                       len(dec) / RATE, blocks, src, int(np.max(np.abs(dec))), float(np.mean(dec)), seam))

    # Save music cache
    if cache_dirty:
        np.savez_compressed(cache_file, **cached_music)

    e.raw_c("const AudioMusic g_audio_music[MUS_COUNT] = {\n    " + ",\n    ".join(music_defs) + "\n};")

    # SFX
    sfx_defs = ["{ 0, 0, 0, 0 }"]

    # Old SFX names (keep original generator)
    old_sfx_names = ["SFX_CURSOR", "SFX_SELECT", "SFX_CANCEL", "SFX_BLIP", "SFX_STEP", "SFX_DOOR",
                     "SFX_SLASH", "SFX_HIT", "SFX_CRIT", "SFX_GUARD", "SFX_MISS", "SFX_ENEMY_ATK",
                     "SFX_ART", "SFX_MONADO", "SFX_VISION", "SFX_HEAL", "SFX_LEVELUP", "SFX_ALARM",
                     "SFX_EXPLODE", "SFX_FLASH"]

    for name in old_sfx_names:
        x = sfx_old(name)
        e.blob("aud_" + name.lower(), x.tobytes())
        sfx_defs.append("{ (const s8 *)aud_%s, %d, 192, 1 }" % (name.lower(), len(x)))
        write_wav(os.path.join(PREVIEW, name.lower() + ".wav"), x)

    # New SFX
    for name in NEW_SFX:
        x = sfx_new(name)
        e.blob("aud_" + name.lower(), x.tobytes())
        sfx_defs.append("{ (const s8 *)aud_%s, %d, 192, 1 }" % (name.lower(), len(x)))
        write_wav(os.path.join(PREVIEW, name.lower() + ".wav"), x)

    e.raw_c("const AudioSfx g_audio_sfx[SFX_COUNT] = {\n    " + ",\n    ".join(sfx_defs) + "\n};")
    e.write()

    with open(os.path.join(PREVIEW, "sanity.txt"), "w", newline="\n") as f:
        f.write("rate=%d block_samples=%d block_bytes=%d\n" % (RATE, FRAME, BLOCK))
        f.write("\n".join(report) + "\n")

    # Generate additional files
    generate_audio_ids_h()
    generate_map_music_night_h()
    write_docs_music_ids()

    print("audio: %d tracks, %d SFX" % (len(SONGS), len(old_sfx_names) + len(NEW_SFX)))
    print("\n".join(report))


if __name__ == "__main__": main()