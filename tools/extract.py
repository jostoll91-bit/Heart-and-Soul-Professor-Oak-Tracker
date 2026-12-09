#!/usr/bin/env python3
"""Extract tracker data from the Heart & Soul 2.0 source (pokehns-expansion).

Usage: python3 tools/extract.py /path/to/pokehns-expansion
       (tested with tag Release-v2.0.6)
Needs gcc (only its preprocessor is used) to resolve the #if switches in the
species data. Writes data/raw/*.json next to this repository.
"""
import collections
import json
import os
import re
import subprocess
import sys
import tempfile

SRC = os.path.abspath(sys.argv[1])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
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


# Only maps reachable from New Bark Town are Heart & Soul maps; FRLG and Hoenn
# maps from the expansion base are left out.
START = "MAP_NEW_BARK_TOWN_HNS"
reachable = {START}
queue = collections.deque(reachable)
while queue:
    m = queue.popleft()
    for n in neighbours(m):
        if n in maps and n not in reachable:
            reachable.add(n)
            queue.append(n)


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
    if e["map"] not in reachable:
        continue
    lab = e["base_label"]
    time = "night" if lab.endswith("_Night") else "day" if lab.endswith("_Day") else "any"
    tables.setdefault(e["map"], {})[time] = e

rows = []
for mid, by_time in tables.items():
    # The engine falls back to the day table when a night table is missing
    # (OW_TIME_OF_DAY_FALLBACK = TIME_DAY), so a lone table counts for both.
    variants = []
    if "day" in by_time and "night" in by_time:
        variants = [("day", by_time["day"]), ("night", by_time["night"])]
    else:
        variants = [("any", next(iter(by_time.values())))]
    rock_method = "rock_smash" if has_breakable_rocks(mid) else "headbutt"
    for time, t in variants:
        def add(method, mons, slot_rates):
            agg = {}
            for mon, r in zip(mons, slot_rates):
                sp = mon["species"].replace("SPECIES_", "")
                if sp == "NONE":
                    continue
                a = agg.setdefault(sp, {"rate": 0, "min": 999, "max": 0})
                a["rate"] += r
                a["min"] = min(a["min"], mon["min_level"])
                a["max"] = max(a["max"], mon["max_level"])
            total = sum(r for mon, r in zip(mons, slot_rates) if mon["species"] != "SPECIES_NONE") or 1
            for sp, a in agg.items():
                rows.append({"map": mid[4:].removesuffix("_HNS"), "time": time, "method": method, "species": sp,
                             "rate": round(100 * a["rate"] / total), "min": a["min"], "max": a["max"]})
        if "land_mons" in t:
            add("grass", t["land_mons"]["mons"], rates["land_mons"])
        if "water_mons" in t:
            add("surf", t["water_mons"]["mons"], rates["water_mons"])
        if "rock_smash_mons" in t:
            add(rock_method, t["rock_smash_mons"]["mons"], rates["rock_smash_mons"])
        if "fishing_mons" in t:
            mons = t["fishing_mons"]["mons"]
            for rod, idx in fish_groups.items():
                add(rod, [mons[i] for i in idx if i < len(mons)], [rates["fishing_mons"][i] for i in idx if i < len(mons)])

# Collapse identical day/night rows into "any".
merged = {}
for r in rows:
    merged.setdefault((r["map"], r["method"], r["species"]), {})[r["time"]] = r
final = []
for key, by_time in merged.items():
    if "any" in by_time:
        final.append(by_time["any"])
    elif "day" in by_time and "night" in by_time:
        r = dict(by_time["day"])
        r.update(time="any", min=min(by_time["day"]["min"], by_time["night"]["min"]),
                 max=max(by_time["day"]["max"], by_time["night"]["max"]),
                 rate=max(by_time["day"]["rate"], by_time["night"]["rate"]))
        final.append(r)
    else:
        final.extend(by_time.values())

map_info = {mid[4:].removesuffix("_HNS"): {"dir": maps[mid]["dir"], "tables": sorted(tables[mid])} for mid in tables}
json.dump({"maps": map_info, "encounters": final}, open(f"{OUT}/encounters.json", "w"), indent=1)

# ---------------------------------------------------------- species (via the C preprocessor)
inc = []
for h in ("constants/global.h", "config/general.h", "config/species_enabled.h", "config/pokemon.h",
          "config/overworld.h", "config/battle.h", "config/item.h"):
    inc += ["-include", f"{SRC}/include/{h}"]
