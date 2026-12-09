#!/usr/bin/env python3
"""Path search on a Heart & Soul 2.0 map: which warps can be reached from a start
point on foot, with Surf, Cut, Rock Smash or Strength.

Usage: python3 tools/reach.py /path/to/pokehns-expansion MapDir x,y [x,y ...]
Example: python3 tools/reach.py ../hns2 RuinsOfAlph_Outside_hns 20,7 38,26
"""
import collections
import json
import re
import struct
import sys

SRC, MAPDIR = sys.argv[1], sys.argv[2]
STARTS = [tuple(map(int, p.split(","))) for p in sys.argv[3:]]

names, i = {}, 0
for line in open(f"{SRC}/include/constants/metatile_behaviors.h"):
    m = re.match(r"\s*(MB_\w+)(\s*=\s*(\w+))?,", line)
    if m:
        if m.group(3):
            i = int(m.group(3), 0)
        names[i] = m.group(1)
        i += 1

mapj = json.load(open(f"{SRC}/data/maps/{MAPDIR}/map.json"))
layouts = json.load(open(f"{SRC}/data/layouts/layouts.json"))["layouts"]
lay = next(l for l in layouts if l.get("id") == mapj["layout"])
W, H = lay["width"], lay["height"]
blk = struct.unpack(f"<{W*H}H", open(f"{SRC}/{lay['blockdata_filepath']}", "rb").read())

headers = open(f"{SRC}/src/data/tilesets/headers.h").read()
metatiles = open(f"{SRC}/src/data/tilesets/metatiles.h").read()


def attr_file(tileset):
    sym = re.search(tileset + r"\s*=\s*\{.*?\.metatileAttributes = (\w+)", headers, re.S).group(1)
    return re.search(sym + r"\[\] = INCBIN_U16\(\"(.*?)\"\)", metatiles).group(1)


def load(path):
    d = open(f"{SRC}/{path}", "rb").read()
    return struct.unpack(f"<{len(d)//2}H", d)


pri, sec = load(attr_file(lay["primary_tileset"])), load(attr_file(lay["secondary_tileset"]))


def tile(x, y):
    v = blk[y * W + x]
    mid, col = v & 0x3FF, (v >> 10) & 3
    a = pri[mid] if mid < 640 else sec[mid - 640]
    return col, names.get(a & 0xFF, "?")


obstacles = {}
for o in mapj.get("object_events") or []:
    g = o.get("graphics_id", "")
    kind = "cut" if "CUT" in g else "rock_smash" if "BREAKABLE_ROCK" in g else "strength" if "BOULDER" in g else None
    if kind:
        obstacles[(o["x"], o["y"])] = kind
warps = {(w["x"], w["y"]): f"{i}:{w['dest_map'][4:]}" for i, w in enumerate(mapj["warp_events"])}
JUMP = {"MB_JUMP_EAST": (1, 0), "MB_JUMP_WEST": (-1, 0), "MB_JUMP_NORTH": (0, -1), "MB_JUMP_SOUTH": (0, 1)}


def search(moves):
    seen, q = set(STARTS), collections.deque(STARTS)
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in seen:
                continue
            col, b = tile(nx, ny)
            if (nx, ny) in warps:
                seen.add((nx, ny))
                continue
            if b in JUMP:
                if JUMP[b] == (dx, dy) and 0 <= nx + dx < W and 0 <= ny + dy < H:
                    land = (nx + dx, ny + dy)
                    if land not in seen:
                        seen.add(land)
                        q.append(land)
                continue
            ob = obstacles.get((nx, ny))
            if ob and ob not in moves:
                continue
            water = "WATER" in b
            if (col == 0 or ob) and (not water or "surf" in moves):
                seen.add((nx, ny))
                q.append((nx, ny))
    return {name for pos, name in warps.items() if pos in seen}


steps = [(), ("cut",), ("surf",), ("rock_smash",), ("strength",), ("cut", "surf"),
         ("strength", "surf"), ("strength", "rock_smash"), ("strength", "cut"),
         ("cut", "surf", "rock_smash", "strength")]
prev = set()
for moves in steps:
    got = search(set(moves))
    print("+".join(moves) or "walk", "->", sorted(got - prev) if moves else sorted(got))
    prev |= got if not moves else set()
