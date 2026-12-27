"""Procedural composer: turns a compact song spec into a finished, loop-safe mono mix.

A song can be defined in two ways:
1. Legacy form string ('A' = main theme, 'a' = variant with new answering phrase, 'B' = bridge)
2. New sections-based spec with explicit intro/development/outro, melody DSL, and motif reuse.

The legacy path is preserved for backward compatibility with existing 27 songs.
"""
import math
import numpy as np
import synth
from synth import RATE, note, drum, reverb, echo, master, reverb_oneshot, chorus, filter_sweep, remove_dc, limiter

FRAME = 224
ROOTS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11], "mixo": [0, 2, 4, 5, 7, 9, 10], "phryg": [0, 1, 3, 5, 7, 8, 10],
}

# rhythm cells: lists of (start16, length16) inside one 4/4 bar
RH = {
    "flow":   [[(0, 6), (6, 2), (8, 4), (12, 4)], [(0, 4), (4, 4), (8, 8)], [(0, 8), (8, 4), (12, 2), (14, 2)], [(0, 4), (4, 2), (6, 2), (8, 8)]],
    "march":  [[(0, 4), (4, 2), (6, 2), (8, 4), (12, 2), (14, 2)], [(0, 6), (6, 2), (8, 6), (14, 2)], [(0, 4), (4, 4), (8, 2), (10, 2), (12, 4)], [(0, 2), (2, 2), (4, 4), (8, 4), (12, 4)]],
    "run":    [[(0, 2), (2, 2), (4, 2), (6, 2), (8, 4), (12, 4)], [(0, 2), (2, 2), (4, 4), (8, 2), (10, 2), (12, 2), (14, 2)], [(0, 4), (4, 2), (6, 2), (8, 2), (10, 2), (12, 4)], [(0, 2), (2, 2), (4, 2), (6, 2), (8, 2), (10, 2), (12, 4)]],
    "drive":  [[(0, 3), (3, 3), (6, 2), (8, 3), (11, 3), (14, 2)], [(0, 2), (2, 2), (4, 3), (7, 1), (8, 4), (12, 4)], [(0, 3), (3, 3), (6, 4), (10, 2), (12, 2), (14, 2)], [(0, 4), (4, 2), (6, 2), (8, 3), (11, 5)]],
    "sparse": [[(0, 12), (12, 4)], [(0, 8), (8, 8)], [(2, 6), (8, 8)], [(0, 6), (6, 10)]],
    "lilt":   [[(0, 6), (6, 2), (8, 6), (14, 2)], [(0, 4), (4, 2), (6, 2), (8, 2), (10, 2), (12, 4)], [(0, 6), (6, 2), (8, 2), (10, 2), (12, 4)], [(0, 4), (4, 4), (8, 4), (12, 4)]],
}
CONTOURS = {"arch": [0, 2, 3, 1], "arch2": [0, 2, 4, 0], "climb": [2, 3, 5, 4], "climb2": [3, 4, 6, 3], "fall": [4, 3, 1, 0],
            "wave": [0, 3, 0, 2], "wave2": [1, 3, 2, 0], "flat": [1, 2, 1, 0], "high": [4, 5, 6, 4],
            "lilt": [0, 2, 1, 0]}

