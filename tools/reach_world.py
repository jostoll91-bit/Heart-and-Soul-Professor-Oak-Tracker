#!/usr/bin/env python3
"""World-wide path search on the Heart & Soul 2.0 maps.

Walks tile by tile across map connections and warps and reports which maps can be
reached with a given set of field moves. Story NPCs are ignored unless their flag
is passed with --block (e.g. FLAG_HIDE_SUDOWOODO); story triggers are checked in
the scripts separately.

Usage:
  python3 tools/reach_world.py SRC --from MAP_ROUTE36_HNS:56,10 [--moves surf,strength]
                               [--block FLAG_HIDE_SUDOWOODO] [--show MAP_A,MAP_B]
Moves: surf, cut, rock_smash, strength, waterfall, whirlpool.
"""
import argparse
import collections
import json
import os
import re
import struct

WATER = {"MB_POND_WATER", "MB_INTERIOR_DEEP_WATER", "MB_DEEP_WATER", "MB_SOOTOPOLIS_DEEP_WATER",
         "MB_OCEAN_WATER", "MB_FAST_WATER", "MB_UNUSED_SOOTOPOLIS_DEEP_WATER",
         "MB_UNUSED_SOOTOPOLIS_DEEP_WATER_2", "MB_CYCLING_ROAD_WATER", "MB_NO_SURFACING"}
JUMP = {"MB_JUMP_EAST": (1, 0), "MB_JUMP_WEST": (-1, 0), "MB_JUMP_NORTH": (0, -1), "MB_JUMP_SOUTH": (0, 1),
        "MB_JUMP_NORTHEAST": (1, -1), "MB_JUMP_NORTHWEST": (-1, -1),
        "MB_JUMP_SOUTHEAST": (1, 1), "MB_JUMP_SOUTHWEST": (-1, 1)}


