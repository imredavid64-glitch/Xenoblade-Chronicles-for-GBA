"""Song specifications for the Xenoblade GBA soundtrack.

Each entry is a dict passed to compose.render().  Keys:
  ident: constant from audio_ids.h (MUS_*)
  key / mode / bpm: root, scale, tempo
  form: string of 8-bar sections ('A' = theme, 'a' = variant with new answering phrase, 'B' = bridge)
  prog_a / prog_b: 8-element lists of scale-degree chord roots (0 = I, 4 = V, etc.)
  center_a / center_b: melody center in scale steps above the tonic (approx. MIDI)
  contour_a / contour_b: tuple of two contour names from CONTOURS
  rh / rh_b: rhythm cell family from RH dict
  lead / lead2 / pad / bass / arp / counter / extra / choir: instrument names from synth.INSTS
  drums: drum pattern name from DRUMS dict
  mask: list of layer strings per section (p=pad, a=arp, b=bass, l=lead, c=counter, d=drums, x=extra, e=choir)
  gain: per-layer volume adjustments
  reverb: (t60, mix) for the master reverb
  echo: dotted-quarter delay in beats (or None)
  seed: integer for deterministic RNG
"""
SONGS = [
    # MUS_TITLE — Heroic fanfare, fast brass + strings, triumphant
    dict(ident="MUS_TITLE", key="D", mode="major", bpm=110,
         form="AaB", prog_a=[0,4,5,3, 0,5,3,4], prog_b=[0,6,5,6, 0,4,6,5],
         center_a=24, center_b=24, contour_a=("arch","climb"), contour_b=("climb","fall"),
         rh="march", rh_b="drive", lead="brass", lead2="strings", pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
         extra="glock", extram="sparkle", choir=True, choirg=.35,
         drums="fanfare", mask=["pabldx", "pablcdx", "pbcldxe"],
         gain={"l":1.0, "p":.55, "b":.85, "a":.4, "c":.5, "d":.9, "x":.45, "e":.35},
         reverb=(1.6, .22), echo=None, seed=1001),

    # MUS_INTRO — Vast, slow build, choir + strings, mysterious
    dict(ident="MUS_INTRO", key="E", mode="minor", bpm=78,
         form="AAB", prog_a=[0,5,2,6, 0,3,4,1], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=17, center_b=19, contour_a=("arch","fall"), contour_b=("arch","climb"),
         rh="sparse", rh_b="flow", lead="strings", lead2=None, pad="pad", bass="sub",
         arp="harp", arpp="up", arpr=4, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.4,
         drums="soft", mask=["paldxe", "paldxe", "pbldxe"],
         gain={"l":.9, "p":.5, "b":.8, "a":.35, "c":.45, "d":.55, "x":.4, "e":.4},
         reverb=(2.2, .28), echo=2, seed=1002),

    # MUS_COLONY9 — Peaceful, daytime, strings + flute + harp arps
    dict(ident="MUS_COLONY9", key="G", mode="major", bpm=98,
         form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=26, center_b=26, contour_a=("arch","arch2"), contour_b=("lilt","arch"),
         rh="flow", rh_b="lilt", lead="flute", lead2="ocarina", pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="strings", counterm="answer",
         extra="glock", extram="sparkle", choir=False,
         drums="walk", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
         gain={"l":.95, "p":.5, "b":.85, "a":.42, "c":.48, "d":.75, "x":.45},
         reverb=(1.4, .2), echo=None, seed=1003),

    # MUS_TENSION — Low brooding pulse, brass pads, tension
    dict(ident="MUS_TENSION", key="D", mode="minor", bpm=108,
         form="AB", prog_a=[0,6,5,4, 0,6,5,4], prog_b=[0,4,3,5, 0,4,5,3],
         center_a=14, center_b=16, contour_a=("fall","wave"), contour_b=("arch","arch2"),
         rh="drive", rh_b="march", lead="brass", lead2=None, pad="pad", bass="sbass",
         arp="pulse", arpp="drive16", arpr=1, counter="choir", counterm="stab",
         extra="metal", extram="hit", choir=False,
         drums="mech", mask=["pabld", "pbcld"],
         gain={"l":.85, "p":.45, "b":.9, "a":.5, "c":.45, "d":.9, "x":.5},
         reverb=(1.0, .18), echo=2, seed=1004),

    # MUS_BATTLE — Driving rock, battle feel, square lead + brass
    dict(ident="MUS_BATTLE", key="A", mode="minor", bpm=138,
         form="AaB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,6,5,4, 0,4,6,5],
         center_a=22, center_b=24, contour_a=("climb","climb2"), contour_b=("climb","arch"),
         rh="run", rh_b="drive", lead="saw", lead2="brass", pad=None, bass="bass",
         arp="pulse", arpp="broken", arpr=1, arp_fast=1, counter="choir", counterm="harm",
         extra="pulse", extram="stab", choir=False,
         drums="battle", mask=["ablcdx", "abcx", "pbcldx"],
         gain={"l":.95, "p":0, "b":.95, "a":.55, "c":.4, "d":1.0, "x":.45},
         reverb=(.9, .15), echo=None, seed=1005),

    # MUS_VICTORY — Short fanfare, non-looping, brass + choir
    dict(ident="MUS_VICTORY", key="C", mode="major", bpm=132,
         form="A", prog_a=[0,4,5,0, 3,4,0,0], prog_b=[0,4,5,0, 3,4,0,0],
         center_a=24, center_b=24, contour_a=("arch","climb"), contour_b=("arch","climb"),
         rh="march", rh_b="march", lead="brass", lead2="strings", pad="pad", bass="bass",
         arp="glock", arpp="up", arpr=2, counter="choir", counterm="halves",
         extra="glock", extram="hit", choir=True, choirg=.4,
         drums="fanfare", mask=["pabldx"],
         gain={"l":1.0, "p":.5, "b":.9, "a":.35, "c":.5, "d":.95, "x":.4, "e":.4},
         reverb=(1.2, .2), echo=None, seed=1006),

    # MUS_QUIET — Night ambience, very sparse, piano + pad
    dict(ident="MUS_QUIET", key="F", mode="major", bpm=74,
         form="Aa", prog_a=[0,4,5,3, 0,2,5,4], prog_b=[0,4,5,3, 0,2,5,4],
         center_a=22, center_b=22, contour_a=("arch","fall"), contour_b=("arch","fall"),
         rh="sparse", rh_b="sparse", lead="piano", lead2=None, pad="pad", bass="sub",
         arp=None, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.35,
         drums="none", mask=["plcx", "plcx"],
         gain={"l":.7, "p":.55, "b":.75, "a":0, "c":.45, "d":0, "x":.35, "e":.35},
         reverb=(2.0, .3), echo=3, seed=1007),

    # MUS_VISION — Dreamy, bell-heavy, slow pulse
    dict(ident="MUS_VISION", key="C#", mode="minor", bpm=94,
         form="AB", prog_a=[0,6,5,6, 0,4,6,5], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=20, center_b=22, contour_a=("wave","wave2"), contour_b=("arch","lilt"),
         rh="lilt", rh_b="flow", lead="bell", lead2="glock", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=3, counter="choir", counterm="answer",
         extra="chime", extram="sparkle", choir=True, choirg=.3,
         drums="lilt", mask=["pabldx", "pbcldx"],
         gain={"l":.85, "p":.55, "b":.8, "a":.45, "c":.5, "d":.7, "x":.4, "e":.3},
         reverb=(1.8, .25), echo=2, seed=1008),

    # MUS_ENDING — Warm resolution, strings + piano, full choir
    dict(ident="MUS_ENDING", key="A", mode="major", bpm=92,
         form="AaB", prog_a=[0,4,5,3, 0,5,4,0], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=22, contour_a=("arch","climb"), contour_b=("arch","fall"),
         rh="flow", rh_b="sparse", lead="strings", lead2="piano", pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
         extra="glock", extram="sparkle", choir=True, choirg=.45,
         drums="soft", mask=["pabldx", "pabcx", "pbcldxe"],
         gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.5, "d":.6, "x":.4, "e":.45},
         reverb=(2.0, .25), echo=2, seed=1009),

    # MUS_TEPHRA — Cave, dripping water feel, ethnic flute + marimba
    dict(ident="MUS_TEPHRA", key="D", mode="minor", bpm=100,
         form="AaB", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,5,2,6, 0,3,4,1],
         center_a=19, center_b=21, contour_a=("arch","wave"), contour_b=("climb","arch"),
         rh="flow", rh_b="run", lead="flute", lead2="ocarina", pad="pad", bass="sbass",
         arp="marimba", arpp="up", arpr=2, counter="strings", counterm="answer",
         extra="mbox", extram="sparkle", choir=False,
         drums="tribal", mask=["pabldx", "pabcx", "pbcldx"],
         gain={"l":.9, "p":.5, "b":.85, "a":.5, "c":.45, "d":.85, "x":.4},
         reverb=(1.6, .22), echo=2, seed=1010),

    # MUS_GAUR — Wide plains, heroic, strings + brass + flute
    dict(ident="MUS_GAUR", key="Eb", mode="major", bpm=106,
         form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=26, center_b=28, contour_a=("arch","climb"), contour_b=("lilt","arch"),
         rh="march", rh_b="flow", lead="strings", lead2="flute", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=2, counter="brass", counterm="halves",
         extra="glock", extram="sparkle", choir=True, choirg=.35,
         drums="pop", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
         gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.45, "d":.8, "x":.45, "e":.35},
         reverb=(1.5, .2), echo=None, seed=1011),

    # MUS_FRONTIER — Village, warm, acoustic guitar feel (pluck) + flute
    dict(ident="MUS_FRONTIER", key="G", mode="major", bpm=94,
         form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,3,6,4, 0,4,3,5],
         center_a=24, center_b=22, contour_a=("arch","arch2"), contour_b=("wave","arch"),
         rh="flow", rh_b="lilt", lead="pluck", lead2="flute", pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="strings", counterm="answer",
         extra="chime", extram="sparkle", choir=False,
         drums="walk", mask=["pabldx", "pabcx", "pbcldx"],
         gain={"l":.9, "p":.5, "b":.85, "a":.45, "c":.45, "d":.75, "x":.4},
         reverb=(1.4, .2), echo=None, seed=1012),

    # MUS_MAKNA — Forest, magical, ethereal bells + choir
    dict(ident="MUS_MAKNA", key="F", mode="lydian", bpm=98,
         form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,6,5, 0,4,5,3],
         center_a=26, center_b=28, contour_a=("arch","climb"), contour_b=("wave2","arch"),
         rh="lilt", rh_b="flow", lead="bell", lead2="glock", pad="pad", bass="sub",
         arp="chime", arpp="up", arpr=3, counter="choir", counterm="sustain",
         extra="glass", extram="sparkle", choir=True, choirg=.4,
         drums="lilt", mask=["pabldx", "pabcx", "pbcldxe"],
         gain={"l":.85, "p":.55, "b":.8, "a":.45, "c":.5, "d":.7, "x":.4, "e":.4},
         reverb=(1.8, .25), echo=2, seed=1013),

    # MUS_SATORL — Marsh, misty, slow, low strings + flute
    dict(ident="MUS_SATORL", key="Bb", mode="minor", bpm=80,
         form="AaB", prog_a=[0,6,5,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
         center_a=15, center_b=17, contour_a=("fall","wave"), contour_b=("arch","fall"),
         rh="sparse", rh_b="flow", lead="flute", lead2="ocarina", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="strings", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.35,
         drums="soft", mask=["paldxe", "pabcx", "pbldxe"],
         gain={"l":.85, "p":.55, "b":.8, "a":.4, "c":.45, "d":.55, "x":.4, "e":.35},
         reverb=(2.2, .3), echo=3, seed=1014),

    # MUS_ERYTH — Sea, expansive, strings + brass + choir
    dict(ident="MUS_ERYTH", key="Ab", mode="major", bpm=102,
         form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=26, contour_a=("arch","climb"), contour_b=("lilt","arch"),
         rh="march", rh_b="flow", lead="strings", lead2="brass", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=2, counter="choir", counterm="halves",
         extra="glock", extram="sparkle", choir=True, choirg=.4,
         drums="pop", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
         gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.5, "d":.8, "x":.45, "e":.4},
         reverb=(1.8, .22), echo=2, seed=1015),

    # MUS_ALCAMOTH — High Entia city, majestic, choir + organ + strings
    dict(ident="MUS_ALCAMOTH", key="C", mode="major", bpm=96,
         form="AaB", prog_a=[0,4,5,3, 0,5,4,0], prog_b=[0,6,5,4, 0,4,5,3],
         center_a=28, center_b=26, contour_a=("arch","climb"), contour_b=("arch","fall"),
         rh="flow", rh_b="sparse", lead="choir", lead2="organ", pad="pad", bass="sub",
         arp="harp", arpp="alberti", arpr=3, counter="strings", counterm="halves",
         extra="bell", extram="sparkle", choir=True, choirg=.5,
         drums="march", mask=["pabldx", "pabcx", "pbcldxe"],
         gain={"l":.9, "p":.5, "b":.8, "a":.4, "c":.55, "d":.7, "x":.4, "e":.5},
         reverb=(2.0, .25), echo=2, seed=1016),

    # MUS_MECHONIS — Mechanical, industrial, pulse + metal percussion
    dict(ident="MUS_MECHONIS", key="D", mode="phryg", bpm=116,
         form="AB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,5,6,4, 0,4,3,5],
         center_a=16, center_b=18, contour_a=("wave","climb"), contour_b=("arch","wave"),
         rh="drive", rh_b="drive", lead="saw", lead2="pulse", pad=None, bass="sbass",
         arp="pulse", arpp="drive16", arpr=1, arp_fast=1, counter="metal", counterm="stab",
         extra="metal", extram="hit", choir=False,
         drums="mech", mask=["abldx", "bcldx"],
         gain={"l":.9, "p":0, "b":.95, "a":.55, "c":.5, "d":1.0, "x":.5},
         reverb=(.8, .15), echo=1, seed=1017),

    # MUS_PRISON — Dark, oppressive, low brass + taiko
    dict(ident="MUS_PRISON", key="F#", mode="minor", bpm=88,
         form="AB", prog_a=[0,6,5,4, 0,4,3,5], prog_b=[0,1,4,5, 0,4,5,1],
         center_a=12, center_b=14, contour_a=("fall","wave"), contour_b=("climb","wave"),
         rh="march", rh_b="drive", lead="horn", lead2=None, pad="pad", bass="sub",
         arp=None, counter="choir", counterm="sustain",
         extra="anvil", extram="hit", choir=True, choirg=.35,
         drums="taiko", mask=["pbcldxe", "pbcldxe"],
         gain={"l":.85, "p":.45, "b":.9, "a":0, "c":.5, "d":1.0, "x":.5, "e":.35},
         reverb=(1.2, .2), echo=2, seed=1018),

    # MUS_CORE — Final dungeon, intense, full orchestral
    dict(ident="MUS_CORE", key="G", mode="minor", bpm=130,
         form="AaB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=24, center_b=26, contour_a=("climb","climb2"), contour_b=("arch","climb"),
         rh="run", rh_b="drive", lead="strings", lead2="brass", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=1, arp_fast=1, counter="choir", counterm="harm",
         extra="glock", extram="stab", choir=True, choirg=.4,
         drums="boss", mask=["pabldx", "pabcx", "pbcldx"],
         gain={"l":.95, "p":.55, "b":.95, "a":.55, "c":.55, "d":1.0, "x":.5, "e":.4},
         reverb=(1.0, .18), echo=1, seed=1019),

    # MUS_BOSS — Standard boss, driving battle feel
    dict(ident="MUS_BOSS", key="A", mode="minor", bpm=142,
         form="AB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,4,3,5, 0,6,5,4],
         center_a=22, center_b=24, contour_a=("climb","arch"), contour_b=("wave","climb"),
         rh="run", rh_b="drive", lead="saw", lead2="brass", pad=None, bass="bass",
         arp="pulse", arpp="drive16", arpr=1, arp_fast=1, counter="choir", counterm="harm",
         extra="pulse", extram="stab", choir=False,
         drums="boss", mask=["abldx", "bcldx"],
         gain={"l":.95, "p":0, "b":.95, "a":.55, "c":.5, "d":1.0, "x":.5},
         reverb=(.8, .15), echo=1, seed=1020),

    # MUS_FACED_BOSS — Faced Mechon boss, mechanical + tragic
    dict(ident="MUS_FACED_BOSS", key="D", mode="phryg", bpm=124,
         form="AaB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,6,5,4, 0,4,5,3],
         center_a=18, center_b=20, contour_a=("wave","climb"), contour_b=("arch","wave"),
         rh="drive", rh_b="run", lead="saw", lead2="horn", pad="pad", bass="sbass",
         arp="pulse", arpp="broken", arpr=1, arp_fast=1, counter="metal", counterm="stab",
         extra="anvil", extram="hit", choir=True, choirg=.3,
         drums="mech", mask=["pabldx", "pabcx", "pbcldx"],
         gain={"l":.9, "p":.45, "b":.9, "a":.5, "c":.5, "d":.95, "x":.5, "e":.3},
         reverb=(1.0, .18), echo=1, seed=1021),

    # MUS_SAD — Tragic cutscene, slow strings + piano
    dict(ident="MUS_SAD", key="E", mode="minor", bpm=72,
         form="Aa", prog_a=[0,6,5,4, 0,3,4,1], prog_b=[0,6,5,4, 0,3,4,1],
         center_a=16, center_b=18, contour_a=("fall","arch"), contour_b=("fall","arch"),
         rh="sparse", rh_b="sparse", lead="strings", lead2="piano", pad="pad", bass="sub",
         arp=None, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.4,
         drums="none", mask=["plcx", "plcx"],
         gain={"l":.85, "p":.55, "b":.75, "a":0, "c":.5, "d":0, "x":.35, "e":.4},
         reverb=(2.2, .3), echo=3, seed=1022),

    # MUS_HOPE — Uplifting resolution, strings + brass + choir
    dict(ident="MUS_HOPE", key="F", mode="major", bpm=98,
         form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=26, contour_a=("arch","climb"), contour_b=("lilt","arch"),
         rh="flow", rh_b="sparse", lead="strings", lead2="brass", pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
         extra="glock", extram="sparkle", choir=True, choirg=.45,
         drums="soft", mask=["pabldx", "pabcx", "pbcldxe"],
         gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.5, "d":.6, "x":.4, "e":.45},
         reverb=(1.8, .22), echo=2, seed=1023),

    # MUS_FINAL — Final battle, epic, full orchestral
    dict(ident="MUS_FINAL", key="Bb", mode="minor", bpm=148,
         form="AaBaB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,4,3,5, 0,6,5,4],
         center_a=24, center_b=26, contour_a=("climb","climb2"), contour_b=("arch","climb"),
         rh="run", rh_b="drive", lead="strings", lead2="brass", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=1, arp_fast=1, counter="choir", counterm="harm",
         extra="glock", extram="stab", choir=True, choirg=.5,
         drums="boss", mask=["pabldx", "pabcx", "pablcdx", "pabcx", "pbcldx"],
         gain={"l":1.0, "p":.55, "b":1.0, "a":.55, "c":.6, "d":1.0, "x":.55, "e":.5},
         reverb=(.9, .15), echo=1, seed=1024),

    # MUS_NIGHT — Night version of area themes, very quiet
    dict(ident="MUS_NIGHT", key="C", mode="minor", bpm=68,
         form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
         center_a=18, center_b=18, contour_a=("wave","fall"), contour_b=("wave","fall"),
         rh="sparse", rh_b="sparse", lead="piano", lead2=None, pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.35,
         drums="none", mask=["plcx", "plcx"],
         gain={"l":.6, "p":.5, "b":.7, "a":.3, "c":.4, "d":0, "x":.3, "e":.35},
         reverb=(2.5, .35), echo=3, seed=1025),

    # ─────────────────────────────────────────────────────────────────────
    # NIGHT VARIANTS FOR BASE MAPS
    # ─────────────────────────────────────────────────────────────────────

    # MUS_COLONY9_NIGHT
    dict(ident="MUS_COLONY9_NIGHT", key="G", mode="major", bpm=72,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=24, contour_a=("arch","lilt"), contour_b=("arch","fall"),
         rh="sparse", rh_b="flow", lead="flute", lead2="ocarina", pad="pad", bass="bass",
         arp="harp", arpp="wide", arpr=3, counter="strings", counterm="sustain",
         extra="glock", extram="sparkle", choir=False,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.7, "p":.4, "b":.6, "a":.3, "c":.35, "d":0, "x":.3, "e":0},
         reverb=(2.0, .25), echo=2, seed=2001),

    # MUS_TEPHRA_NIGHT
    dict(ident="MUS_TEPHRA_NIGHT", key="D", mode="minor", bpm=68,
         form="Aa", prog_a=[0,5,2,6, 0,3,4,1], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=16, center_b=18, contour_a=("wave","fall"), contour_b=("arch","climb"),
         rh="sparse", rh_b="flow", lead="flute", lead2="marimba", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.35,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.6, "p":.45, "b":.65, "a":.25, "c":.4, "d":0, "x":.3, "e":.35},
         reverb=(2.5, .3), echo=3, seed=2002),

    # MUS_LEG_NIGHT (Bionis Leg Night)
    dict(ident="MUS_LEG_NIGHT", key="G", mode="minor", bpm=66,
         form="AaB", prog_a=[0,5,6,4, 0,4,3,5], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=18, center_b=20, contour_a=("wave","fall"), contour_b=("lilt","arch"),
         rh="sparse", rh_b="flow", lead="cello", lead2="flute", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=3, counter="strings", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.3,
         drums="soft", mask=["plcxe", "plcxe", "pabcx"],
         gain={"l":.7, "p":.4, "b":.6, "a":.3, "c":.35, "d":.3, "x":.3, "e":0},
         reverb=(2.2, .28), echo=2, seed=2003),

    # MUS_FRONTIER_NIGHT
    dict(ident="MUS_FRONTIER_NIGHT", key="G", mode="major", bpm=70,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=24, contour_a=("arch","lilt"), contour_b=("arch","fall"),
         rh="sparse", rh_b="lilt", lead="pluck", lead2="flute", pad="pad", bass="bass",
         arp="harp", arpp="wide", arpr=3, counter="strings", counterm="sustain",
         extra="glock", extram="sparkle", choir=False,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.7, "p":.4, "b":.6, "a":.3, "c":.35, "d":0, "x":.3, "e":0},
         reverb=(1.8, .22), echo=2, seed=2004),

    # MUS_MAKNA_NIGHT
    dict(ident="MUS_MAKNA_NIGHT", key="F", mode="lydian", bpm=68,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=24, contour_a=("wave","fall"), contour_b=("climb","arch"),
         rh="sparse", rh_b="flow", lead="bell", lead2="kalimba", pad="pad", bass="sub",
         arp="glass", arpp="wide", arpr=4, counter="choir", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.4,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.6, "p":.4, "b":.6, "a":.25, "c":.35, "d":0, "x":.25, "e":.35},
         reverb=(2.8, .35), echo=3, seed=2005),

    # MUS_SATORL_NIGHT
    dict(ident="MUS_SATORL_NIGHT", key="Bb", mode="minor", bpm=66,
         form="Aa", prog_a=[0,5,6,4, 0,4,3,5], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=16, center_b=18, contour_a=("fall","wave"), contour_b=("lilt","arch"),
         rh="sparse", rh_b="flow", lead="flute", lead2="cello", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="strings", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.35,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.6, "p":.4, "b":.65, "a":.25, "c":.35, "d":0, "x":.3, "e":.35},
         reverb=(2.5, .3), echo=3, seed=2006),

    # MUS_ERYTH_NIGHT
    dict(ident="MUS_ERYTH_NIGHT", key="Ab", mode="major", bpm=70,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=24, contour_a=("arch","lilt"), contour_b=("arch","fall"),
         rh="sparse", rh_b="flow", lead="strings", lead2="flute", pad="pad", bass="bass",
         arp="harp", arpp="wide", arpr=3, counter="choir", counterm="sustain",
         extra="glock", extram="sparkle", choir=True, choirg=.4,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.7, "p":.4, "b":.6, "a":.3, "c":.35, "d":0, "x":.3, "e":.35},
         reverb=(2.0, .25), echo=2, seed=2007),

    # MUS_ALCAMOTH_NIGHT
    dict(ident="MUS_ALCAMOTH_NIGHT", key="C", mode="major", bpm=68,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=24, center_b=24, contour_a=("arch","lilt"), contour_b=("arch","fall"),
         rh="sparse", rh_b="flow", lead="choir", lead2="organ", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=3, counter="choir", counterm="sustain",
         extra="glock", extram="sparkle", choir=True, choirg=.5,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.6, "p":.4, "b":.55, "a":.25, "c":.35, "d":0, "x":.25, "e":.4},
         reverb=(2.5, .3), echo=2, seed=2008),

    # MUS_MECHONIS_NIGHT
    dict(ident="MUS_MECHONIS_NIGHT", key="D", mode="phryg", bpm=72,
         form="AB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,5,6,4, 0,4,3,5],
         center_a=16, center_b=18, contour_a=("wave","climb"), contour_b=("arch","wave"),
         rh="drive", rh_b="march", lead="saw", lead2="pulse", pad="pad", bass="sbass",
         arp="pulse", arpp="drive16", arpr=1, counter="metal", counterm="stab",
         extra="metal", extram="hit", choir=False,
         drums="mech", mask=["abldx", "bcldx"],
         gain={"l":.7, "p":.3, "b":.75, "a":.4, "c":.4, "d":.6, "x":.4, "e":0},
         reverb=(1.0, .15), echo=1, seed=2009),

    # MUS_PRISON_NIGHT
    dict(ident="MUS_PRISON_NIGHT", key="F#", mode="minor", bpm=64,
         form="AB", prog_a=[0,6,5,4, 0,4,3,5], prog_b=[0,1,4,5, 0,4,5,1],
         center_a=12, center_b=14, contour_a=("fall","wave"), contour_b=("climb","wave"),
         rh="march", rh_b="drive", lead="horn", lead2=None, pad="pad", bass="sub",
         arp=None, counter="choir", counterm="sustain",
         extra="anvil", extram="hit", choir=True, choirg=.35,
         drums="taiko", mask=["pbcldxe", "pbcldxe"],
         gain={"l":.65, "p":.35, "b":.75, "a":0, "c":.4, "d":.5, "x":.4, "e":.3},
         reverb=(1.5, .2), echo=2, seed=2010),

    # MUS_CORE_NIGHT
    dict(ident="MUS_CORE_NIGHT", key="G", mode="minor", bpm=70,
         form="AaB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=22, center_b=24, contour_a=("climb","wave"), contour_b=("arch","climb"),
         rh="sparse", rh_b="drive", lead="strings", lead2="brass", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=1, counter="choir", counterm="harm",
         extra="glock", extram="stab", choir=True, choirg=.4,
         drums="boss", mask=["pabldx", "pabcx", "pbcldx"],
         gain={"l":.7, "p":.4, "b":.7, "a":.35, "c":.4, "d":.5, "x":.35, "e":.35},
         reverb=(1.2, .18), echo=1, seed=2011),

    # MUS_FALLEN_ARM_NIGHT
    dict(ident="MUS_FALLEN_ARM_NIGHT", key="E", mode="minor", bpm=66,
         form="Aa", prog_a=[0,5,6,4, 0,4,3,5], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=16, center_b=18, contour_a=("fall","wave"), contour_b=("lilt","arch"),
         rh="sparse", rh_b="flow", lead="cello", lead2="piano", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="strings", counterm="sustain",
         extra="chime", extram="sparkle", choir=True, choirg=.3,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.6, "p":.4, "b":.6, "a":.25, "c":.35, "d":0, "x":.3, "e":.35},
         reverb=(2.2, .28), echo=2, seed=2012),

    # MUS_MEMORY_NIGHT
    dict(ident="MUS_MEMORY_NIGHT", key="F", mode="major", bpm=64,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
         center_a=22, center_b=22, contour_a=("arch","lilt"), contour_b=("arch","fall"),
         rh="sparse", rh_b="flow", lead="piano", lead2="strings", pad="pad", bass="sub",
         arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
         extra="glock", extram="sparkle", choir=True, choirg=.35,
         drums="none", mask=["plcxe", "plcxe"],
         gain={"l":.55, "p":.4, "b":.55, "a":.2, "c":.3, "d":0, "x":.25, "e":.35},
         reverb=(3.0, .4), echo=3, seed=2013),

    # MUS_GALAHAD_NIGHT
    dict(ident="MUS_GALAHAD_NIGHT", key="F#", mode="minor", bpm=64,
         form="AB", prog_a=[0,6,5,4, 0,4,3,5], prog_b=[0,1,4,5, 0,4,5,1],
         center_a=12, center_b=14, contour_a=("fall","wave"), contour_b=("climb","wave"),
         rh="march", rh_b="drive", lead="horn", lead2=None, pad="pad", bass="sub",
         arp=None, counter="choir", counterm="sustain",
         extra="anvil", extram="hit", choir=True, choirg=.35,
         drums="taiko", mask=["pbcldxe", "pbcldxe"],
         gain={"l":.65, "p":.35, "b":.75, "a":0, "c":.4, "d":.5, "x":.4, "e":.3},
         reverb=(1.5, .2), echo=2, seed=2014),

    # MUS_MECH_FIELD_NIGHT
    dict(ident="MUS_MECH_FIELD_NIGHT", key="D", mode="phryg", bpm=72,
         form="AB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,5,6,4, 0,4,3,5],
         center_a=16, center_b=18, contour_a=("wave","climb"), contour_b=("arch","wave"),
         rh="drive", rh_b="march", lead="saw", lead2="pulse", pad="pad", bass="sbass",
         arp="pulse", arpp="drive16", arpr=1, counter="metal", counterm="stab",
         extra="metal", extram="hit", choir=False,
         drums="mech", mask=["abldx", "bcldx"],
         gain={"l":.7, "p":.3, "b":.75, "a":.4, "c":.4, "d":.6, "x":.4, "e":0},
         reverb=(1.0, .15), echo=1, seed=2015),

    # MUS_MENU — Menu screen, short loop
    dict(ident="MUS_MENU", key="G", mode="major", bpm=110,
         form="A", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=24, center_b=24, contour_a=("arch","climb"), contour_b=("arch","climb"),
         rh="march", rh_b="march", lead="piano", lead2=None, pad="pad", bass="bass",
         arp="harp", arpp="alberti", arpr=2, counter="strings", counterm="answer",
         extra="glock", extram="hit", choir=False,
         drums="pop", mask=["pabldx"],
         gain={"l":.9, "p":.5, "b":.85, "a":.4, "c":.45, "d":.75, "x":.4},
         reverb=(1.2, .18), echo=None, seed=1026),

    # MUS_SHOP — Shop theme, light and cheerful
    dict(ident="MUS_SHOP", key="D", mode="major", bpm=120,
         form="Aa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,4,5,3, 0,5,1,4],
         center_a=26, center_b=26, contour_a=("arch","arch2"), contour_b=("arch","arch2"),
         rh="lilt", rh_b="lilt", lead="pluck", lead2="flute", pad="pad", bass="bass",
         arp="harp", arpp="broken", arpr=2, counter="strings", counterm="answer",
         extra="glock", extram="sparkle", choir=False,
         drums="walk", mask=["pabldx", "pabcx"],
         gain={"l":.9, "p":.5, "b":.85, "a":.45, "c":.45, "d":.75, "x":.4},
         reverb=(1.3, .18), echo=None, seed=1027),
]

