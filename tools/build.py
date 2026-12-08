#!/usr/bin/env python3
"""Merge extracted + hand-written data and inline it into dist/index.html.

Usage: python3 tools/build.py
"""
import json
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")
D = lambda *p: os.path.join(ROOT, *p)

enc = json.load(open(D("data", "raw", "encounters.json")))
spc = json.load(open(D("data", "raw", "species.json")))
prog = json.load(open(D("data", "progression.json")))
special = json.load(open(D("data", "specials.json")))

# ------------------------------------------------------------ names
NAME_FIX = {
    "MR_MIME": "Mr. Mime", "MIME_JR": "Mime Jr.", "FARFETCHD": "Farfetch'd", "HO_OH": "Ho-Oh",
    "PORYGON_Z": "Porygon-Z", "PORYGON2": "Porygon2", "NIDORAN_F": "Nidoran♀", "NIDORAN_M": "Nidoran♂",
    "URSALUNA_BLOODMOON": "Ursaluna (Bloodmoon)", "WOOPER_PALDEAN": "Wooper (Paldean)",
    "TAPU_KOKO": "Tapu Koko", "TAPU_LELE": "Tapu Lele", "TAPU_BULU": "Tapu Bulu", "TAPU_FINI": "Tapu Fini",
}


def nice_species(sid):
    if sid in NAME_FIX:
        return NAME_FIX[sid]
    m = re.match(r"(\w+)_ALOLAN$", sid)
    if m:
        return nice_species(m.group(1)) + " (Alolan)"
    raw = spc["names"].get(sid, sid.replace("_", " "))
    return " ".join(w.capitalize() for w in raw.split(" "))


LOC_FIX = {
    "MAHOGANYTOWN": "Mahogany Town", "NATIONAL_PARK_NORMAL": "National Park",
    "NATIONAL_PARK_BUG_CONTEST": "National Park (Bug Contest: Tue/Thu/Sat)",
    "RUINS_OF_ALPH_B1F": "Ruins of Alph (chambers)", "RUINS_OF_ALPH_OUTSIDE": "Ruins of Alph",
    "SAFARI_ZONE_GATE": "Safari Zone Gate", "DIGLETTS_CAVE_TUNNEL": "Diglett's Cave",
    "DRAGONS_DEN_CAVERN": "Dragon's Den", "WHIRL_ISLANDS_B1F_INNER": "Whirl Islands B1F (inner)",
    "MT_MOON_CAVE": "Mt. Moon", "TOHJO_FALLS_CAVERN": "Tohjo Falls",
    "OLIVINE_CITY_PORT_OUTSIDE": "Olivine Port", "VERMILION_CITY_PORT_OUTSIDE": "Vermilion Port",
    "ROCKET_HIDEOUT_B1F": "Rocket Hideout B1F", "VICTORY_ROAD_KANTO_1F": "Victory Road 1F",
    "VICTORY_ROAD_KANTO_B1F": "Victory Road B1F", "VICTORY_ROAD_KANTO_B2F": "Victory Road B2F",
}


def nice_loc(mid):
    if mid in LOC_FIX:
        return LOC_FIX[mid]
    m = re.match(r"ROUTE(\d+)$", mid)
    if m:
        return f"Route {m.group(1)}"
    m = re.match(r"FUCHSIA_CITY_SAFARI_ZONE_(\w+)$", mid)
    if m:
        return f"Kanto Safari Zone ({m.group(1).title()})"
    m = re.match(r"SAFARI_ZONE_(\w+)$", mid)
    if m:
        return f"Johto Safari Zone ({m.group(1).replace('_', ' ').title()})"
    words = []
    for w in mid.split("_"):
        if re.match(r"^B?\d+F$", w):
            words.append(w)
        elif w == "MT":
            words.append("Mt.")
        elif w == "OF":
            words.append("of")
        else:
            words.append(w.capitalize())
    return " ".join(words)


# ------------------------------------------------------------ stages
map_stage = {m: int(s) for s, ms in prog["stages"].items() for m in ms}

# ------------------------------------------------------------ sources
sources = []
for r in enc["encounters"]:
    sources.append({
        "sp": r["species"], "k": "wild", "loc": nice_loc(r["map"]), "m": r["method"],
        "t": r["time"], "lv": f"{r['min']}" if r["min"] == r["max"] else f"{r['min']}-{r['max']}",
        "r": r["rate"], "st": map_stage[r["map"]],
        "v": prog["verify"].get(r["map"]),
    })
for s in special["sources"]:
    src = {"sp": s["species"], "k": s["kind"], "loc": s["location"], "st": s["stage"]}
    for key, short in (("level", "lv"), ("note", "n"), ("gives", "g"), ("choice", "c")):
        if key in s:
            src[short] = s[key]
    if s.get("verify"):
        src["v"] = "Access timing is an estimate."
    sources.append(src)

# ------------------------------------------------------------ species universe
evos_raw = spc["evolutions"]