with tempfile.NamedTemporaryFile(suffix=".c", delete=False) as tmp:
    pp_path = tmp.name
subprocess.run(["gcc", "-E", "-P", "-w", "-x", "c", "-DTRUE=1", "-DFALSE=0", *inc,
                f"-I{SRC}/include", f"-I{SRC}/src/data/pokemon",
                f"{SRC}/src/data/pokemon/species_info.h", "-o", pp_path], check=True)
pp = open(pp_path).read()
os.unlink(pp_path)

blocks = {}
heads = list(re.finditer(r"^    \[SPECIES_(\w+)\] =", pp, re.M))
for i, m in enumerate(heads):
    end = heads[i + 1].start() if i + 1 < len(heads) else len(pp)
    blocks[m.group(1)] = pp[m.end():end]


def default_list(text):
    """'{ A, DEFAULT(A, B) }' -> [A, B] (DEFAULT(a, ) means a)."""
    text = re.sub(r"DEFAULT\(\s*(\w+)\s*,\s*\)", r"\1", text)
    text = re.sub(r"DEFAULT\(\s*\w+\s*,\s*(\w+)\s*\)", r"\1", text)
    return re.findall(r"[A-Z_][A-Z0-9_]+", text)


# learnsets: the gen 3 tables (default) with modern sets as fallback
learn = {}
for f in ("gen_7.h", "gen_3.h"):
    src = open(f"{SRC}/src/data/pokemon/level_up_learnsets/{f}").read()
    for m in re.finditer(r"static const struct LevelUpMove (s\w+LevelUpLearnset)\[\] = \{(.*?)\};", src, re.S):
        learn[m.group(1)] = {mv: int(lv) for lv, mv in re.findall(r"LEVEL_UP_MOVE\(\s*(\d+),\s*MOVE_(\w+)\)", m.group(2))}

TIME = {"TIME_NIGHT": "NIGHT", "TIME_DAY": "DAY", "TIME_MORNING": "DAY", "TIME_EVENING": "DAY"}