# ─────────────────────────────────────────────────────────────────────
# NEW TRACKS (appended after MUS_SHOP = 27)
# ─────────────────────────────────────────────────────────────────────

# Day/night variants for each region
# Each region gets a distinct day theme and a night variant

SONGS += [
# MUS_COLONY6 (Colony 6 reconstruction) - Day
dict(ident="MUS_COLONY6", key="G", mode="major", bpm=94,
     form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=25, center_b=23, contour_a=("arch","climb"), contour_b=("lilt","arch"),
     rh="flow", rh_b="lilt", lead="flute", lead2="piano", pad="pad", bass="bass",
     arp="harp", arpp="alberti", arpr=2, counter="strings", counterm="answer",
     extra="glock", extram="sparkle", choir=True, choirg=.35,
     drums="walk", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
     gain={"l":.9, "p":.5, "b":.85, "a":.4, "c":.45, "d":.75, "x":.4, "e":.35},
     reverb=(1.5, .2), echo=None, seed=2001),

# MUS_COLONY6_NIGHT
dict(ident="MUS_COLONY6_NIGHT", key="Eb", mode="major", bpm=72,
     form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=20, center_b=20, contour_a=("wave","fall"), contour_b=("wave","fall"),
     rh="sparse", rh_b="sparse", lead="piano", lead2=None, pad="pad", bass="sub",
     arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.6, "p":.5, "b":.7, "a":.3, "c":.4, "d":0, "x":.3, "e":.35},
     reverb=(2.5, .35), echo=3, seed=2002),