class World:
    def __init__(self, src):
        self.src = src
        self.names, i = {}, 0
        for line in open(f"{src}/include/constants/metatile_behaviors.h"):
            m = re.match(r"\s*(MB_\w+)(\s*=\s*(\w+))?,", line)
            if m:
                if m.group(3):
                    i = int(m.group(3), 0)
                self.names[i] = m.group(1)
                i += 1
        self.maps = {}
        for d in os.listdir(f"{src}/data/maps"):
            p = f"{src}/data/maps/{d}/map.json"
            if os.path.exists(p):
                j = json.load(open(p))
                self.maps[j["id"]] = j
        self.layouts = {l["id"]: l for l in json.load(open(f"{src}/data/layouts/layouts.json"))["layouts"] if "id" in l}
        self.headers = open(f"{src}/src/data/tilesets/headers.h").read()
        self.metatiles = open(f"{src}/src/data/tilesets/metatiles.h").read()
        self._attr, self._grid = {}, {}

    def attrs(self, tileset):
        if tileset not in self._attr:
            sym = re.search(tileset + r"\s*=\s*\{.*?\.metatileAttributes = (\w+)", self.headers, re.S).group(1)
            path = re.search(sym + r"\[\] = INCBIN_U16\(\"(.*?)\"\)", self.metatiles).group(1)
            d = open(f"{self.src}/{path}", "rb").read()
            self._attr[tileset] = struct.unpack(f"<{len(d)//2}H", d)
        return self._attr[tileset]

    def grid(self, mid):
        if mid not in self._grid:
            lay = self.layouts[self.maps[mid]["layout"]]
            W, H = lay["width"], lay["height"]
            blk = struct.unpack(f"<{W*H}H", open(f"{self.src}/{lay['blockdata_filepath']}", "rb").read())
            pri, sec = self.attrs(lay["primary_tileset"]), self.attrs(lay["secondary_tileset"])
            cells = []
            for v in blk:
                mt, col, z = v & 0x3FF, (v >> 10) & 3, v >> 12
                a = (pri[mt] if mt < len(pri) else 0) if mt < 640 else (sec[mt - 640] if mt - 640 < len(sec) else 0)
                cells.append((col, self.names.get(a & 0xFF, "?"), z))
            self._grid[mid] = (W, H, cells)
        return self._grid[mid]

    def objects(self, mid, moves, blockers):
        """Positions an object blocks, and the move each field-move obstacle needs."""
        block, need = set(), {}
        for o in self.maps[mid].get("object_events") or []:
            g, flag = o.get("graphics_id", ""), o.get("flag") or "0"
            pos = (o["x"], o["y"])
            if "CUT" in g:
                need[pos] = "cut"
            elif "BREAKABLE_ROCK" in g:
                need[pos] = "rock_smash"
            elif "BOULDER" in g:
                need[pos] = "strength"
            elif "WHIRLPOOL" in g:
                need[pos] = "whirlpool"
            elif flag in blockers:
                block.add(pos)
        return block, {p: m for p, m in need.items() if m not in moves}

    def search(self, starts, moves=(), blockers=()):
        moves, blockers = set(moves), set(blockers)
        cache = {}

        def info(mid):
            if mid not in cache:
                j = self.maps[mid]
                W, H, cells = self.grid(mid)
                block, need = self.objects(mid, moves, blockers)
                warps = {(w["x"], w["y"]): (w["dest_map"], int(w["dest_warp_id"]) if str(w["dest_warp_id"]).isdigit() else 0)
                         for w in j.get("warp_events") or []}
                conns = collections.defaultdict(list)
                for c in j.get("connections") or []:
                    conns[c["direction"]].append((c["map"], int(c["offset"])))
                cache[mid] = (W, H, cells, block, need, warps, conns)
            return cache[mid]

        def enter_warp(dest, idx):
            if dest not in self.maps:
                return None
            ws = self.maps[dest].get("warp_events") or []
            if idx >= len(ws):
                return None
            return (dest, ws[idx]["x"], ws[idx]["y"])

        # State includes the elevation like the engine (IsElevationMismatchAt):
        # tiles with elevation 0 or 15 connect every level, others only their own.
        def zof(m, x, y):
            W, H, cells = self.grid(m)
            return cells[y * W + x][2]

        def new_z(cur, tz):
            return cur if tz in (0, 15) else tz

        self._pending = []
        seen = set()
        q = collections.deque()
        for m, x, y in starts:
            s = (m, x, y, zof(m, x, y))
            seen.add(s)
            q.append(s)
        while q or self._pending:
            if not q:
                cm, tx, ty, cz = self._pending.pop()
                W2, H2, cells2 = self.grid(cm)
                col, b, tz = cells2[ty * W2 + tx]
                st = (cm, tx, ty, new_z(cz, tz))
                if st in seen or (col != 0 and b not in WATER):
                    continue
                seen.add(st)
                q.append(st)
                continue
            mid, x, y, z = q.popleft()
            W, H, cells, block, need, warps, conns = info(mid)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nm, nx, ny = mid, x + dx, y + dy
                if not (0 <= nx < W and 0 <= ny < H):
                    d = "right" if dx > 0 else "left" if dx < 0 else "down" if dy > 0 else "up"
                    targets = []
                    for cm, off in conns.get(d, []):
                        if cm not in self.maps:
                            continue
                        W2, H2, _ = self.grid(cm)
                        tx, ty = {"right": (0, y - off), "left": (W2 - 1, y - off),
                                  "down": (x - off, 0), "up": (x - off, H2 - 1)}[d]
                        if 0 <= tx < W2 and 0 <= ty < H2:
                            targets.append((cm, tx, ty))
                    for cm, tx, ty in targets[1:]:
                        self._pending.append((cm, tx, ty, z))
                    if not targets:
                        continue
                    nm, nx, ny = targets[0]
                W2, H2, cells2, block2, need2, warps2, _ = info(nm)
                col, b, tz = cells2[ny * W2 + nx]
                cur_b = info(mid)[2][y * info(mid)[0] + x][1]
                on_water, to_water = cur_b in WATER or cur_b == "MB_WATERFALL", b in WATER or b == "MB_WATERFALL"
                mismatch = z not in (0, 15) and tz not in (0, 15) and tz != z
                # Engine rules: start surfing from elevation 3 onto water; stop surfing
                # onto land of elevation 3 (IsPlayerFacingSurfableFishableWater / CanStopSurfing).
                if mismatch and not ((not on_water and to_water and z == 3 and "surf" in moves)
                                     or (on_water and not to_water and tz == 3)):
                    continue
                st = (nm, nx, ny, new_z(z, tz))
                if st in seen:
                    continue
                if (nx, ny) in warps2:
                    seen.add(st)
                    t = enter_warp(*warps2[(nx, ny)])
                    if t:
                        t = (t[0], t[1], t[2], zof(*t))
                        if t not in seen:
                            seen.add(t)
                            q.append(t)
                    continue
                if b in JUMP:
                    if JUMP[b][0] == dx and JUMP[b][1] == dy:
                        lx, ly = nx + dx, ny + dy
                        if 0 <= lx < W2 and 0 <= ly < H2:
                            land = (nm, lx, ly, new_z(z, cells2[ly * W2 + lx][2]))
                            if land not in seen:
                                seen.add(land)
                                q.append(land)
                    continue
                if (nx, ny) in block2 or (nx, ny) in need2:
                    continue
                if b == "MB_WATERFALL":
                    ok = "waterfall" in moves and "surf" in moves
                elif b in WATER:
                    ok = "surf" in moves
                else:
                    ok = col == 0
                if ok:
                    seen.add(st)
                    q.append(st)
        return {m for m, _, _, _ in seen}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--from", dest="start", required=True, action="append")
    ap.add_argument("--moves", default="")
    ap.add_argument("--block", default="")
    ap.add_argument("--show", default="")
    a = ap.parse_args()
    w = World(a.src)
    starts = []
    for s in a.start:
        m, xy = s.split(":")
        x, y = map(int, xy.split(","))
        starts.append((m, x, y))
    got = w.search(starts, [m for m in a.moves.split(",") if m], [f for f in a.block.split(",") if f])
    if a.show:
        for m in a.show.split(","):
            print(m, "yes" if m in got else "no")
    else:
        print(len(got), "maps:", " ".join(sorted(x[4:] for x in got)))


if __name__ == "__main__":
    main()
