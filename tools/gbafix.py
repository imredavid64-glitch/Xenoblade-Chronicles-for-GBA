#!/usr/bin/env python3
"""Fill in the GBA cartridge header (logo, fixed byte, checksum) and pad the ROM.

usage: gbafix.py rom.gba [--title TITLE] [--code AAAA] [--maker 01] [--version N]
"""
import argparse

LOGO = bytes.fromhex(
    "24FFAE51699AA2213D84820A84E409AD11248B98C0817F21A352BE199309CE20"
    "10464A4AF82731EC58C7E83382E3CEBF85F4DF94CE4B09C194568AC01372A7FC"
    "9F844D73A3CA9A615897A327FC039876231DC76103 04AE56BF38840040A70EFDFF"
    "52FE036F9530F197FBC08560D68025A963BE03014E38E2F9A234FFBB3E0344780090"
    "CB88113A9465C07C6387F03CAFD625E48B380AAC7221D4F807".replace(" ", ""))
assert len(LOGO) == 156, len(LOGO)


def fix(data, title, code, maker, version):
    rom = bytearray(data)
    if len(rom) < 0xC0:
        raise SystemExit("ROM smaller than header")
    rom[0x04:0xA0] = LOGO
    rom[0xA0:0xAC] = title.encode("ascii")[:12].ljust(12, b"\0")
    rom[0xAC:0xB0] = code.encode("ascii")[:4].ljust(4, b"\0")
    rom[0xB0:0xB2] = maker.encode("ascii")[:2].ljust(2, b"\0")
    rom[0xB2] = 0x96
    rom[0xB3] = 0x00          # main unit code
    rom[0xB4] = 0x00          # device type
    rom[0xB5:0xBC] = bytes(7)
    rom[0xBC] = version
    rom[0xBE:0xC0] = bytes(2)
    rom[0xBD] = (-(sum(rom[0xA0:0xBD]) + 0x19)) & 0xFF
    # Pad to a multiple of 128 KiB and at least 512 KiB: mGBA treats ROMs <= 256 KiB whose
    # entry branch is not the "ancient toolchain" pattern as multiboot (loads into EWRAM).
    while len(rom) % 0x20000 or len(rom) < 0x80000:
        rom.append(0xFF)
    return bytes(rom)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--title", default="XENOBLADEGBA")
    ap.add_argument("--code", default="AXBE")
    ap.add_argument("--maker", default="01")
    ap.add_argument("--version", type=int, default=0)
    a = ap.parse_args()
    with open(a.rom, "rb") as f:
        out = fix(f.read(), a.title, a.code, a.maker, a.version)
    with open(a.rom, "wb") as f:
        f.write(out)
    print(f"gbafix: {a.rom} header fixed, {len(out)} bytes, checksum 0x{out[0xBD]:02X}")