# MUS_GLASSVEIN (Glassvein Caves) - Day
dict(ident="MUS_GLASSVEIN", key="D", mode="phryg", bpm=98,
     form="AaB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,6,5,4, 0,4,3,5],
     center_a=18, center_b=20, contour_a=("wave","climb"), contour_b=("arch","wave"),
     rh="flow", rh_b="run", lead="kalimba", lead2="dulcimer", pad="pad", bass="sbass",
     arp="marimba", arpp="up", arpr=2, counter="strings", counterm="answer",
     extra="glass", extram="sparkle", choir=False,
     drums="tribal", mask=["pabldx", "pabcx", "pbcldx"],
     gain={"l":.85, "p":.45, "b":.9, "a":.5, "c":.45, "d":.85, "x":.5},
     reverb=(1.8, .22), echo=2, seed=2003),

# MUS_GLASSVEIN_NIGHT
dict(ident="MUS_GLASSVEIN_NIGHT", key="Bb", mode="phryg", bpm=70,
     form="Aa", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,1,4,5, 0,4,5,1],
     center_a=15, center_b=15, contour_a=("fall","wave"), contour_b=("fall","wave"),
     rh="sparse", rh_b="sparse", lead="dulcimer", lead2=None, pad="pad", bass="sub",
     arp="glass", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.3,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.55, "p":.5, "b":.65, "a":.3, "c":.4, "d":0, "x":.3, "e":.3},
     reverb=(2.8, .35), echo=3, seed=2004),

