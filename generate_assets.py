#!/usr/bin/env python3
"""Generate deterministic ECLIPSE block/item assets and Forge 1.20.1 worldgen JSON."""
import json, random, hashlib, math, struct, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RES=ROOT/'src/main/resources'
AS=RES/'assets/eclipse'
DATA=RES/'data/eclipse'
SPEC=[
"dusk_ore:sd:0","root_copper:s:0","ash_salt:sd:0","moon_slate:sd:0",
"star_sandstone:s:0","pale_quartz:sd:0","mist_quartz:s:1","deep_bronze:sd:1",
"night_opal:sd:1","sun_amber:s:1","blood_jasper:sd:1","aetherite:sd:2",
"gravium:sd:2","pyroclast:n:2","tide_pearl:sd:2","dream_spar:sd:2",
"shadowsteel:sd:3","aurora_silver:s:3","soul_crystal:n:3","time_spar:sd:3",
"skyglass:e:3","kinglight:x:4","void_heart:x:4","prime_blood:x:4",
"starfall_ore:x:4","eclipsium:x:5","firstlight:x:5","frost_iron:sd:0",
"ember_shale:sd:0","glow_mica:sd:0","thorn_malachite:sd:1","thunder_spar:s:1",
"hollow_amber:sd:1","frost_vein:sd:1","echo_crystal:sd:2","stormite:sd:2",
"umbral_salt:n:2","reef_silver:sd:2","astral_cobalt:e:3","oathstone:sd:3",
"rift_onyx:n:3","dawnheart:x:4"
]
CASES=["weathered_case","arcane_case","abyss_case","royal_case","eclipse_case"]
GEAR=["dusk_saber","rootbreaker_axe","mist_bow","aetherite_pickaxe","shadowsteel_blade","aurora_plate",
      "void_reaper","starfall_bow","kinglight_blade","sunbound_helm","eclipsium_greatsword","firstlight_crown"]
