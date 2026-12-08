#!/usr/bin/env python3
"""Extract wild encounters, evolutions and boss levels from the Heart & Soul source.

Usage: python3 tools/extract.py /path/to/pokemonHnS
Writes data/raw/*.json next to this repository.
"""
import collections
import json
import os
import re
import sys

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- maps
maps = {}
for d in os.listdir(f"{SRC}/data/maps"):
    p = f"{SRC}/data/maps/{d}/map.json"
    if os.path.exists(p):
        j = json.load(open(p))
        maps[j["id"]] = {"dir": d, "json": j}


def neighbours(mid):
    j = maps[mid]["json"]
    for c in j.get("connections") or []:
        yield c["map"]
    for w in j.get("warp_events") or []:
        yield w["dest_map"]


# Only maps reachable from New Bark Town are real Heart & Soul maps; the rest
# are unused Hoenn leftovers from the Emerald base.
reachable = {"MAP_NEW_BARK_TOWN"}
queue = collections.deque(reachable)
while queue:
    m = queue.popleft()
    for n in neighbours(m):
        if n in maps and n not in reachable:
            reachable.add(n)
            queue.append(n)

# Maps that switch to the Night table (others always use the first table).
time_split_dirs = set()
for d in os.listdir(f"{SRC}/data/maps"):
    p = f"{SRC}/data/maps/{d}/scripts.inc"
    if os.path.exists(p) and "SetTimeBasedEncounters" in open(p).read():
        time_split_dirs.add(d)


def has_breakable_rocks(mid):
    return any("BREAKABLE_ROCK" in (o.get("graphics_id") or "")
               for o in maps[mid]["json"].get("object_events") or [])


# ---------------------------------------------------------- encounters
enc_json = json.load(open(f"{SRC}/src/data/wild_encounters.json"))
group = enc_json["wild_encounter_groups"][0]
rates = {f["type"]: f["encounter_rates"] for f in group["fields"]}
fish_groups = next(f for f in group["fields"] if f["type"] == "fishing_mons")["groups"]

tables = collections.OrderedDict()
for e in group["encounters"]:
    if e["map"] in reachable:
        tables.setdefault(e["map"], []).append(e)


def species_name(s):
    return s.replace("SPECIES_", "")


rows = []
for mid, ts in tables.items():
    variants = [("any", ts[0])]
    if len(ts) >= 2:
        # Table 0 = day, table 1 = night (tables 2/3 are "modern spawns",
        # unused on Heart & Soul maps).
        variants = [("day", ts[0]), ("night", ts[1])]
    rock_method = "rock_smash" if has_breakable_rocks(mid) else "headbutt"
    for time, t in variants:
        def add(method, mons, slot_rates):
            agg = {}
            for mon, r in zip(mons, slot_rates):
                sp = species_name(mon["species"])
                if sp == "NONE":
                    continue
                a = agg.setdefault(sp, {"rate": 0, "min": 999, "max": 0})
                a["rate"] += r
                a["min"] = min(a["min"], mon["min_level"])
                a["max"] = max(a["max"], mon["max_level"])
            total = sum(r for mon, r in zip(mons, slot_rates) if mon["species"] != "SPECIES_NONE") or 1
            for sp, a in agg.items():
                rows.append({
                    "map": mid[4:], "time": time, "method": method, "species": sp,
                    "rate": round(100 * a["rate"] / total), "min": a["min"], "max": a["max"],
                })
        if "land_mons" in t:
            add("grass", t["land_mons"]["mons"], rates["land_mons"])
        if "water_mons" in t:
            add("surf", t["water_mons"]["mons"], rates["water_mons"])
        if "rock_smash_mons" in t:
            add(rock_method, t["rock_smash_mons"]["mons"], rates["rock_smash_mons"])
        if "fishing_mons" in t:
            mons = t["fishing_mons"]["mons"]
            for rod, idx in fish_groups.items():
                add(rod, [mons[i] for i in idx], [rates["fishing_mons"][i] for i in idx])

# Collapse day/night rows that are identical into "any".
merged = {}
for r in rows:
    key = (r["map"], r["method"], r["species"])
    merged.setdefault(key, {})[r["time"]] = r