# MUS_HALCYON (Halcyon Valley) - Day
dict(ident="MUS_HALCYON", key="F", mode="lydian", bpm=100,
     form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,6,5, 0,4,5,3],
     center_a=27, center_b=25, contour_a=("arch","climb"), contour_b=("wave2","arch"),
     rh="lilt", rh_b="flow", lead="panflute", lead2="flute", pad="pad", bass="bass",
     arp="harp", arpp="broken", arpr=2, counter="strings", counterm="answer",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="walk", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
     gain={"l":.9, "p":.5, "b":.85, "a":.45, "c":.45, "d":.75, "x":.4, "e":.35},
     reverb=(1.6, .22), echo=None, seed=2005),

# MUS_HALCYON_NIGHT
dict(ident="MUS_HALCYON_NIGHT", key="Db", mode="lydian", bpm=68,
     form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=22, center_b=22, contour_a=("wave","fall"), contour_b=("wave","fall"),
     rh="sparse", rh_b="sparse", lead="piano", lead2="panflute", pad="pad", bass="sub",
     arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.6, "p":.5, "b":.7, "a":.3, "c":.4, "d":0, "x":.3, "e":.35},
     reverb=(2.5, .35), echo=3, seed=2006),

# MUS_MIRROR_LAKE (Mirror Lake) - Day
dict(ident="MUS_MIRROR_LAKE", key="Ab", mode="major", bpm=96,
     form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=26, center_b=24, contour_a=("arch","climb"), contour_b=("lilt","arch"),
     rh="flow", rh_b="lilt", lead="vox", lead2="flute", pad="pad", bass="bass",
     arp="chime", arpp="alberti", arpr=3, counter="strings", counterm="halves",
     extra="glass", extram="sparkle", choir=True, choirg=.4,
     drums="soft", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":.9, "p":.55, "b":.85, "a":.4, "c":.5, "d":.6, "x":.4, "e":.4},
     reverb=(2.0, .25), echo=2, seed=2007),