def norm_evo(e):
    m, p = e["method"], e["param"]
    if m == "MOVE":
        return {"to": e["to"], "ty": "level", "lv": e.get("learnLevel") or 1,
                "c": f"knows {p.replace('_', ' ').title()}"}
    if m.startswith("LEVEL") and m != "LEVEL_LOCATION":
        cond = {
            "LEVEL_NIGHT": "at night", "LEVEL_DAY": "during the day",
            "LEVEL_ATK_GT_DEF": "Atk > Def", "LEVEL_ATK_LT_DEF": "Atk < Def", "LEVEL_ATK_EQ_DEF": "Atk = Def",
            "LEVEL_SILCOON": "random", "LEVEL_CASCOON": "random", "LEVEL_NINJASK": "",
            "LEVEL_SHEDINJA": "free party slot + Poké Ball", "LEVEL_FEMALE_MORNING": "female, day",
            "LEVEL_MALE_MORNING": "male, day", "LEVEL_FEMALE": "female", "LEVEL_MALE": "male",
        }.get(m, "")
        return {"to": e["to"], "ty": "level", "lv": int(p), "c": cond}
    if m in ("ITEM", "ITEM_HOLD", "ITEM_HOLD_DAY", "ITEM_HOLD_NIGHT"):
        cond = {"ITEM": "use", "ITEM_HOLD": "hold + level up",
                "ITEM_HOLD_DAY": "hold + level up (day)", "ITEM_HOLD_NIGHT": "hold + level up (night)"}[m]
        return {"to": e["to"], "ty": "item", "it": p, "c": cond}
    if m.startswith("FRIENDSHIP"):
        cond = {"FRIENDSHIP": "", "FRIENDSHIP_DAY": "day", "FRIENDSHIP_NIGHT": "night"}[m]
        return {"to": e["to"], "ty": "friend", "c": cond}
    if m == "LEVEL_LOCATION":
        return {"to": e["to"], "ty": "loc", "where": p}
    if m == "BEAUTY":
        return {"to": e["to"], "ty": "special", "c": f"Beauty {p}"}
    return {"to": e["to"], "ty": "special", "c": m.title()}


universe = {s["sp"] for s in sources}
changed = True
while changed:
    changed = False
    for frm, lst in evos_raw.items():
        if frm in universe:
            for e in lst:
                if e["to"] not in universe:
                    universe.add(e["to"])
                    changed = True
# pre-evolutions of anything in the universe can be bred (babies etc.)
pre = {}
for frm, lst in evos_raw.items():
    for e in lst:
        pre.setdefault(e["to"], []).append(frm)
changed = True
while changed:
    changed = False
    for sp in list(universe):
        for p in pre.get(sp, []):
            if p not in universe:
                universe.add(p)
                changed = True

# families (union-find over evolution links)
parent = {s: s for s in universe}


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for frm, lst in evos_raw.items():
    for e in lst:
        if frm in universe and e["to"] in universe:
            parent[find(frm)] = find(e["to"])

species = {}
for sid in sorted(universe):
    info = spc["info"].get(sid, {})
    species[sid] = {
        "n": nice_species(sid),
        "ty": [t.title() for t in info.get("types", [])],
        "g": (info.get("gender") or "").replace("MON_", "").replace("PERCENT_FEMALE", "F"),
        "eg": info.get("eggGroups", []),
        "ev": [norm_evo(e) for e in evos_raw.get(sid, []) if e["to"] in universe],
        "pre": [p for p in pre.get(sid, []) if p in universe],
        "fam": find(sid),
    }
# national-dex-ish ordering: order of first appearance in species_names.h
order = {sid: i for i, sid in enumerate(spc["names"].keys())}
for sid in species:
    species[sid]["o"] = order.get(sid, 9000)

# Wild Pokémon holding evolution items. Engine roll: 45 % nothing, 45 % common,
# 10 % rare; same item in both slots = 100 %.
holders = {}
for sid, info in spc["info"].items():
    c, r = info.get("itemCommon"), info.get("itemRare")
    if c and c == r and c != "NONE":
        rates = {c: 100}
    else:
        rates = {}
        if c and c != "NONE":
            rates[c] = rates.get(c, 0) + 45
        if r and r != "NONE":
            rates[r] = rates.get(r, 0) + 10
    for item, rate in rates.items():
        if item in prog["items"] and rate >= 1:
            holders.setdefault(item, []).append({"sp": sid, "r": rate})

bundle = {
    "holders": holders,
    "species": species,
    "sources": sources,
    "methods": prog["methods"],
    "items": prog["items"],
    "evoLocations": prog["evoLocations"],
    "dayCare": prog["dayCareStage"],
    "incense": special["breeding"]["incense"],
    "built": "Tracker v0.2.0 · Heart & Soul 2.0.6 · encounters from source v1.2.1 (unchanged in 2.0), gifts/trades from pokemonheartsoul.com",
}

tpl = open(D("src", "index.template.html"), encoding="utf-8").read()
html = tpl.replace("/*__DATA__*/null", json.dumps(bundle, ensure_ascii=False, separators=(",", ":")))
os.makedirs(D("dist"), exist_ok=True)
open(D("dist", "index.html"), "w", encoding="utf-8").write(html)
print(f"species: {len(species)}  sources: {len(sources)}  html: {len(html)//1024} KB")