final = []
for (m, method, sp), by_time in merged.items():
    if "any" in by_time:
        final.append(by_time["any"])
    elif "day" in by_time and "night" in by_time:
        r = dict(by_time["day"])
        r["time"] = "any"
        r["min"] = min(by_time["day"]["min"], by_time["night"]["min"])
        r["max"] = max(by_time["day"]["max"], by_time["night"]["max"])
        r["rate"] = max(by_time["day"]["rate"], by_time["night"]["rate"])
        final.append(r)
    else:
        final.extend(by_time.values())

map_info = {mid[4:]: {"dir": maps[mid]["dir"],
                      "timeSplitInSource": maps[mid]["dir"] in time_split_dirs}
            for mid in tables}
json.dump({"maps": map_info, "encounters": final},
          open(f"{OUT}/encounters.json", "w"), indent=1)

# ---------------------------------------------------------- evolutions
evo_src = open(f"{SRC}/src/data/pokemon/evolution.h").read()
evos = collections.defaultdict(list)
for m in re.finditer(r"\[SPECIES_(\w+)\]\s*=\s*\{(.*?)\}\},", evo_src, re.S):
    frm = m.group(1)
    for method, param, to in re.findall(r"\{(EVO_\w+),\s*([\w]+),\s*SPECIES_(\w+)\}", m.group(2) + "}"):
        evos[frm].append({"method": method[4:], "param": param.replace("ITEM_", ""), "to": to})

names_src = open(f"{SRC}/src/data/text/species_names.h").read()
names = dict(re.findall(r"\[SPECIES_(\w+)\]\s*=\s*_\(\"(.*?)\"\)", names_src))

# Types, gender ratio and egg groups (needed for breeding rules).
info_src = open(f"{SRC}/src/data/pokemon/species_info.h").read()
info = {}
for m in re.finditer(r"\[SPECIES_(\w+)\]\s*=\s*\{(.*?)\n    \},", info_src, re.S):
    body = m.group(2)
    types = re.search(r"\.types = \{ TYPE_(\w+), TYPE_(\w+) \}", body)
    gender = re.search(r"\.genderRatio = ([^,\n]+)", body)
    eggs = re.search(r"\.eggGroups = \{ EGG_GROUP_(\w+), EGG_GROUP_(\w+) \}", body)
    common = re.search(r"\.itemCommon\s*=\s*ITEM_(\w+)", body)
    rare = re.search(r"\.itemRare\s*=\s*ITEM_(\w+)", body)
    if not types:
        continue
    info[m.group(1)] = {
        "types": sorted(set(types.groups()), key=types.groups().index),
        "gender": gender.group(1).strip() if gender else None,
        "eggGroups": sorted(set(eggs.groups())) if eggs else [],
        "itemCommon": common.group(1) if common else None,
        "itemRare": rare.group(1) if rare else None,
    }

# Level at which a species learns a move (for move-based evolutions).
learn_src = open(f"{SRC}/src/data/pokemon/level_up_learnsets.h").read()
ptr_src = open(f"{SRC}/src/data/pokemon/level_up_learnset_pointers.h").read()
learnsets = {}
for m in re.finditer(r"static const u16 (s\w+LevelUpLearnset)\[\] = \{(.*?)\};", learn_src, re.S):
    learnsets[m.group(1)] = {mv: int(lv) for lv, mv in
                             re.findall(r"LEVEL_UP_MOVE\(\s*(\d+),\s*MOVE_(\w+)\)", m.group(2))}
pointers = dict(re.findall(r"\[SPECIES_(\w+)\] = (s\w+LevelUpLearnset),", ptr_src))
for frm, lst in evos.items():
    for e in lst:
        if e["method"] == "MOVE":
            move = e["param"].replace("MOVE_", "")
            e["param"] = move
            e["learnLevel"] = learnsets.get(pointers.get(frm), {}).get(move)

json.dump({"evolutions": evos, "names": names, "info": info},
          open(f"{OUT}/species.json", "w"), indent=1)

# ---------------------------------------------------------- boss levels
parties = open(f"{SRC}/src/data/trainer_parties.h").read()
levels = {}
for m in re.finditer(r"sParty_(\w+)\[\] = \{(.*?)\n\};", parties, re.S):
    lv = [int(x) for x in re.findall(r"\.lvl = (\d+)", m.group(2))]
    if lv:
        levels[m.group(1)] = max(lv)
json.dump(levels, open(f"{OUT}/trainer_max_levels.json", "w"), indent=1)

print(f"maps: {len(tables)}  encounter rows: {len(final)}  evo sources: {len(evos)}")