# MUS_MIRROR_LAKE_NIGHT
dict(ident="MUS_MIRROR_LAKE_NIGHT", key="F", mode="major", bpm=66,
     form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=20, center_b=20, contour_a=("wave","fall"), contour_b=("wave","fall"),
     rh="sparse", rh_b="sparse", lead="piano", lead2=None, pad="pad", bass="sub",
     arp="chime", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.55, "p":.5, "b":.65, "a":.25, "c":.4, "d":0, "x":.25, "e":.35},
     reverb=(3.0, .4), echo=4, seed=2008),

# MUS_WINDGATE (Windgate Pass) - Day
dict(ident="MUS_WINDGATE", key="G", mode="mixo", bpm=104,
     form="AaB", prog_a=[0,5,6,4, 0,5,3,4], prog_b=[0,4,5,3, 0,5,1,4],
     center_a=24, center_b=22, contour_a=("climb","arch"), contour_b=("arch","fall"),
     rh="march", rh_b="flow", lead="horn", lead2="flute", pad="pad", bass="bass",
     arp="harp", arpp="broken", arpr=2, counter="brass", counterm="halves",
     extra="glock", extram="sparkle", choir=True, choirg=.35,
     drums="march", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":.9, "p":.5, "b":.9, "a":.4, "c":.5, "d":.75, "x":.4, "e":.35},
     reverb=(1.5, .2), echo=None, seed=2009),