info, evolutions, names = {}, {}, {}
for sid, body in blocks.items():
    name = re.search(r'\.speciesName = _\("(.*?)"\)', body)
    types = re.search(r"\.types = (\{.*?\})", body)
    if not name or not types:
        continue
    names[sid] = name.group(1)
    gender = re.search(r"\.genderRatio = ([^,\n]+(?:\([^)]*\))?)", body)
    g = gender.group(1).strip() if gender else ""
    gtxt = "GENDERLESS" if "GENDERLESS" in g else "MALE" if g.strip() == "MON_MALE" or g == "0" else \
        "FEMALE" if "MON_FEMALE" in g or "254" == g else "MIXED"
    eggs = re.search(r"\.eggGroups = (\{.*?\})", body)
    common = re.search(r"\.itemCommon = ITEM_(\w+)", body)
    rare = re.search(r"\.itemRare = ITEM_(\w+)", body)
    ls = re.search(r"\.levelUpLearnset = (s\w+LevelUpLearnset)", body)
    info[sid] = {
        "types": list(dict.fromkeys(t.replace("TYPE_", "") for t in default_list(types.group(1)))),
        "gender": gtxt,
        "eggGroups": sorted({e.replace("EGG_GROUP_", "") for e in default_list(eggs.group(1))}) if eggs else [],
        "itemCommon": common.group(1) if common else None,
        "itemRare": rare.group(1) if rare else None,
    }
    evo = re.search(r"\.evolutions = \(const struct Evolution\[\]\) \{(.*?)\{ EVOLUTIONS_END \}", body, re.S)
    if not evo:
        continue
    raw = re.findall(r"\{(EVO_\w+),\s*([^,]+),\s*SPECIES_(\w+)(?:,\s*\(\(const struct EvolutionParam\[\]\) \{(.*?)\{CONDITIONS_END\} \}\))?\}",
                     evo.group(1))
    out = []
    targets_non_trade = {to for m, p, to, c in raw if m != "EVO_TRADE"}
    for method, param, to, cond in raw:
        param = param.strip()
        conds = dict((k, (v or "").strip()) for k, v in re.findall(r"\{(IF_\w+)(?:,\s*([^}]*))?\}", cond or ""))
        if "IF_REGION" in conds:
            out.append({"method": "SPECIAL", "param": "REGION_" + conds["IF_REGION"].replace("REGION_", ""), "to": to})
            continue
        t = TIME.get(conds.get("IF_TIME", ""), "")
        if conds.get("IF_NOT_TIME") == "TIME_NIGHT":
            t = "DAY"
        tsuf = f"_{t}" if t else ""
        if method == "EVO_TRADE":
            if to not in targets_non_trade:
                out.append({"method": "SPECIAL", "param": "TRADE", "to": to})
            continue
        if method == "EVO_ITEM":
            e = {"method": "ITEM", "param": param.replace("ITEM_", ""), "to": to}
            if "IF_GENDER" in conds:
                e["cond"] = "female" if "FEMALE" in conds["IF_GENDER"] else "male"
            if t:
                e["cond"] = t.lower()
            out.append(e)
            continue
        if method == "EVO_SPLIT_FROM_EVO":
            out.append({"method": "LEVEL_SHEDINJA", "param": "20", "to": to})
            continue
        if method != "EVO_LEVEL":
            out.append({"method": "SPECIAL", "param": method.replace("EVO_", ""), "to": to})
            continue
        lvl = int(param) if param.isdigit() else 0
        if "IF_HOLD_ITEM" in conds:
            out.append({"method": "ITEM_HOLD" + tsuf, "param": conds["IF_HOLD_ITEM"].replace("ITEM_", ""), "to": to})
        elif "IF_MIN_FRIENDSHIP" in conds:
            out.append({"method": "FRIENDSHIP" + tsuf, "param": "0", "to": to})
        elif "IF_KNOWS_MOVE" in conds:
            mv = conds["IF_KNOWS_MOVE"].replace("MOVE_", "")
            ll = learn.get(ls.group(1) if ls else "", {}).get(mv)
            out.append({"method": "MOVE", "param": mv, "to": to, "learnLevel": ll or lvl or None})
        elif "IF_IN_MAPSEC" in conds or "IF_IN_MAP" in conds:
            out.append({"method": "LEVEL_LOCATION", "param": conds.get("IF_IN_MAPSEC") or conds.get("IF_IN_MAP"), "to": to})
        elif "IF_MIN_BEAUTY" in conds:
            out.append({"method": "BEAUTY", "param": conds["IF_MIN_BEAUTY"], "to": to})
        elif lvl:
            m = "LEVEL" + tsuf
            if "IF_GENDER" in conds:
                m = "LEVEL_FEMALE" if "FEMALE" in conds["IF_GENDER"] else "LEVEL_MALE"
            for k, v in (("IF_ATK_GT_DEF", "LEVEL_ATK_GT_DEF"), ("IF_ATK_LT_DEF", "LEVEL_ATK_LT_DEF"),
                         ("IF_ATK_EQ_DEF", "LEVEL_ATK_EQ_DEF")):
                if k in conds:
                    m = v
            if any(k.startswith("IF_PID") for k in conds):
                m = "LEVEL_SILCOON"
            other = [k for k in conds if k not in ("IF_TIME", "IF_NOT_TIME", "IF_GENDER", "IF_NOT_REGION")
                     and not k.startswith("IF_PID") and not k.startswith("IF_ATK")]
            if other:
                out.append({"method": "SPECIAL", "param": other[0].replace("IF_", ""), "to": to})
            else:
                out.append({"method": m, "param": str(lvl), "to": to})
        else:
            out.append({"method": "SPECIAL", "param": ",".join(conds) or "LEVEL", "to": to})
    if out:
        evolutions[sid] = out

json.dump({"evolutions": evolutions, "names": names, "info": info},
          open(f"{OUT}/species.json", "w"), indent=1)

# ---------------------------------------------------------- obtainable dex
# Heart & Soul's own list of every species obtainable in the game.
pk = open(f"{SRC}/src/pokemon.c").read()
obtainable = [n for n in re.findall(r"OBTAINABLE_TO_NATIONAL\((\w+)\)", pk) if n != "name"]
json.dump(obtainable, open(f"{OUT}/obtainable.json", "w"), indent=0)

# ---------------------------------------------------------- boss levels
parties = open(f"{SRC}/src/data/trainers_hns.party").read()
parts = re.split(r"^=== (TRAINER_\w+) ===\n", parties, flags=re.M)
levels = {}
for i in range(1, len(parts), 2):
    lv = [int(x) for x in re.findall(r"^Level: (\d+)", parts[i + 1], re.M)]
    if lv:
        levels[parts[i].replace("TRAINER_", "")] = max(lv)
json.dump(levels, open(f"{OUT}/trainer_max_levels.json", "w"), indent=1)

print(f"maps: {len(tables)}  encounter rows: {len(final)}  species: {len(info)}  evo sources: {len(evolutions)}  obtainable: {len(obtainable)}")
