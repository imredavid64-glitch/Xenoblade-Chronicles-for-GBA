#!/usr/bin/env python3
"""Verify environment markers and reachability."""
import sys
sys.path.insert(0, 'tools')
sys.path.insert(0, 'tools/art')
import re
import numpy as np
from gbalib import lz77_decompress
from env_render import decode_tiles4, metatile_pe

# Parse env.c to get the arrays
def parse_array(text, name):
    """Extract array data from C source."""
    pattern = rf'const\s+\w+\s+{re.escape(name)}\s*\[\d+\]\s*__attribute__\(\(aligned\(4\)\)\)\s*=\s*\{{([^}}]+)\}};'
    m = re.search(pattern, text, re.DOTALL)
    if not m:
        return None
    vals = re.findall(r'(\d+)', m.group(1))
    return [int(v) for v in vals]

with open('src/gen/env.c', 'r') as f:
    c = f.read()

# Parse all arrays
map_lab_tiles_lz = parse_array(c, 'map_lab_tiles_lz')
map_lab_pal = parse_array(c, 'map_lab_pal')
map_lab_meta = parse_array(c, 'map_lab_meta')
map_lab_attr = parse_array(c, 'map_lab_attr')
map_lab_ground_lz = parse_array(c, 'map_lab_ground_lz')
map_lab_over_lz = parse_array(c, 'map_lab_over_lz')

map_square_tiles_lz = parse_array(c, 'map_square_tiles_lz')
map_square_pal = parse_array(c, 'map_square_pal')
map_square_meta = parse_array(c, 'map_square_meta')
map_square_attr = parse_array(c, 'map_square_attr')
map_square_ground_lz = parse_array(c, 'map_square_ground_lz')
map_square_over_lz = parse_array(c, 'map_square_over_lz')

# Convert u32 arrays to bytes
import struct
def u32_to_bytes(arr):
    return b''.join(struct.pack('<I', v) for v in arr)

# Check map_lab
lab_tiles_raw = lz77_decompress(u32_to_bytes(map_lab_tiles_lz))
pe, tr = metatile_pe(lab_tiles_raw, map_lab_meta)
ground = np.frombuffer(lz77_decompress(u32_to_bytes(map_lab_ground_lz)), dtype='<u2').reshape(14,20)
over = np.frombuffer(lz77_decompress(u32_to_bytes(map_lab_over_lz)), dtype='<u2').reshape(14,20)
attrs = list(map_lab_attr)
solid_lab = np.zeros((14,20), dtype=bool)
for y in range(14):
    for x in range(20):
        gid = ground[y,x]
        oid = over[y,x]
        a = attrs[gid] | (attrs[oid] if oid < len(attrs) else 0)
        solid_lab[y,x] = bool(a & 1)

print('LAB ground metatiles around path:')
for y in range(10, 14):
    for x in range(8, 13):
        gid = ground[y,x]
        oid = over[y,x]
        a = attrs[gid] | (attrs[oid] if oid < len(attrs) else 0)
        print(f'  ({x},{y}) gid={gid} oid={oid} attr={a} solid={bool(a&1)}')

lab_marks = {
    'LAB_START': (10,11), 'LAB_EXIT': (10,13), 'LAB_REYN': (8,10), 'LAB_FIORA': (12,10), 'LAB_MONADO': (5,8)
}
print()
print('LAB markers:')
for n,(x,y) in lab_marks.items():
    s = solid_lab[y,x]
    print(f'  {n}: ({x},{y}) solid={s}')

# Check map_square
sq_tiles_raw = lz77_decompress(u32_to_bytes(map_square_tiles_lz))
pe, tr = metatile_pe(sq_tiles_raw, map_square_meta)
ground = np.frombuffer(lz77_decompress(u32_to_bytes(map_square_ground_lz)), dtype='<u2').reshape(36,48)
over = np.frombuffer(lz77_decompress(u32_to_bytes(map_square_over_lz)), dtype='<u2').reshape(36,48)
attrs = list(map_square_attr)
solid_sq = np.zeros((36,48), dtype=bool)
for y in range(36):
    for x in range(48):
        gid = ground[y,x]
        oid = over[y,x]
        a = attrs[gid] | (attrs[oid] if oid < len(attrs) else 0)
        solid_sq[y,x] = bool(a & 1)

sq_marks = {
    'SQ_FROM_LAB': (7,18), 'SQ_LAB_DOOR': (6,17), 'SQ_CENTER': (24,24), 'SQ_NPC1': (18,20), 'SQ_NPC2': (29,20),
    'SQ_NPC3': (18,26), 'SQ_NPC4': (30,26), 'SQ_NPC5': (22,16), 'SQ_NPC6': (27,16),
    'SQ_GATE': (24,11), 'SQ_FIORA': (20,23), 'SQ_DUNBAN': (28,23), 'SQ_MECHON1': (21,18), 'SQ_MECHON2': (27,18), 'SQ_MECHON3': (24,27),
    'SQ_CAM_ATTACK': (24,18)
}
print()
print('SQ markers:')
for n,(x,y) in sq_marks.items():
    s = solid_sq[y,x]
    print(f'  {n}: ({x},{y}) solid={s}')

# BFS reachability
def bfs(solid, start, goal):
    w, h = solid.shape[1], solid.shape[0]
    seen = {start}
    todo = [start]
    while todo:
        x,y = todo.pop()
        if (x,y) == goal:
            return True
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            nx, ny = x+dx, y+dy
            if 0 <= nx < w and 0 <= ny < h and not solid[ny,nx] and (nx,ny) not in seen:
                seen.add((nx,ny))
                todo.append((nx,ny))
    return False

print()
print('Reachability LAB:')
print('  LAB_START -> LAB_EXIT:', bfs(solid_lab, (10,11), (10,13)))

print()
print('Reachability SQ:')
print('  SQ_FROM_LAB -> SQ_GATE:', bfs(solid_sq, (7,18), (24,11)))
for k in ('SQ_NPC1','SQ_NPC2','SQ_NPC3','SQ_NPC4','SQ_NPC5','SQ_NPC6','SQ_MECHON1','SQ_MECHON2','SQ_MECHON3','SQ_FIORA','SQ_DUNBAN'):
    coords = {'SQ_NPC1':(18,20), 'SQ_NPC2':(29,20), 'SQ_NPC3':(18,26), 'SQ_NPC4':(30,26), 'SQ_NPC5':(22,16), 'SQ_NPC6':(27,16),
              'SQ_MECHON1':(21,18), 'SQ_MECHON2':(27,18), 'SQ_MECHON3':(24,27), 'SQ_FIORA':(20,23), 'SQ_DUNBAN':(28,23)}
    print(f'  SQ_CENTER -> {k}:', bfs(solid_sq, (24,24), coords[k]))

# ROM sizes
print()
print('ROM sizes (compressed):')
print(f'  map_lab tiles: {len(map_lab_tiles_lz)*4} bytes')
print(f'  map_lab ground: {len(map_lab_ground_lz)*4} bytes')
print(f'  map_lab over: {len(map_lab_over_lz)*4} bytes')
print(f'  map_square tiles: {len(map_square_tiles_lz)*4} bytes')
print(f'  map_square ground: {len(map_square_ground_lz)*4} bytes')
print(f'  map_square over: {len(map_square_over_lz)*4} bytes')

# Total
total = (len(map_lab_tiles_lz)+len(map_lab_ground_lz)+len(map_lab_over_lz)+
         len(map_square_tiles_lz)+len(map_square_ground_lz)+len(map_square_over_lz))*4
print(f'  Total maps: {total} bytes')