# MUS_WINDGATE_NIGHT
dict(ident="MUS_WINDGATE_NIGHT", key="Eb", mode="mixo", bpm=72,
     form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=18, center_b=18, contour_a=("wave","fall"), contour_b=("wave","fall"),
     rh="sparse", rh_b="sparse", lead="piano", lead2="horn", pad="pad", bass="sub",
     arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.3,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.55, "p":.5, "b":.65, "a":.25, "c":.4, "d":0, "x":.25, "e":.3},
     reverb=(2.5, .3), echo=3, seed=2010),

# MUS_SKYREACH (Skyreach Ruins) - Day
dict(ident="MUS_SKYREACH", key="C", mode="major", bpm=92,
     form="AaB", prog_a=[0,4,5,3, 0,5,4,0], prog_b=[0,6,5,4, 0,4,5,3],
     center_a=28, center_b=26, contour_a=("arch","climb"), contour_b=("arch","fall"),
     rh="flow", rh_b="sparse", lead="choir", lead2="organ", pad="pad", bass="sub",
     arp="harp", arpp="alberti", arpr=3, counter="strings", counterm="halves",
     extra="bell", extram="sparkle", choir=True, choirg=.5,
     drums="march", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":.9, "p":.5, "b":.8, "a":.4, "c":.55, "d":.7, "x":.4, "e":.5},
     reverb=(2.0, .25), echo=2, seed=2011),

# MUS_SKYREACH_NIGHT
dict(ident="MUS_SKYREACH_NIGHT", key="Ab", mode="major", bpm=68,
     form="Aa", prog_a=[0,3,6,4, 0,4,3,5], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=22, center_b=22, contour_a=("wave","fall"), contour_b=("wave","fall"),
     rh="sparse", rh_b="sparse", lead="piano", lead2="choir", pad="pad", bass="sub",
     arp="harp", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="bell", extram="sparkle", choir=True, choirg=.4,
     drums="none", mask=["plcx", "plcx"],
     gain={"l":.55, "p":.5, "b":.65, "a":.25, "c":.4, "d":0, "x":.25, "e":.4},
     reverb=(2.8, .35), echo=3, seed=2012),