def emit(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def png(p,pixels):
    # 16x16 RGB or RGBA true-color PNG without third-party libraries.
    p.parent.mkdir(parents=True,exist_ok=True)
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    rgba=len(pixels[0][0])==4
    rows=b''.join(b'\0'+b''.join(bytes(pixel) for pixel in row) for row in pixels)
    body=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',16,16,8,6 if rgba else 2,0,0,0))+chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b'')
    p.write_bytes(body)
def clamp(x):return max(0,min(255,int(x)))
def palette(name):
    h=hashlib.sha256(name.encode()).digest()
    return (80+h[0]%154,70+h[1]%165,70+h[2]%165)
def oretex(name,kind):
    r=random.Random(name+'/'+kind)
    base={"stone":(105,108,114),"deepslate":(54,59,68),"netherrack":(112,52,55),
          "end_stone":(199,205,163),"special":(62,56,73)}[kind]
    gem=palette(name)
    pixels=[[] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            v=r.randint(-18,18)-8*(x%5==0)
            pixels[y].append(tuple(clamp(c+v) for c in base))
    for group in range(8):
        x=r.randint(1,13);y=r.randint(1,13)
        for j in range(r.randint(2,7)):
            u=max(0,min(15,x+(j//3)*(1 if group%2 else -1)))
            v=max(0,min(15,y+(j//2)*(1 if group%3 else -1)))
            d=r.choice([.58,.85,1,1.16])
            pixels[v][u]=tuple(clamp(c*d) for c in gem)
    return pixels
def icon(name):
    r=random.Random(name);gem=palette(name)
    pixels=[[(0,0,0,0) for x in range(16)] for y in range(16)]
    for y in range(2,14):
        for x in range(2,14):
            if abs(x-8)+abs(y-8)>10:continue
            shine=1.3 if y<7 and x<8 else .7 if y>10 else 1
            pixels[y][x]=tuple(clamp(c*shine) for c in gem)+(255,)
    return pixels
LANG_DE={
 "dusk_ore":"Dämmererz","root_copper":"Wurzelkupfer","ash_salt":"Aschensalz",
 "moon_slate":"Mondschiefer","star_sandstone":"Sternensandstein","pale_quartz":"Bleichquarz",
 "mist_quartz":"Nebelquarz","deep_bronze":"Tiefenbronze","night_opal":"Nachtopal",
 "sun_amber":"Sonnenbernstein","blood_jasper":"Blutjaspis","aetherite":"Ätherit",
 "gravium":"Gravium","pyroclast":"Pyroklast","tide_pearl":"Gezeitenperle",
 "dream_spar":"Traumspat","shadowsteel":"Schattenstahl","aurora_silver":"Aurorasilber",
 "soul_crystal":"Seelenkristall","time_spar":"Zeitspat","skyglass":"Himmelsglas",
 "kinglight":"Königslicht","void_heart":"Leerenherz","prime_blood":"Urblut",
 "starfall_ore":"Sternenfallerz","eclipsium":"Eklipsium","firstlight":"Erstlicht",
 "frost_iron":"Frosteisen","ember_shale":"Glutschiefer","glow_mica":"Leuchtglimmer",
 "thorn_malachite":"Dornenmalachit","thunder_spar":"Donnerspat",
 "hollow_amber":"Hohlbernstein","frost_vein":"Reifader","echo_crystal":"Echokristall",
 "stormite":"Sturmit","umbral_salt":"Umbrosalz","reef_silver":"Riffsilber",
 "astral_cobalt":"Astralkobalt","oathstone":"Eidstein","rift_onyx":"Rissonyx",
 "dawnheart":"Morgenherz"
}
langs={"de_de":{},"en_us":{}}
for name,variant,tier_s in (s.split(':') for s in SPEC):
    tier=int(tier_s);raw=name+("_shard" if tier>=4 and name!="starfall_ore" else "_raw")
    variants=[name,name+"_deepslate"] if variant=="sd" else [name]
    for b in variants:
        kind="deepslate" if b.endswith("_deepslate") else {"s":"stone","sd":"stone","n":"netherrack","e":"end_stone","x":"special"}[variant]
        png(AS/'textures/block'/f'{b}.png',oretex(name,kind))
        emit(AS/'blockstates'/f'{b}.json',{"variants":{"":{"model":f"eclipse:block/{b}"}}})
        emit(AS/'models/block'/f'{b}.json',{"parent":"minecraft:block/cube_all","textures":{"all":f"eclipse:block/{b}"}})
        emit(AS/'models/item'/f'{b}.json',{"parent":f"eclipse:block/{b}"})
        lang=LANG_DE[name]
        langs["de_de"][f"block.eclipse.{b}"]=("Tiefenschiefer-"+lang if b.endswith("_deepslate") else lang+"-Erz")
        langs["en_us"][f"block.eclipse.{b}"]=b.replace('_',' ').title()
        loot={"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:alternatives","children":[
            {"type":"minecraft:item","name":"eclipse:"+b,"conditions":[{"condition":"minecraft:match_tool","predicate":{"enchantments":[{"enchantment":"minecraft:silk_touch","levels":{"min":1}}]}}]},
            {"type":"minecraft:item","name":"eclipse:"+raw,"functions":[{"function":"minecraft:apply_bonus","enchantment":"minecraft:fortune","formula":"minecraft:ore_drops"}]}
        ]}]}]}
        emit(DATA/'loot_tables/blocks'/f'{b}.json',loot)
    png(AS/'textures/item'/f'{raw}.png',icon(name))
    emit(AS/'models/item'/f'{raw}.json',{"parent":"minecraft:item/generated","textures":{"layer0":"eclipse:item/"+raw}})
    langs["de_de"]["item.eclipse."+raw]=("Fragment: " if tier>=4 else "Rohes ")+LANG_DE[name]
    langs["en_us"]["item.eclipse."+raw]="Raw "+name.replace('_',' ').title()
    if variant=="x":continue # quest or structure-only, not a random natural drop
    dimension='end' if variant=='e' else 'nether' if variant=='n' else 'overworld'
    target={"e":"end_stone","n":"netherrack"}.get(variant)
    if target:
        targets=[{"target":{"predicate_type":"minecraft:block_match","block":"minecraft:"+target},"state":{"Name":"eclipse:"+name}}]
    else:
        targets=[]
        for b in variants:
            tg="deepslate_ore_replaceables" if b.endswith("_deepslate") else "stone_ore_replaceables"
            targets.append({"target":{"predicate_type":"minecraft:tag_match","tag":"minecraft:"+tg},"state":{"Name":"eclipse:"+b}})
    count=[3,2,1,1][min(tier,3)]
    size=[7,5,4,3][min(tier,3)]
    low=[-40,-55,-59,-60][min(tier,3)]
    high=[125,85,32,-10][min(tier,3)]
    if dimension=='nether':low,high=16,105
    if dimension=='end':low,high=40,110
    emit(DATA/'worldgen/configured_feature'/f'{name}.json',{"type":"minecraft:ore","config":{"size":size,"discard_chance_on_air_exposure":0.0,"targets":targets}})
    emit(DATA/'worldgen/placed_feature'/f'{name}.json',{"feature":"eclipse:"+name,"placement":[{"type":"minecraft:rarity_filter","chance":[1,4,9,24][min(tier,3)]} if tier else {"type":"minecraft:count","count":count},{"type":"minecraft:in_square"},{"type":"minecraft:height_range","height":{"type":"minecraft:uniform","min_inclusive":{"absolute":low},"max_inclusive":{"absolute":high}}},{"type":"minecraft:biome"}]})
    # tags keep ores in the intended dimension
    if dimension=="nether": biome=["nether_wastes","crimson_forest","warped_forest","soul_sand_valley","basalt_deltas"]
    elif dimension=="end": biome=["end_highlands","end_midlands"]
    else: biome=["plains","forest","taiga","jungle","desert","badlands","savanna","snowy_plains","mountains","dripstone_caves","lush_caves","deep_dark"]
    biome=[x for x in biome if x!="mountains"]
    emit(DATA/'tags/worldgen/biome'/f'has_{name}.json',{"replace":False,"values":["minecraft:"+x for x in biome]})
    emit(DATA/'forge/biome_modifier'/f'add_{name}.json',{"type":"forge:add_features","biomes":"#eclipse:has_"+name,"features":"eclipse:"+name,"step":"underground_ores"})
for case in CASES:
    png(AS/'textures/item'/f'{case}.png',icon(case))
    emit(AS/'models/item'/f'{case}.json',{"parent":"minecraft:item/generated","textures":{"layer0":"eclipse:item/"+case}})
    langs["de_de"]["item.eclipse."+case]=case.replace('_case','').title()+"-Case"
    langs["en_us"]["item.eclipse."+case]=case.replace('_',' ').title()
for gear in GEAR:
    png(AS/'textures/item'/f'{gear}.png',icon(gear))
    emit(AS/'models/item'/f'{gear}.json',{"parent":"minecraft:item/generated","textures":{"layer0":"eclipse:item/"+gear}})
    for lang in langs:langs[lang]["item.eclipse."+gear]=gear.replace('_',' ').title()

for sound_id, de, en in [
    ("case_open", "ECLIPSE-Kiste öffnet sich", "ECLIPSE case opens"),
    ("reel_tick", "ECLIPSE-Roulette dreht sich", "ECLIPSE roulette ticks"),
    ("reel_slow", "ECLIPSE-Roulette bremst ab", "ECLIPSE roulette slows down"),
    ("reward", "ECLIPSE-Belohnung erhalten", "ECLIPSE reward received"),
    ("legendary_reward", "Legendärer ECLIPSE-Gewinn!", "Legendary ECLIPSE reward!"),
    ("mythic_reward", "Mythischer ECLIPSE-Gewinn!", "Mythic ECLIPSE reward!"),
]:
    langs["de_de"]["subtitles.eclipse." + sound_id] = de
    langs["en_us"]["subtitles.eclipse." + sound_id] = en

for lang,data in langs.items():emit(AS/'lang'/f'{lang}.json',data)
blocks=[name+("_deepslate" if v=="sd" else "") for entry in SPEC for name,v,t in [entry.split(':')]]
blocks +=[entry.split(':')[0] for entry in SPEC]
emit(RES/'data/minecraft/tags/blocks/mineable/pickaxe.json',{"replace":False,"values":sorted(set("eclipse:"+x for x in blocks))})
for tier,tag in [(0,"needs_stone_tool"),(1,"needs_iron_tool"),(2,"needs_diamond_tool")]:
    selected=[e.split(':')[0]+s for e in SPEC if (int(e.split(':')[2])==tier if tier<2 else int(e.split(':')[2])>=2) for s in (["","_deepslate"] if e.split(':')[1]=="sd" else [""])]
    emit(RES/'data/minecraft/tags/blocks'/f'{tag}.json',{"replace":False,"values":["eclipse:"+x for x in selected]})
emit(RES/'data/eclipse/tags/entity_types/case_bosses.json',{"replace":False,"values":["minecraft:ender_dragon","minecraft:wither"]})
emit(RES/'data/eclipse/tags/entity_types/case_minibosses.json',{"replace":False,"values":["minecraft:elder_guardian","minecraft:warden"]})
emit(RES/'pack.mcmeta',{"pack":{"pack_format":15,"description":"ECLIPSE Ore & Case resources"}})
print("Generated",len(SPEC),"ore families with models, textures, loot and worldgen")
