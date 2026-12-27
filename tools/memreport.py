#!/usr/bin/env python3
"""Print a memory budget from the linker map + ROM size.

usage: memreport.py build/xenoblade.map xenoblade.gba
"""
import os
import re
import sys

mapfile, rom = sys.argv[1], sys.argv[2]
text = open(mapfile, errors="replace").read()


def sect(name):
    m = re.search(r"^%s\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)" % re.escape(name), text, re.M)
    return int(m.group(2), 16) if m else 0


iw = sect(".iwram") + sect(".iwram_bss")
ew = sect(".data") + sect(".bss")
rom_size = os.path.getsize(rom)
print(f"ROM    {rom_size/1024:9.1f} KB of 32768 KB   ({rom_size/1048576:.2f} MB)")
print(f"IWRAM  {iw/1024:9.1f} KB of    31 KB   (+ stack)  free {(31*1024-iw)/1024:.1f} KB")
print(f"EWRAM  {ew/1024:9.1f} KB of   256 KB             free {(256*1024-ew)/1024:.1f} KB")