# ─────────────────────────────────────────────────────────────────────
# BATTLE VARIANTS
# ─────────────────────────────────────────────────────────────────────

# MUS_BOSS2 - Unique Monster (distinct from standard boss)
dict(ident="MUS_BOSS2", key="E", mode="phryg", bpm=136,
     form="AaB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,6,5,4, 0,4,3,5],
     center_a=20, center_b=22, contour_a=("wave","climb"), contour_b=("arch","wave"),
     rh="drive", rh_b="run", lead="saw", lead2="horn", pad="pad", bass="sbass",
     arp="pulse", arpp="broken", arpr=1, arp_fast=1, counter="metal", counterm="stab",
     extra="anvil", extram="hit", choir=True, choirg=.3,
     drums="boss", mask=["pabldx", "pabcx", "pbcldx"],
     gain={"l":.9, "p":.45, "b":.95, "a":.55, "c":.5, "d":1.0, "x":.5, "e":.3},
     reverb=(1.0, .18), echo=1, seed=3001),

# MUS_CHAIN_ATTACK - Chain Attack mode
dict(ident="MUS_CHAIN_ATTACK", key="Bb", mode="major", bpm=150,
     form="AaBaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=28, center_b=26, contour_a=("climb","climb2"), contour_b=("arch","climb"),
     rh="run", rh_b="drive", lead="brass", lead2="strings", pad="pad", bass="bass",
     arp="harp", arpp="drive16", arpr=1, arp_fast=1, counter="choir", counterm="harm",
     extra="glock", extram="stab", choir=True, choirg=.5,
     drums="drive", mask=["pabldx", "pabcx", "pablcdx", "pabcx", "pbcldx"],
     gain={"l":1.0, "p":.55, "b":1.0, "a":.6, "c":.6, "d":1.0, "x":.6, "e":.5},
     reverb=(.8, .12), echo=None, seed=3002),

# MUS_VICTORY2 - Victory fanfare (alternate)
dict(ident="MUS_VICTORY2", key="F", mode="major", bpm=140,
     form="A", prog_a=[0,4,5,0, 3,4,0,0], prog_b=[0,4,5,0, 3,4,0,0],
     center_a=26, center_b=26, contour_a=("arch","climb"), contour_b=("arch","climb"),
     rh="fanfare", rh_b="fanfare", lead="brass", lead2="strings", pad="pad", bass="bass",
     arp="glock", arpp="up", arpr=2, counter="choir", counterm="halves",
     extra="glock", extram="hit", choir=True, choirg=.45,
     drums="fanfare", mask=["pabldx"],
     gain={"l":1.0, "p":.5, "b":.9, "a":.35, "c":.5, "d":1.0, "x":.4, "e":.45},
     reverb=(1.2, .2), echo=None, seed=3003, oneshot=True, ceiling=.95),

# MUS_DEFEAT - Game over / defeat
dict(ident="MUS_DEFEAT", key="C", mode="minor", bpm=60,
     form="A", prog_a=[0,6,5,4, 0,3,4,1], prog_b=[0,6,5,4, 0,3,4,1],
     center_a=14, center_b=14, contour_a=("fall","arch"), contour_b=("fall","arch"),
     rh="sparse", rh_b="sparse", lead="strings", lead2="piano", pad="pad", bass="sub",
     arp=None, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.4,
     drums="none", mask=["plcxe"],
     gain={"l":.8, "p":.5, "b":.7, "a":0, "c":.5, "d":0, "x":.3, "e":.4},
     reverb=(3.0, .4), echo=4, seed=3004, oneshot=True, ceiling=.85),

# ─────────────────────────────────────────────────────────────────────
# HUB / SPECIAL AREA THEMES
# ─────────────────────────────────────────────────────────────────────

# MUS_COLONY_RECON - Colony 6 reconstruction hub
dict(ident="MUS_COLONY_RECON", key="G", mode="major", bpm=96,
     form="AaBa", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=25, center_b=23, contour_a=("arch","climb"), contour_b=("lilt","arch"),
     rh="flow", rh_b="lilt", lead="flute", lead2="piano", pad="pad", bass="bass",
     arp="harp", arpp="alberti", arpr=2, counter="strings", counterm="answer",
     extra="glock", extram="sparkle", choir=True, choirg=.4,
     drums="walk", mask=["pabldx", "pabcx", "pablcdx", "pabcx"],
     gain={"l":.9, "p":.5, "b":.85, "a":.4, "c":.45, "d":.75, "x":.4, "e":.4},
     reverb=(1.5, .2), echo=None, seed=4001),

# MUS_QUEST_BOARD - Quest board / festival theme
dict(ident="MUS_QUEST_BOARD", key="D", mode="major", bpm=116,
     form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,3,6,4, 0,4,3,5],
     center_a=26, center_b=24, contour_a=("arch","climb"), contour_b=("wave","arch"),
     rh="lilt", rh_b="pop", lead="pluck", lead2="flute", pad="pad", bass="bass",
     arp="harp", arpp="broken", arpr=2, counter="strings", counterm="answer",
     extra="glock", extram="sparkle", choir=False,
     drums="pop", mask=["pabldx", "pabcx", "pbcldx"],
     gain={"l":.9, "p":.5, "b":.85, "a":.45, "c":.45, "d":.8, "x":.4},
     reverb=(1.3, .18), echo=None, seed=4002),

# MUS_SECRET_CAVE - Secret area / cave theme
dict(ident="MUS_SECRET_CAVE", key="E", mode="minor", bpm=78,
     form="AaB", prog_a=[0,6,5,4, 0,3,4,1], prog_b=[0,1,4,5, 0,4,5,1],
     center_a=16, center_b=18, contour_a=("fall","wave"), contour_b=("climb","wave"),
     rh="sparse", rh_b="flow", lead="dulcimer", lead2="kalimba", pad="pad", bass="sub",
     arp="glass", arpp="wide", arpr=3, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="soft", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":.85, "p":.5, "b":.8, "a":.4, "c":.45, "d":.55, "x":.4, "e":.35},
     reverb=(2.2, .3), echo=3, seed=4003),