# drum patterns: 16-char strings per drum voice ('x' hit, 'o' soft hit)
DRUMS = {
    "none": {},
    "soft": {"kick2": "x.......x.......", "shaker": "x.x.x.x.x.x.x.x."},
    "walk": {"kick2": "x.......x.....x.", "rim": "....x.......x...", "shaker": "x.x.x.x.x.x.x.x."},
    "lilt": {"kick2": "x.....x.x.......", "rim": "....o.......o.o.", "hat": "o.o.o.o.o.o.o.o."},
    "pop": {"kick": "x.......x.x.....", "snare": "....x.......x...", "hat": "x.o.x.o.x.o.x.o."},
    "rock": {"kick": "x.....x.x.......", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x."},
    "four": {"kick": "x...x...x...x...", "snare": "....x.......x...", "hat": "..x...x...x...x.", "clap": "....x.......x..."},
    "battle": {"kick": "x..xx...x..xx.x.", "snare": "....x.......x..x", "hat": "xoxoxoxoxoxoxoxo"},
    "drive": {"kick": "x.x.x.x.x.x.x.x.", "snare": "....x.......x...", "hat": "xxxxxxxxxxxxxxxx", "ohat": "..o...o...o...o."},
    "boss": {"kick": "x..xx.x.x..xx.x.", "snare": "....x.......x...", "taiko": "x.......x.......", "hat": "x.x.x.x.x.x.x.x.", "crash": "x..............."},
    "taiko": {"taiko": "x..x..x.x..x....", "tom": "....o.......o.o.", "shaker": "x.x.x.x.x.x.x.x."},
    "march": {"kick": "x.......x.......", "snare": "..x...x...x...x.", "rim": "x...x...x...x..."},
    "mech": {"kick": "x...x...x...x...", "clank": "..x...x..x..x...", "hat": "x.x.x.x.x.x.x.x.", "snare": "....x.......x..."},
    "tribal": {"tom": "x..x..x...x.x...", "tom_hi": "..x...x.x...x.x.", "shaker": "xxxxxxxxxxxxxxxx", "kick2": "x.......x......."},
    "fanfare": {"timp": "x.x.x.x.x.x.x.x.", "snare": "x.xxx.xxx.xxx.xx", "crash": "x..............."},
}
FILLS = {"battle", "boss", "drive", "rock", "four", "pop", "march", "mech", "fanfare"}

DEFAULT_MASKS = ["pabldx", "pablcdx", "pbcldx", "pablcdxe"]


class Spec(dict):
    __getattr__ = dict.get


def _mid(sp, deg, chord):
    octv, idx = divmod(deg, 7)
    m = 36 + sp["root"] + sp["scale"][idx] + 12 * octv
    if sp["mode"] == "minor" and chord % 7 == 4 and idx == 6:
        m += 1                                   # leading tone over the dominant
    return m


def _nearest_tone(rng, target, tones, lo, hi):
    best, bd = None, 99
    for d in range(max(lo, target - 4), min(hi, target + 4) + 1):
        if d % 7 in tones:
            dist = abs(d - target) + rng.random() * .6
            if dist < bd: best, bd = d, dist
    return best if best is not None else target


# ========== Melody DSL ==========
# A melody string is a sequence of tokens separated by spaces:
#   note: "C", "D", "Eb", "F#" etc. (scale degrees with optional accidental #/b)
#   duration: "q"=quarter, "e"=eighth, "h"=half, "w"=whole, "s"=sixteenth, "q."=dotted quarter
#   tie: "-" continues previous note
#   rest: "r" or "R"
#   octave shift: "^"=up, "v"=down (affects subsequent notes)
#   Example: "C q E q G q r q | ^C q D q E q F q |"
# Bars separated by "|" for readability (ignored).

_SCALE_DEGREE = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
_DUR_16 = {"w": 16, "h": 8, "h.": 12, "q": 4, "q.": 6, "e": 2, "e.": 3, "s": 1, "s.": 1.5}


def _gen_phrase(rng, P, center, rh_key, contour, mode, keep=None):
    """Generate a melodic phrase (antecedent or consequent) over 4 bars.

    Args:
        rng: numpy random generator
        P: list of 4 chord roots (scale degrees)
        center: center pitch (MIDI note number)
        rh_key: rhythm pattern key (e.g., "flow", "march")
        contour: contour pattern from CONTOURS (list of 4 offsets)
        mode: "half" (first 2 bars only) or "full" (4 bars)
        keep: optional list of notes from previous phrase to continue from
    Returns:
        List of (bar, start16, len16, degree) tuples
    """
    rh_patterns = RH.get(rh_key, RH["flow"])
    bars = 2 if mode == "half" else 4
    notes = []

    for b in range(bars):
        ch = P[b] if b < len(P) else P[-1]
        pat = rh_patterns[int(rng.integers(len(rh_patterns)))]
        st16 = 0

        for ci, (st, ln) in enumerate(pat):
            # Determine pitch from contour
            contour_idx = ci % len(contour)
            offset = contour[contour_idx]

            # Base degree from chord + contour offset
            base_deg = (ch + offset) % 7
            # Snap to scale
            deg = _nearest_tone(rng, center + base_deg, set(range(7)), center - 8, center + 8)

            # Add some variation
            if rng.random() < 0.15:
                deg += int(rng.choice([-1, 1]))

            # Ensure reasonable range
            deg = max(center - 12, min(center + 12, deg))

            if st16 + ln <= 16:
                notes.append((b, st16, ln, deg))
                st16 += ln
            else:
                # Truncate to fit in bar
                ln = 16 - st16
                if ln > 0:
                    notes.append((b, st16, ln, deg))
                break

        # Add some probability of early bar ending
        if st16 < 16 and rng.random() < 0.1:
            pass  # leave rest of bar empty

    if keep is not None:
        # Append to the kept notes
        return keep + notes
    return notes


def parse_melody_dsl(mel_str, scale, root, center=24):
    """Parse a melody DSL string into list of (bar, start16, len16, degree).
    Returns (notes, last_pitch) for chaining.
    """
    tokens = mel_str.replace("|", " ").split()
    notes = []
    bar = 0
    st16 = 0
    octave = 0
    last_deg = None
    for tok in tokens:
        if not tok or tok == "|":
            continue
        if tok == "^":
            octave += 7
            continue
        if tok == "v":
            octave -= 7
            continue
        if tok in ("r", "R"):
            # rest - just advance time
            pass
        else:
            # Note token: pitch + optional duration
            pitch_tok = tok
            dur_tok = "q"
            # Check for duration suffix
            for d in ["h.", "q.", "e.", "s.", "w", "h", "q", "e", "s"]:
                if pitch_tok.endswith(d):
                    dur_tok = d
                    pitch_tok = pitch_tok[:-len(d)]
                    break
            # Parse pitch with accidental
            base = pitch_tok[0].upper()
            acc = 0
            if len(pitch_tok) > 1:
                if pitch_tok[1] == "#": acc = 1
                elif pitch_tok[1] == "b": acc = -1
            deg = _SCALE_DEGREE.get(base, 0) + acc + octave
            ln16 = _DUR_16.get(dur_tok, 4)
            if st16 + ln16 > 16:
                ln16 = 16 - st16
            if ln16 > 0:
                notes.append((bar, st16, int(round(ln16)), deg))
                last_deg = deg
            st16 += ln16
        if st16 >= 16:
            st16 = 0
            bar += 1
    return notes, last_deg


def _apply_melody_transform(notes, transform, scale, center):
    """Apply a transformation to a melody (inversion, retrograde, rhythm shift, etc.)"""
    if not transform:
        return notes
    out = []
    for (b, st, ln, d) in notes:
        nd = d
        if transform == "invert":
            nd = 2 * center - d  # mirror around center
        elif transform == "retro":
            # handled at phrase level
            pass
        elif transform == "up3":
            nd = d + 3
        elif transform == "down3":
            nd = d - 3
        elif transform == "fragment":
            # keep only first half of phrase
            if b * 16 + st < 32:  # first 2 bars
                out.append((b, st, ln, nd))
            continue
        out.append((b, st, ln, nd))
    return out


def _gen_part(rng, sp, which):
    """Generate a full 8-bar part (A or B) with antecedent + consequent phrases.
    Returns (melody_list, progression_list).
    """
    if which == "B":
        P = sp["prog_b"]
        center = sp["center_b"]
        contour = sp["contour_b"]
    else:
        P = sp["prog_a"]
        center = sp["center_a"]
        contour = sp["contour_a"]
    rh = sp["rh"]

    c1, c2 = contour if isinstance(contour, (tuple, list)) else (contour, contour)
    ante = _gen_phrase(rng, P[:4], center, rh, CONTOURS.get(c1, CONTOURS["arch"]), "half")
    cons = _gen_phrase(rng, P[4:], center, rh, CONTOURS.get(c2, CONTOURS["climb"]), "full", keep=ante)
    mel = ante + [(b + 4, s, l, d) for (b, s, l, d) in cons]
    return mel, P


# ========== Sections-based composition ==========
def _render_section(rng, sp, sec, b0, s16, T, secs, g, parts_cache, motif_bank):
    """Render a single section (intro, A, B, development, outro, etc.)"""
    letter = sec.get("letter", "A")
    P = sec.get("prog", sp["prog_a"])
    center = sec.get("center", sp["center_a"])
    rh = sec.get("rh", sp["rh"])
    contour = sec.get("contour", sp["contour_a"])
    mask = sec.get("mask", DEFAULT_MASKS[0])
    hard = sec.get("hard", False)
    lead = sec.get("lead", sp.get("lead"))
    lead2 = sec.get("lead2", sp.get("lead2"))
    pad = sec.get("pad", sp.get("pad"))
    bass = sec.get("bass", sp.get("bass"))
    arp = sec.get("arp", sp.get("arp"))
    counter = sec.get("counter", sp.get("counter"))
    extra = sec.get("extra", sp.get("extra"))
    choir = sec.get("choir", sp.get("choir"))
    drums = sec.get("drums", sp.get("drums", "none"))
    bassp = sec.get("bassp", sp.get("bassp", "root"))
    arpp = sec.get("arpp", sp.get("arpp", "up"))
    arpr = sec.get("arpr", sp.get("arpr", 2))
    counterm = sec.get("counterm", sp.get("counterm", "sustain"))
    extram = sec.get("extram", sp.get("extram", "sparkle"))
    lead2oct = sec.get("lead2oct", sp.get("lead2oct", 1))
    legato = sec.get("legato", sp.get("legato", .93))
    dgain = sec.get("dgain", sp.get("dgain", 1.0))
    fill = sec.get("fill", sp.get("fill", ["snare", "tom_hi", "tom", "snare"]))
    fillcrash = sec.get("fillcrash", sp.get("fillcrash", False))
    extra_gain = sec.get("gain", {})

    # Merge gains
    lg = {**g, **extra_gain}

    # Get or generate melody for this section
    mel_key = (letter, tuple(P), center, rh, contour)
    if mel_key in parts_cache:
        mel, _ = parts_cache[mel_key]
    else:
        # Check for explicit melody DSL
        if "melody" in sec:
            mel, _ = parse_melody_dsl(sec["melody"], sp["scale"], sp["root"], center)
            # Pad to 8 bars if needed
            if mel and mel[-1][0] < 7:
                pass  # allow partial
        elif "motif" in sec:
            # Derive from a stored motif
            base_motif = motif_bank.get(sec["motif"], [])
            if base_motif:
                transform = sec.get("transform", None)
                mel = _apply_melody_transform(base_motif, transform, sp["scale"], center)
                # Transpose to fit current center
                if mel:
                    avg_pitch = sum(n[3] for n in mel) / len(mel)
                    transpose = int(round(center - avg_pitch))
                    mel = [(b, st, ln, d + transpose) for (b, st, ln, d) in mel]
            else:
                mel = []
        else:
            # Generate procedurally
            c1, c2 = contour if isinstance(contour, (tuple, list)) else (contour, contour)
            ante = _gen_phrase(rng, P[:4], center, rh, CONTOURS.get(c1, CONTOURS["arch"]), "half")
            cons = _gen_phrase(rng, P[4:], center, rh, CONTOURS.get(c2, CONTOURS["climb"]), "full", keep=ante)
            mel = ante + [(b + 4, s, l, d) for (b, s, l, d) in cons]
        parts_cache[mel_key] = (mel, P)

    # Store this melody as a motif if requested
    if sec.get("store_motif"):
        motif_bank[sec["store_motif"]] = mel[:8]  # store first phrase (antecedent)

    # Render layers
    # -------- lead
    if "l" in mask and lead:
        for (b, st, ln, d) in mel:
            ch = P[b] if b < len(P) else P[-1]
            dur = secs(ln) * legato
            vel = (1.0 if st % 8 == 0 else .88) * (1.0 if hard else .9)
            synth._add(buf, note(lead, _mid(sp, d, ch), dur, vel), T(b0 + b, st), lg["l"])
            if lead2 and (hard or letter == "B"):
                synth._add(buf, note(lead2, _mid(sp, d, ch) - 12 * lead2oct, dur, vel * .6), T(b0 + b, st), lg["l"] * .7)

    # -------- pad
    if "p" in mask and pad:
        b = 0
        while b < 8:
            ch = P[b] if b < len(P) else P[-1]
            ln = 1
            while b + ln < 8 and P[b + ln] == ch and ln < 2: ln += 1
            dur = secs(16 * ln)
            for k in (0, 2, 4):
                synth._add(buf, note(pad, _mid(sp, ch + 7 + k, ch), dur, .9), T(b0 + b, 0), lg["p"])
            b += ln

    # -------- bass
    if "b" in mask and bass:
        for b in range(8):
            ch = P[b] if b < len(P) else P[-1]
            r = ch % 7
            nb = P[(b + 1) % 8] % 7 if b + 1 < len(P) else r
            ev = []
            if bassp == "root": ev = [(0, 16, r)]
            elif bassp == "half": ev = [(0, 8, r), (8, 8, r + 4)]
            elif bassp == "pulse8": ev = [(i * 2, 2, r + (7 if i % 4 == 3 else 0)) for i in range(8)]
            elif bassp == "octave8": ev = [(i * 2, 2, r + (7 if i % 2 else 0)) for i in range(8)]
            elif bassp == "walk": ev = [(0, 4, r), (4, 4, r + 2), (8, 4, r + 4), (12, 4, r + 2 if nb == r else (nb - 1 if nb > r else nb + 1))]
            elif bassp == "sync": ev = [(0, 3, r), (3, 3, r), (6, 2, r + 7), (8, 3, r), (11, 3, r + 4), (14, 2, r + 2)]
            elif bassp == "drive16": ev = [(i, 1, r + (7 if i in (6, 14) else 0)) for i in range(16)]
            elif bassp == "pedal": ev = [(0, 16, 0)]
            elif bassp == "arp": ev = [(0, 4, r), (4, 4, r + 4), (8, 4, r + 7), (12, 4, r + 4)]
            elif bassp == "tresillo": ev = [(0, 3, r), (3, 3, r), (6, 2, r + 4), (8, 8, r)]
            for st, ln, d in ev:
                synth._add(buf, note(bass, _mid(sp, d, ch), secs(ln) * .9, 1.0), T(b0 + b, st), lg["b"])

    # -------- arpeggio
    if "a" in mask and arp:
        rate = arpr if not (hard and sec.get("arp_fast")) else sec.get("arp_fast", arpr)
        pats = {"up": [0, 1, 2, 3, 2, 1], "alberti": [0, 2, 1, 2], "broken": [0, 1, 2, 1, 3, 2], "down": [3, 2, 1, 0],
                "wide": [0, 2, 3, 1, 2, 3], "pedal": [0, 3, 1, 3, 2, 3], "drive16": [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 1, 2, 3]}
        ap = pats.get(arpp, pats["up"])
        for b in range(8):
            ch = P[b] if b < len(P) else P[-1]
            tones = [ch + 7, ch + 9, ch + 11, ch + 14]
            k = 0
            for st in range(0, 16, rate):
                d = tones[ap[k % len(ap)]]
                synth._add(buf, note(arp, _mid(sp, d, ch), secs(rate * 2.2), .8 if st % 4 else 1.0), T(b0 + b, st), lg["a"])
                k += 1

    # -------- counter voice
    if "c" in mask and counter:
        for b in range(8):
            ch = P[b] if b < len(P) else P[-1]
            tones = {ch % 7, (ch + 2) % 7, (ch + 4) % 7}
            if counterm == "sustain":
                d = _nearest_tone(rng, center - 4, {(ch + 2) % 7, (ch + 4) % 7}, center - 8, center)
                synth._add(buf, note(counter, _mid(sp, d, ch), secs(15), .85), T(b0 + b, 0), lg["c"])
            elif counterm == "halves":
                for st, off in ((0, -4), (8, -3)):
                    d = _nearest_tone(rng, center + off, tones, center - 8, center + 1)
                    synth._add(buf, note(counter, _mid(sp, d, ch), secs(7.5), .85), T(b0 + b, st), lg["c"])
            elif counterm == "stab":
                for st in (4, 12):
                    for k in (0, 2):
                        synth._add(buf, note(counter, _mid(sp, ch + 7 + k, ch), secs(2), .8), T(b0 + b, st), lg["c"])
            elif counterm == "harm":
                for (bb, st, ln, d) in mel:
                    if bb == b:
                        synth._add(buf, note(counter, _mid(sp, d - 2, ch), secs(ln) * .93, .8), T(b0 + b, st), lg["c"])
            elif counterm == "answer":
                last = [n for n in mel if n[0] == b]
                if last and last[-1][1] + last[-1][2] < 16 or b % 2 == 1:
                    d = last[0][3] - 2 if last else center - 2
                    for i in range(4):
                        synth._add(buf, note(counter, _mid(sp, d + (i % 3) - (1 if i == 3 else 0), ch), secs(2) * .9, .75), T(b0 + b, 8 + i * 2), lg["c"])

    # -------- sparkle / extra
    if "x" in mask and extra:
        rx = np.random.default_rng(sp["seed"] * 13 + b0)
        for b in range(8):
            ch = P[b] if b < len(P) else P[-1]
            if extram == "sparkle":
                for st in range(0, 16, 2):
                    if (st == 0 and b % 2 == 0) or rx.random() < .22:
                        d = ch + 14 + (0, 2, 4)[int(rx.integers(3))] + (7 if rx.random() < .15 else 0)
                        synth._add(buf, note(extra, _mid(sp, d, ch), secs(8), .75), T(b0 + b, st), lg["x"])
            elif extram == "hit":
                if b % 2 == 0: synth._add(buf, note(extra, _mid(sp, ch + 14, ch), secs(16), .9), T(b0 + b, 0), lg["x"])
            elif extram == "stab":
                for st in (0, 6, 10):
                    synth._add(buf, note(extra, _mid(sp, ch + 7, ch), secs(2), .9), T(b0 + b, st), lg["x"])

    if "e" in mask and choir:
        for b in range(0, 8, 2):
            ch = P[b] if b < len(P) else P[-1]
            for k in (0, 4):
                synth._add(buf, note("choir", _mid(sp, ch + 7 + k, ch), secs(32), .9), T(b0 + b, 0), sec.get("choirg", sp.get("choirg", .45)))

    # -------- drums
    if "d" in mask and drums != "none":
        pat = DRUMS.get(drums, DRUMS["soft"])
        for b in range(8):
            fill_active = drums in FILLS and b % 4 == 3 and b > 0 and hard
            for kind, s in pat.items():
                for st, ch in enumerate(s):
                    if ch == ".": continue
                    if fill_active and st >= 12 and kind in ("kick", "hat", "kick2", "shaker", "ohat"): continue
                    if kind == "crash" and not (b == 0 and (b0 == 0)): continue
                    vel = 1.0 if ch == "x" else .55
                    if kind in ("hat", "shaker", "ohat") and st % 4 == 0: vel *= 1.15
                    synth._add(buf, drum(kind, vel), T(b0 + b, st), lg["d"] * dgain)
            if fill_active:
                ks = fill
                for i in range(4):
                    k = ks[i % len(ks)]
                    synth._add(buf, drum(k, .75 + .08 * i), T(b0 + b, 12 + i), lg["d"])
                if fillcrash and b == 7: synth._add(buf, drum("crash", .8), T(b0 + b + 1, 0) % total, lg["d"] * .8)


def render(spec):
    sp = Spec(spec)
    sp["root"] = ROOTS[sp["key"]]
    sp["scale"] = SCALES[sp["mode"]]

    # Check if using new sections-based format
    if "sections" in sp:
        return _render_sections(sp)
    else:
        return _render_legacy(sp)


def _render_legacy(sp):
    """Original form-string based rendering (backward compatible)."""
    form = sp["form"]
    bars = 8 * len(form)
    ideal = bars * 4 * 60.0 / sp["bpm"] * RATE
    total = int(round(ideal / FRAME)) * FRAME
    s16 = total / (bars * 16.0)
    tail = int(2.6 * RATE)
    buf = np.zeros(total + tail, np.float64)
    rng = np.random.default_rng(sp["seed"])
    swing = sp.get("swing", 0.0)
    g = {"l": .95, "c": .5, "p": .55, "a": .42, "b": .85, "d": .85, "x": .5, "e": 0}
    g.update(sp.get("gain", {}))
    sp.setdefault("bassp", "root")
    sp.setdefault("arpp", "up")
    sp.setdefault("arpr", 2)
    sp.setdefault("counterm", "sustain")
    sp.setdefault("extram", "sparkle")
    sp.setdefault("lead2oct", 1)
    sp.setdefault("legato", .93)
    sp.setdefault("dgain", 1.0)
    sp.setdefault("fill", ["snare", "tom_hi", "tom", "snare"])

    parts = {}
    for letter in set(form):
        parts[letter] = _gen_part(np.random.default_rng(sp["seed"] * 31 + ord(letter)), sp, "B" if letter == "B" else "A")
    if "a" in parts:
        base_mel, _ = parts["A"] if "A" in parts else _gen_part(np.random.default_rng(sp["seed"] * 31 + 65), sp, "A")
        P = sp["prog_a"]
        ante = [n for n in base_mel if n[0] < 4]
        r2 = np.random.default_rng(sp["seed"] * 77 + 5)
        cons = _gen_phrase(r2, P[4:], sp["center_a"], sp["rh"], CONTOURS["climb2" if sp["contour_a"][1] != "climb2" else "high"], "full", keep=ante)
        parts["a"] = (ante + [(b + 4, s, l, d) for (b, s, l, d) in cons], P)

    def T(bar, st16, extra=0.0):
        t = (bar * 16 + st16) * s16
        if swing and st16 % 4 == 2: t += swing * s16 * 2
        return int(round(t + extra))

    def secs(n16): return n16 * s16 / RATE

    for si, letter in enumerate(form):
        mel, P = parts[letter]
        mask = sp.get("mask", DEFAULT_MASKS)[si % len(sp.get("mask", DEFAULT_MASKS))]
        b0 = si * 8
        center = sp["center_b"] if letter == "B" else sp["center_a"]
        hard = si >= 1
        if "l" in mask:
            for (b, st, ln, d) in mel:
                ch = P[b]
                dur = secs(ln) * (sp.get("legato", .93))
                vel = (1.0 if st % 8 == 0 else .88) * (1.0 if hard else .9)
                synth._add(buf, note(sp["lead"], _mid(sp, d, ch), dur, vel), T(b0 + b, st), g["l"])
                if sp.get("lead2") and (hard or letter == "B"):
                    synth._add(buf, note(sp["lead2"], _mid(sp, d, ch) - 12 * sp.get("lead2oct", 0), dur, vel * .6), T(b0 + b, st), g["l"] * .7)
        if "p" in mask and sp.get("pad"):
            b = 0
            while b < 8:
                ch = P[b]; ln = 1
                while b + ln < 8 and P[b + ln] == ch and ln < 2: ln += 1
                dur = secs(16 * ln)
                for k in (0, 2, 4):
                    synth._add(buf, note(sp["pad"], _mid(sp, ch + 7 + k, ch), dur, .9), T(b0 + b, 0), g["p"])
                b += ln
        if "b" in mask:
            pat = sp["bassp"]
            for b in range(8):
                r = P[b] % 7
                nb = P[(b + 1) % 8] % 7
                ev = []
                if pat == "root": ev = [(0, 16, r)]
                elif pat == "half": ev = [(0, 8, r), (8, 8, r + 4)]
                elif pat == "pulse8": ev = [(i * 2, 2, r + (7 if i % 4 == 3 else 0)) for i in range(8)]
                elif pat == "octave8": ev = [(i * 2, 2, r + (7 if i % 2 else 0)) for i in range(8)]
                elif pat == "walk": ev = [(0, 4, r), (4, 4, r + 2), (8, 4, r + 4), (12, 4, r + 2 if nb == r else (nb - 1 if nb > r else nb + 1))]
                elif pat == "sync": ev = [(0, 3, r), (3, 3, r), (6, 2, r + 7), (8, 3, r), (11, 3, r + 4), (14, 2, r + 2)]
                elif pat == "drive16": ev = [(i, 1, r + (7 if i in (6, 14) else 0)) for i in range(16)]
                elif pat == "pedal": ev = [(0, 16, 0)]
                elif pat == "arp": ev = [(0, 4, r), (4, 4, r + 4), (8, 4, r + 7), (12, 4, r + 4)]
                elif pat == "tresillo": ev = [(0, 3, r), (3, 3, r), (6, 2, r + 4), (8, 8, r)]
                for st, ln, d in ev:
                    synth._add(buf, note(sp["bass"], _mid(sp, d, P[b]), secs(ln) * .9, 1.0), T(b0 + b, st), g["b"])
        if "a" in mask and sp.get("arp"):
            rate = sp.get("arpr", 2) if not (hard and sp.get("arp_fast")) else sp["arp_fast"]
            pats = {"up": [0, 1, 2, 3, 2, 1], "alberti": [0, 2, 1, 2], "broken": [0, 1, 2, 1, 3, 2], "down": [3, 2, 1, 0],
                    "wide": [0, 2, 3, 1, 2, 3], "pedal": [0, 3, 1, 3, 2, 3], "drive16": [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 1, 2, 3]}
            ap = pats[sp["arpp"]]
            for b in range(8):
                ch = P[b]
                tones = [ch + 7, ch + 9, ch + 11, ch + 14]
                k = 0
                for st in range(0, 16, rate):
                    d = tones[ap[k % len(ap)]]
                    synth._add(buf, note(sp["arp"], _mid(sp, d, ch), secs(rate * 2.2), .8 if st % 4 else 1.0), T(b0 + b, st), g["a"])
                    k += 1
        if "c" in mask and sp.get("counter"):
            mode = sp.get("counterm", "sustain")
            for b in range(8):
                ch = P[b]; tones = {ch % 7, (ch + 2) % 7, (ch + 4) % 7}
                if mode == "sustain":
                    d = _nearest_tone(rng, center - 4, {(ch + 2) % 7, (ch + 4) % 7}, center - 8, center)
                    synth._add(buf, note(sp["counter"], _mid(sp, d, ch), secs(15), .85), T(b0 + b, 0), g["c"])
                elif mode == "halves":
                    for st, off in ((0, -4), (8, -3)):
                        d = _nearest_tone(rng, center + off, tones, center - 8, center + 1)
                        synth._add(buf, note(sp["counter"], _mid(sp, d, ch), secs(7.5), .85), T(b0 + b, st), g["c"])
                elif mode == "stab":
                    for st in (4, 12):
                        for k in (0, 2):
                            synth._add(buf, note(sp["counter"], _mid(sp, ch + 7 + k + (0 if k == 0 else 0), ch), secs(2), .8), T(b0 + b, st), g["c"])
                elif mode == "harm":
                    for (bb, st, ln, d) in mel:
                        if bb == b:
                            synth._add(buf, note(sp["counter"], _mid(sp, d - 2, ch), secs(ln) * .93, .8), T(b0 + b, st), g["c"])
                elif mode == "answer":
                    last = [n for n in mel if n[0] == b]
                    if last and last[-1][1] + last[-1][2] < 16 or b % 2 == 1:
                        d = last[0][3] - 2 if last else center - 2
                        for i in range(4):
                            synth._add(buf, note(sp["counter"], _mid(sp, d + (i % 3) - (1 if i == 3 else 0), ch), secs(2) * .9, .75), T(b0 + b, 8 + i * 2), g["c"])
        if "x" in mask and sp.get("extra"):
            rx = np.random.default_rng(sp["seed"] * 13 + si)
            for b in range(8):
                ch = P[b]
                if sp.get("extram", "sparkle") == "sparkle":
                    for st in range(0, 16, 2):
                        if (st == 0 and b % 2 == 0) or rx.random() < .22:
                            d = ch + 14 + (0, 2, 4)[int(rx.integers(3))] + (7 if rx.random() < .15 else 0)
                            synth._add(buf, note(sp["extra"], _mid(sp, d, ch), secs(8), .75), T(b0 + b, st), g["x"])
                elif sp["extram"] == "hit":
                    if b % 2 == 0: synth._add(buf, note(sp["extra"], _mid(sp, ch + 14, ch), secs(16), .9), T(b0 + b, 0), g["x"])
                elif sp["extram"] == "stab":
                    for st in (0, 6, 10):
                        synth._add(buf, note(sp["extra"], _mid(sp, ch + 7, ch), secs(2), .9), T(b0 + b, st), g["x"])
        if "e" in mask and sp.get("choir"):
            for b in range(0, 8, 2):
                ch = P[b]
                for k in (0, 4):
                    synth._add(buf, note("choir", _mid(sp, ch + 7 + k, ch), secs(32), .9), T(b0 + b, 0), sp.get("choirg", .45))
        if "d" in mask and sp.get("drums", "none") != "none":
            pat = DRUMS[sp["drums"]]
            for b in range(8):
                fill = sp["drums"] in FILLS and b % 4 == 3 and b > 0 and hard
                for kind, s in pat.items():
                    for st, ch in enumerate(s):
                        if ch == ".": continue
                        if fill and st >= 12 and kind in ("kick", "hat", "kick2", "shaker", "ohat"): continue
                        if kind == "crash" and not (b == 0 and (si % 2 == 0)): continue
                        vel = 1.0 if ch == "x" else .55
                        if kind in ("hat", "shaker", "ohat") and st % 4 == 0: vel *= 1.15
                        synth._add(buf, drum(kind, vel), T(b0 + b, st), g["d"] * sp.get("dgain", 1.0))
                if fill:
                    ks = sp.get("fill", ["snare", "tom_hi", "tom", "snare"])
                    for i in range(4):
                        k = ks[i % len(ks)]
                        synth._add(buf, drum(k, .75 + .08 * i), T(b0 + b, 12 + i), g["d"])
                    if sp.get("fillcrash") and b == 7: synth._add(buf, drum("crash", .8), T(b0 + b + 1, 0) % total, g["d"] * .8)

    # fold the release tail back onto the start so the loop is seamless
    x = buf[:total].copy()
    x[:tail] += buf[total:total + tail] if tail <= len(buf) - total else 0
    r = sp.get("reverb", (1.5, .22))
    oneshot = sp.get("oneshot", False)
    if oneshot:
        x = reverb_oneshot(x, t60=r[0], mix=r[1], seed=sp["seed"] % 997)
    else:
        x = reverb(x, t60=r[0], mix=r[1], seed=sp["seed"] % 997)
    if sp.get("echo"):
        x = echo(x, sp["echo"] * 60.0 / sp["bpm"], fb=.3, taps=3)
    # Apply chorus for widening if requested
    if sp.get("chorus"):
        x = chorus(x, **sp["chorus"])
    # Apply filter sweep if requested
    if sp.get("filter_sweep"):
        x = filter_sweep(x, **sp["filter_sweep"])
    # DC removal and limiting handled in master
    return master(x, target_rms=sp.get("rms", .26), ceiling=sp.get("ceiling", .9)), dict(bars=bars, total=total)


def _render_sections(sp):
    """New sections-based rendering with intro, A, B, development, outro, etc."""
    sections = sp["sections"]
    bpm = sp["bpm"]
    seed = sp["seed"]
    rng = np.random.default_rng(seed)

    # Calculate total bars
    total_bars = sum(sec.get("bars", 8) for sec in sections)
    ideal = total_bars * 4 * 60.0 / bpm * RATE
    total = int(round(ideal / FRAME)) * FRAME
    s16 = total / (total_bars * 16.0)
    tail = int(2.6 * RATE)
    buf = np.zeros(total + tail, np.float64)

    swing = sp.get("swing", 0.0)
    g = {"l": .95, "c": .5, "p": .55, "a": .42, "b": .85, "d": .85, "x": .5, "e": 0}
    g.update(sp.get("gain", {}))

    def T(bar, st16, extra=0.0):
        t = (bar * 16 + st16) * s16
        if swing and st16 % 4 == 2: t += swing * s16 * 2
        return int(round(t + extra))

    def secs(n16): return n16 * s16 / RATE

    parts_cache = {}
    motif_bank = {}
    b0 = 0

    for sec in sections:
        sec_bars = sec.get("bars", 8)
        sec_rng = np.random.default_rng(seed * 131 + b0)
        _render_section(sec_rng, sp, sec, b0, s16, T, secs, g, parts_cache, motif_bank)
        b0 += sec_bars

    # fold the release tail back onto the start so the loop is seamless
    x = buf[:total].copy()
    x[:tail] += buf[total:total + tail] if tail <= len(buf) - total else 0
    r = sp.get("reverb", (1.5, .22))
    oneshot = sp.get("oneshot", False)
    if oneshot:
        x = reverb_oneshot(x, t60=r[0], mix=r[1], seed=seed % 997)
    else:
        x = reverb(x, t60=r[0], mix=r[1], seed=seed % 997, early_reflections=not oneshot)
    if sp.get("echo"):
        x = echo(x, sp["echo"] * 60.0 / bpm, fb=.3, taps=3)
    if sp.get("chorus"):
        x = chorus(x, **sp["chorus"])
    if sp.get("filter_sweep"):
        x = filter_sweep(x, **sp["filter_sweep"])
    return master(x, target_rms=sp.get("rms", .26), ceiling=sp.get("ceiling", .9)), dict(bars=total_bars, total=total)