# MUS_RAIN_AMBIENCE - Rain/fog ambience (loopable, minimal)
dict(ident="MUS_RAIN_AMBIENCE", key="C", mode="minor", bpm=60,
     form="A", prog_a=[0,6,5,4, 0,6,5,4], prog_b=[0,6,5,4, 0,6,5,4],
     center_a=12, center_b=12, contour_a=("fall","flat"), contour_b=("fall","flat"),
     rh="sparse", rh_b="sparse", lead="piano", lead2=None, pad="pad", bass="sub",
     arp="chime", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.3,
     drums="none", mask=["plcxe"],
     gain={"l":.3, "p":.4, "b":.4, "a":.2, "c":.3, "d":0, "x":.2, "e":.3},
     reverb=(3.5, .45), echo=4, seed=4004),

# MUS_FOG_AMBIENCE - Fog ambience
dict(ident="MUS_FOG_AMBIENCE", key="F#", mode="minor", bpm=56,
     form="A", prog_a=[0,5,6,4, 0,5,6,4], prog_b=[0,5,6,4, 0,5,6,4],
     center_a=10, center_b=10, contour_a=("flat","fall"), contour_b=("flat","fall"),
     rh="sparse", rh_b="sparse", lead="vox", lead2=None, pad="pad", bass="sub",
     arp="glass", arpp="wide", arpr=4, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.35,
     drums="none", mask=["plcxe"],
     gain={"l":.25, "p":.4, "b":.35, "a":.15, "c":.3, "d":0, "x":.15, "e":.35},
     reverb=(4.0, .5), echo=4, seed=4005),

# ─────────────────────────────────────────────────────────────────────
# EMOTIONAL CUTSCENE THEMES
# ─────────────────────────────────────────────────────────────────────

# MUS_CUTSCENE_SAD - Sad / tragic
dict(ident="MUS_CUTSCENE_SAD", key="E", mode="minor", bpm=68,
     form="AaB", prog_a=[0,6,5,4, 0,3,4,1], prog_b=[0,5,6,4, 0,4,3,5],
     center_a=14, center_b=16, contour_a=("fall","arch"), contour_b=("climb","wave"),
     rh="sparse", rh_b="flow", lead="cello", lead2="piano", pad="pad", bass="sub",
     arp=None, counter="choir", counterm="sustain",
     extra="chime", extram="sparkle", choir=True, choirg=.4,
     drums="none", mask=["plcxe", "pabcx", "pbcldxe"],
     gain={"l":.85, "p":.55, "b":.75, "a":0, "c":.5, "d":0, "x":.35, "e":.4},
     reverb=(2.5, .35), echo=3, seed=5001, oneshot=True, ceiling=.9),

# MUS_CUTSCENE_HOPEFUL - Hopeful / resolution
dict(ident="MUS_CUTSCENE_HOPEFUL", key="F", mode="major", bpm=92,
     form="AaB", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=24, center_b=26, contour_a=("arch","climb"), contour_b=("lilt","arch"),
     rh="flow", rh_b="sparse", lead="strings", lead2="brass", pad="pad", bass="bass",
     arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
     extra="glock", extram="sparkle", choir=True, choirg=.45,
     drums="soft", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.5, "d":.6, "x":.4, "e":.45},
     reverb=(2.0, .25), echo=2, seed=5002, oneshot=True, ceiling=.9),

# MUS_CUTSCENE_TENSE - Tense / suspense
dict(ident="MUS_CUTSCENE_TENSE", key="C", mode="phryg", bpm=80,
     form="AB", prog_a=[0,1,4,5, 0,4,5,1], prog_b=[0,6,5,4, 0,4,3,5],
     center_a=16, center_b=18, contour_a=("wave","climb"), contour_b=("arch","wave"),
     rh="drive", rh_b="march", lead="pulse", lead2="horn", pad="pad", bass="sbass",
     arp="pulse", arpp="drive16", arpr=1, counter="metal", counterm="stab",
     extra="metal", extram="hit", choir=True, choirg=.3,
     drums="mech", mask=["pabldx", "pbcldx"],
     gain={"l":.8, "p":.45, "b":.9, "a":.5, "c":.5, "d":.9, "x":.5, "e":.3},
     reverb=(1.0, .18), echo=1, seed=5003, oneshot=True, ceiling=.9),

# MUS_CUTSCENE_TRIUMPHANT - Triumphant / victory
dict(ident="MUS_CUTSCENE_TRIUMPHANT", key="Bb", mode="major", bpm=108,
     form="AaB", prog_a=[0,4,5,3, 0,5,4,0], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=28, center_b=26, contour_a=("arch","climb"), contour_b=("arch","fall"),
     rh="march", rh_b="sparse", lead="brass", lead2="strings", pad="pad", bass="bass",
     arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
     extra="glock", extram="sparkle", choir=True, choirg=.5,
     drums="fanfare", mask=["pabldx", "pabcx", "pbcldxe"],
     gain={"l":1.0, "p":.55, "b":.95, "a":.4, "c":.55, "d":.8, "x":.4, "e":.5},
     reverb=(1.8, .22), echo=2, seed=5004, oneshot=True, ceiling=.95),

# ─────────────────────────────────────────────────────────────────────
# ENDING / CREDITS
# ─────────────────────────────────────────────────────────────────────

# MUS_CREDITS - Ending credits piece (longer form, oneshot)
dict(ident="MUS_CREDITS", key="D", mode="major", bpm=84,
     form="AaBbA", prog_a=[0,4,5,3, 0,5,1,4], prog_b=[0,2,5,4, 0,4,5,3],
     center_a=26, center_b=24, contour_a=("arch","climb"), contour_b=("lilt","arch"),
     rh="flow", rh_b="sparse", lead="strings", lead2="piano", pad="pad", bass="bass",
     arp="harp", arpp="alberti", arpr=2, counter="choir", counterm="halves",
     extra="glock", extram="sparkle", choir=True, choirg=.5,
     drums="soft", mask=["pabldx", "pabcx", "pablcdx", "pabcx", "pabldx"],
     gain={"l":.95, "p":.55, "b":.85, "a":.4, "c":.5, "d":.6, "x":.4, "e":.5},
     reverb=(3.0, .3), echo=2, seed=6001, oneshot=True, ceiling=.95),
]

# Additional SFX names that need to be appended to audio_ids.h
NEW_SFX = [
    "SFX_QUEST", "SFX_BREAK", "SFX_WARP", "SFX_CHAIN", "SFX_QUEST_DONE",
    "SFX_AFFINITY", "SFX_LANDMARK", "SFX_SAVE", "SFX_BOOK", "SFX_WHISTLE",
    "SFX_SWIM", "SFX_JUMP", "SFX_DASH", "SFX_COUNTER",
    "SFX_MONADO_BUSTER", "SFX_MONADO_PURGE", "SFX_MONADO_SHIELD", "SFX_MONADO_SPEED",
    "SFX_TALENT", "SFX_OVERKILL", "SFX_ELEMENT", "SFX_DEBUFF",
]