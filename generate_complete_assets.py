#!/usr/bin/env python3
"""ECLIPSE Ores full deterministic Forge 1.20.1 resource generator.

42 material families, 65 ore blocks, 420 real gear models & recipes, individual
inventory sprites, material metals, armor layers, placed features, loot and tags.
Every asset is reproducible and checked in CI, without Pillow or mod libraries.
"""
from __future__ import annotations
import colorsys
import hashlib
import json
import math
import random
import struct
import zlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
RES=ROOT/'src/main/resources'
NS='eclipse_ores'
AS=RES/'assets'/NS
DATA=RES/'data'/NS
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
"rift_onyx:n:3","dawnheart:x:4",
]
DE={
"dusk_ore":"Dämmererz","root_copper":"Wurzelkupfer","ash_salt":"Aschensalz",
"moon_slate":"Mondschiefer","star_sandstone":"Sternensandstein",
"pale_quartz":"Bleichquarz","mist_quartz":"Nebelquarz",
"deep_bronze":"Tiefenbronze","night_opal":"Nachtopal",
"sun_amber":"Sonnenbernstein","blood_jasper":"Blutjaspis",
"aetherite":"Ätherit","gravium":"Gravium","pyroclast":"Pyroklast",
"tide_pearl":"Gezeitenperle","dream_spar":"Traumspat",
"shadowsteel":"Schattenstahl","aurora_silver":"Aurorasilber",
"soul_crystal":"Seelenkristall","time_spar":"Zeitspat",
"skyglass":"Himmelsglas","kinglight":"Königslicht",
"void_heart":"Leerenherz","prime_blood":"Urblut",
"starfall_ore":"Sternenfallerz","eclipsium":"Eklipsium",
"firstlight":"Erstlicht","frost_iron":"Frosteisen",
"ember_shale":"Glutschiefer","glow_mica":"Leuchtglimmer",
"thorn_malachite":"Dornenmalachit","thunder_spar":"Donnerspat",
"hollow_amber":"Hohlbernstein","frost_vein":"Reifader",
"echo_crystal":"Echokristall","stormite":"Sturmit",
"umbral_salt":"Umbrosalz","reef_silver":"Riffsilber",
"astral_cobalt":"Astralkobalt","oathstone":"Eidstein",
"rift_onyx":"Rissonyx","dawnheart":"Morgenherz",
}
KINDS=['sword','pickaxe','axe','shovel','hoe','helmet','chestplate','leggings','boots','hammer']
NAMES_DE=['Schwert','Spitzhacke','Axt','Schaufel','Hacke','Helm','Brustplatte','Beinschutz','Stiefel','Kriegshammer']
NAMES_EN=['Sword','Pickaxe','Axe','Shovel','Hoe','Helmet','Chestplate','Leggings','Boots','Warhammer']
CASE_NAMES=['weathered_case','arcane_case','abyss_case','royal_case','eclipse_case']
CASE_DE=['Verwitterte Case','Arkane Case','Abgrund-Case','Königliche Case','Eklipsen-Case']
SOUND_DE={
 'case_open':'ECLIPSE-Kiste öffnet sich','reel_tick':'Roulette klickt',
 'reel_slow':'Roulette bremst ab','reward':'Belohnung erhalten',
 'legendary_reward':'Legendäre Belohnung erhalten',
 'mythic_reward':'Mythische Belohnung erhalten'
}
SOUND_EN={
 'case_open':'ECLIPSE case opens','reel_tick':'Roulette clicks',
 'reel_slow':'Roulette slows','reward':'Reward received',
 'legendary_reward':'Legendary reward','mythic_reward':'Mythic reward'
}
LANG={'de_de':{'itemGroup.eclipse_ores':'ECLIPSE Ores & Cases'},'en_us':{'itemGroup.eclipse_ores':'ECLIPSE Ores & Cases'}}
COUNT={'ores':0,'items':0,'armor':0,'recipes':0,'worldgen':0,'loot':0}

def emit(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def png(path,pixels):
    height=len(pixels);width=len(pixels[0])
    path.parent.mkdir(parents=True,exist_ok=True)
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    buf=b''.join(b'\0'+b''.join(bytes(px) for px in row) for row in pixels)
    rgba=len(pixels[0][0])==4
    body=(b'\x89PNG\r\n\x1a\n'
          +chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,6 if rgba else 2,0,0,0))
          +chunk(b'IDAT',zlib.compress(buf,9))+chunk(b'IEND',b''))
    path.write_bytes(body)

def clamp(x):return max(0,min(255,round(x)))
def seed(name):
    return int.from_bytes(hashlib.sha256(name.encode('utf-8')).digest()[:8],'big')
def palette(name):
    digest=hashlib.sha256(name.encode('utf-8')).digest()
    hue=digest[0]/255
    saturation=.48+digest[1]/255*.39
    light=.65+digest[2]/255*.19
    rgb=colorsys.hsv_to_rgb(hue,saturation,light)
    return tuple(clamp(c*255) for c in rgb)
def shade(rgb,factor):
    return tuple(clamp(c*factor) for c in rgb)
def rgba(rgb,alpha=255):return (*rgb,alpha)
TRANSPARENT=(0,0,0,0)
def sheet(w,h,transparent=True):
    blank=TRANSPARENT if transparent else (0,0,0)
    return [[blank for _ in range(w)] for _ in range(h)]
def put(s,x,y,c):
    if 0<=y<len(s) and 0<=x<len(s[y]):s[y][x]=c
def rect(s,x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):put(s,x,y,c)
def line(s,x0,y0,x1,y1,c,width=1):
    dx=abs(x1-x0);dy=-abs(y1-y0)
    sx=1 if x0<x1 else -1;sy=1 if y0<y1 else -1
    err=dx+dy
    while True:
        for ox in range(-(width//2),width-width//2):
            for oy in range(-(width//2),width-width//2):put(s,x0+ox,y0+oy,c)
        if x0==x1 and y0==y1:break
        double=2*err
        if double>=dy:err+=dy;x0+=sx
        if double<=dx:err+=dx;y0+=sy
def glint(s,x,y,col):
    for dx,dy in ((0,0),(1,0),(0,1)):put(s,x+dx,y+dy,rgba(shade(col,1.32)))

def rock(name,host,rarity):
    kind='deepslate' if host=='deepslate' else host
    bases={'stone':(103,107,112),'deepslate':(57,61,73),
           'netherrack':(113,52,59),'end_stone':(190,197,159),'ancient':(69,60,78)}
    base=bases[kind]
    gem=palette(name)
    rng=random.Random(seed('rock/'+name+'/'+kind))
    canvas=sheet(16,16,False)
    for y in range(16):
        for x in range(16):
            v=rng.randint(-20,18) - ((x+y)%7==0)*12
            if y%6==2:v-=6
            put(canvas,x,y,shade(base,1+v/145))
    # Small linked veins and bright inclusions make the 42 ore textures distinguishable.
    for k in range(7+rarity):
        x=rng.randint(1,14);y=rng.randint(1,14)
        for i in range(rng.randint(3,8)):
            px=max(0,min(15,x+(i//2)*(1 if k%2 else -1)))
            py=max(0,min(15,y+(i//3)*(1 if k%3 else -1)))
            put(canvas,px,py,shade(gem,rng.choice([.58,.74,1,1.22])))
            if i==1 and rarity>=3 and px<15:put(canvas,px+1,py,shade(gem,1.30))
    return canvas

def chunk_sprite(name,form):
    p=palette(name);rng=random.Random(seed(name+'/'+form))
    ink=(22,25,37)
    canvas=sheet(16,16)
    if form=='raw':
        stones=[(4,10),(2,8),(5,5),(9,3),(13,6),(13,10),(9,13),(5,13)]
        for y in range(3,14):
            for x in range(2,14):
                # irregular gemstone-like silhouette
                inside=(abs(x-8)*1.04+abs(y-8)*.92<6.8+(rng.random()-.5)*1.5)
                if inside:
                    color=shade(p,.55 if x+y>17 else 1.05 if x<6 else .83)
                    put(canvas,x,y,rgba(color))
        for x,y in stones:put(canvas,x,y,rgba(shade(p,.43)))
        glint(canvas,5,5,p)
    else:
        # distinctive ingot: slanted silhouette, bright beveled top, dark underside
        outer=shade(p,.41);mid=shade(p,.79);light=shade(p,1.25)
        for y in range(5,13):
            for x in range(2,14):
                xmin=4 if y<8 else 2
                xmax=11 if y<8 else 13
                if xmin<=x<=xmax:
                    f=.58 if y>=10 else 1.0 if y<=7 else .80
                    if y==12:f=.46
                    put(canvas,x,y,rgba(shade(p,f)))
        line(canvas,4,5,11,5,rgba(light))
        line(canvas,4,5,2,8,rgba(light))
        line(canvas,11,5,13,8,rgba(outer))
        line(canvas,2,8,13,8,rgba(mid))
        for i in range(3):
            x=5+i*2
            rune=((seed(name)>>i)&1)
            put(canvas,x,9+(i%2 if rune else 0),rgba(shade(p,1.30 if form=='refined' else .48)))
        if form=='refined':
            glint(canvas,5,7,p);glint(canvas,10,9,p)
    return canvas

def tool_sprite(name,kind,idx):
    p=palette(name);bright=shade(p,1.40);dark=shade(p,.45);mid=shade(p,.84)
    haft=(96,69,50) if idx%2 else (85,78,94)
    s=sheet(16,16)
    def add_line(x0,y0,x1,y1,c,w=1):line(s,x0,y0,x1,y1,rgba(c),w)
    if kind=='sword':
        add_line(3,13,12,4,dark,3)
        add_line(4,12,11,5,mid,2)
        add_line(5,11,12,4,bright)
        add_line(2,10,6,14,dark,2)
        add_line(2,10,6,14,mid)
        add_line(2,14,4,12,haft,2)
        glint(s,11,4,p)
    elif kind in ('pickaxe','hoe'):
        add_line(7,14,9,3,dark,3)
        add_line(8,13,9,3,haft)
        add_line(3,4,13,3,dark,3)
        add_line(3,3,13,2,mid,2)
        add_line(3,3,13 if kind=='pickaxe' else 9,2,bright)
        if kind=='pickaxe':
            add_line(3,4,2,6,mid);add_line(13,4,14,7,mid)
        else:add_line(4,5,4,8,bright)
        glint(s,11,3,p)
    elif kind=='axe':
        add_line(5,14,9,3,haft,2)
        for y in range(2,9):
            for x in range(3,10):
                if x+y>=7 and x-y<7 and (x<7 or 3<=y<=6):
                    put(s,x,y,rgba(bright if x<5 else mid))
        line(s,3,4,3,7,rgba(dark));add_line(8,3,9,7,dark)
    elif kind=='shovel':
        add_line(7,14,8,7,haft,2)
        for y in range(2,9):
            for x in range(5,12):
                if abs(x-8)<(4 if y in range(4,7) else 3 if y<4 else 2):
                    put(s,x,y,rgba(mid if x>=8 else bright))
        add_line(6,3,10,3,dark)
    elif kind=='hammer':
        add_line(6,14,9,3,haft,3)
        rect(s,2,3,13,7,rgba(dark))
        rect(s,3,3,12,6,rgba(mid))
        rect(s,3,3,12,3,rgba(bright))
        for x in range(4,12,3):
            put(s,x,5,rgba(shade(p,1.35)))
        glint(s,5,3,p)
    else:
        ink=rgba(dark);metal=rgba(mid);trim=rgba(bright)
        if kind=='helmet':
            for y in range(3,11):
                for x in range(3,13):
                    if (y>=6 or abs(x-8)<(y-1)):
                        put(s,x,y,metal if x>4 else trim)
            rect(s,3,10,12,11,ink)
            rect(s,6,8,9,9,ink);glint(s,7,4,p)
        elif kind=='chestplate':
            rect(s,4,4,11,12,metal)
            rect(s,2,5,4,9,ink);rect(s,11,5,13,9,ink)
            rect(s,5,4,10,4,trim);rect(s,6,8,9,10,rgba(dark))
            line(s,7,5,9,7,trim)
        elif kind=='leggings':
            rect(s,4,3,11,9,metal);rect(s,3,9,6,14,metal);rect(s,9,9,12,14,metal)
            rect(s,7,9,8,14,ink);line(s,4,4,11,4,trim)
            put(s,5,12,trim);put(s,10,12,trim)
        elif kind=='boots':
            rect(s,4,4,6,11,metal);rect(s,10,4,12,11,metal)
            rect(s,2,10,6,13,ink);rect(s,9,10,14,13,ink)
            line(s,3,11,6,11,trim);line(s,10,11,13,11,trim)
    # Unique family-specific gem inlay and secondary insignia
    if kind not in ('sword','pickaxe','hoe','shovel','hammer'):
        x=5+idx%5;y=7+(idx%3)
        put(s,x,y,rgba(shade(p,1.48)))
    return s

def case_sprite(name,index):
    colors=[(136,108,82),(57,156,225),(141,66,187),(227,169,62),(235,71,107)]
    p=colors[index];s=sheet(16,16);iron=(24,30,39)
    rect(s,2,6,13,12,rgba(iron))
    rect(s,3,7,12,11,rgba(shade(p,.79)))
    rect(s,2,4,13,7,rgba(shade(p,.45)))
    rect(s,3,3,12,5,rgba(shade(p,1.13)))
    rect(s,7,7,8,10,rgba(shade(p,1.51)))
    line(s,2,5,13,5,rgba(shade(p,.45)))
    line(s,3,11,12,11,rgba(shade(p,.43)))
    glint(s,10,4,p)
    return s

def armor_layer(name,layer):
    p=palette(name);base=shade(p,.63);highlight=shade(p,1.20);outline=shade(p,.38)
    s=sheet(64,32)
    rectangles=[(8,0,15,7),(16,0,23,7),(0,8,31,15)] if layer==1 else []
    if layer==1:
        # Helmet, torso, arms and boots share Minecraft's standard layer 1 UV atlas.
        rectangles+= [(16,16,39,31),(40,16,55,31),(0,16,15,31)]
    else:
        # Leggings use the standard layer 2 atlas and must be present separately.
        rectangles+= [(0,16,31,31),(16,0,39,15),(40,16,55,31)]
    for a,b,c,d in rectangles:
        for y in range(b,d+1):
            for x in range(a,c+1):
                u=x-a;v=y-b
                edge=u in (0,c-a) or v in (0,d-b)
                border=(u%8==0 or v%8==0)
                pattern=((x*7+y*3+seed(name)%11)%17==0)
                factor=.48 if edge else 1.17 if v<2 else .70 if border else .89
                if pattern:factor=1.33
                put(s,x,y,rgba(shade(p,factor)))
        for x in range(a+2,c-1,7):
            put(s,x,b+3,rgba(highlight))
    # high contrast silhouette bands, not a flat 64x32 tinted overlay
    if layer==1:
        line(s,18,23,37,23,rgba(outline))
        line(s,19,27,36,27,rgba(highlight))
        for xx in [4,12,45,53]:line(s,xx,19,xx,30,rgba(outline))
        for xx in [5,13]:put(s,xx,25,rgba(highlight))
    else:
        for xx in [4,12,20,28]:line(s,xx,21,xx,31,rgba(outline))
        line(s,2,18,29,18,rgba(highlight))
    return s

def save_icon(path,sprite):
    png(path,sprite)
    COUNT['items']+=1
def model(name):
    emit(AS/'models/item'/f'{name}.json',
        {'parent':'minecraft:item/generated','textures':{'layer0':f'{NS}:item/{name}'}})
def rock_model(name):
    emit(AS/'blockstates'/f'{name}.json',{'variants':{'':{'model':f'{NS}:block/{name}'}}})
    emit(AS/'models/block'/f'{name}.json',
         {'parent':'minecraft:block/cube_all','textures':{'all':f'{NS}:block/{name}'}})
    emit(AS/'models/item'/f'{name}.json',{'parent':f'{NS}:block/{name}'})
def ore_loot(block,raw):
    emit(DATA/'loot_tables/blocks'/f'{block}.json',{'type':'minecraft:block','pools':[{
        'rolls':1,'entries':[{'type':'minecraft:alternatives','children':[
        {'type':'minecraft:item','name':f'{NS}:{block}',
         'conditions':[{'condition':'minecraft:match_tool','predicate':{
             'enchantments':[{'enchantment':'minecraft:silk_touch','levels':{'min':1}}]}}]},
        {'type':'minecraft:item','name':f'{NS}:{raw}',
         'functions':[{'function':'minecraft:apply_bonus','enchantment':'minecraft:fortune',
            'formula':'minecraft:ore_drops'}]}]}]}]})
    COUNT['loot']+=1

def shaped(name,pattern,ingredients):
    emit(DATA/'recipes/gear'/f'{name}.json',{'type':'minecraft:crafting_shaped',
        'pattern':pattern,'key':{k:{'item':f'{NS}:{v}' if v!='minecraft:stick' else v}
                               for k,v in ingredients.items() if any(k in row for row in pattern)},
        'result':{'item':f'{NS}:{name}'}})
    COUNT['recipes']+=1
def shapeless(name,ingredients,result):
    emit(DATA/'recipes/refining'/f'{name}.json',{'type':'minecraft:crafting_shapeless',
        'ingredients':[{'item':i} for i in ingredients],'result':{'item':result}})
    COUNT['recipes']+=1
def cooking(recipe_name,src,result,blast=False,rarity=0):
    emit(DATA/'recipes/cooking'/f'{recipe_name}.json',{'type':'minecraft:blasting' if blast else 'minecraft:smelting',
        'ingredient':{'item':f'{NS}:{src}'},'result':f'{NS}:{result}',
        'experience':round(.25+.3*rarity,2),'cookingtime':100 if blast else 200})
    COUNT['recipes']+=1

def worldgen(name,host,rank,blocks):
    def target(tag,block):
        return {'target':{'predicate_type':'minecraft:tag_match','tag':'minecraft:'+tag},
                'state':{'Name':f'{NS}:{block}'}}
    if host=='n':
        targets=[{'target':{'predicate_type':'minecraft:block_match','block':'minecraft:netherrack'},
                  'state':{'Name':f'{NS}:{name}'}}]
        biome=['nether_wastes','crimson_forest','warped_forest','soul_sand_valley','basalt_deltas']
        y0,y1=(12,105)
    elif host=='e':
        targets=[{'target':{'predicate_type':'minecraft:block_match','block':'minecraft:end_stone'},
                  'state':{'Name':f'{NS}:{name}'}}]
        biome=['end_highlands','end_midlands'];y0,y1=(42,90)
    else:
        targets=[target('stone_ore_replaceables',name)]
        if len(blocks)>1:targets.append(target('deepslate_ore_replaceables',name+'_deepslate'))
        biome=(['deep_dark','dripstone_caves','jagged_peaks','stony_peaks']
               if host=='x' else ['plains','forest','taiga','jungle','desert','badlands',
                                  'savanna','snowy_plains','windswept_hills',
                                  'dripstone_caves','lush_caves','deep_dark','swamp'])
        y0,y1=[(-40,160),(-54,93),(-60,35),(-60,-3),(-62,-20),(-63,-40)][rank]
    chance=[1,3,7,20,105,350][rank]
    size=[7,6,5,4,3,2][rank]
    count=[5,7,3,2,1,1][rank]
    feature={'type':'minecraft:ore','config':{
        'size':size,'discard_chance_on_air_exposure':0.0,'targets':targets}}
    emit(DATA/'worldgen/configured_feature'/f'{name}.json',feature)
    placement=[{'type':'minecraft:count','count':count} if rank==0 else
               {'type':'minecraft:rarity_filter','chance':chance},
               {'type':'minecraft:in_square'},
               {'type':'minecraft:height_range','height':{
                   'type':'minecraft:uniform','min_inclusive':{'absolute':y0},
                   'max_inclusive':{'absolute':y1}}},
               {'type':'minecraft:biome'}]
    emit(DATA/'worldgen/placed_feature'/f'{name}.json',
         {'feature':f'{NS}:{name}','placement':placement})
    emit(DATA/'tags/worldgen/biome'/f'has_{name}.json',
         {'replace':False,'values':['minecraft:'+b for b in biome]})
    emit(DATA/'forge/biome_modifier'/f'add_{name}.json',
         {'type':'forge:add_features','biomes':f'#{NS}:has_{name}',
          'features':f'{NS}:{name}','step':'underground_ores'})
    COUNT['worldgen']+=1

def main():
    assert len(SPEC)==42,len(SPEC)
    assert len(DE)==42
    assert len(KINDS)==10
    ore_blocks=[];raw_items=[];ingots=[];gear_ids=[]
    for idx,record in enumerate(SPEC):
        name,host,rank_s=record.split(':');rank=int(rank_s)
        blocks=[name,name+'_deepslate'] if host=='sd' else [name]
        for ore in blocks:
            rock_host=('deepslate' if ore.endswith('_deepslate') else
                 {'sd':'stone','s':'stone','n':'netherrack','e':'end_stone','x':'ancient'}[host])
            png(AS/'textures/block'/f'{ore}.png',rock(name,rock_host,rank))
            COUNT['ores']+=1
            rock_model(ore)
            LANG['de_de'][f'block.{NS}.{ore}']=('Tiefenschiefer-' if ore.endswith('_deepslate') else '')+DE[name]+'-Erz'
            LANG['en_us'][f'block.{NS}.{ore}']=ore.replace('_',' ').title()+' Ore'
            ore_loot(ore,name+'_raw')
        ore_blocks.extend(blocks)
        for form in ('raw','ingot'):
            item=f'{name}_{form}'
            save_icon(AS/'textures/item'/f'{item}.png',chunk_sprite(name,form))
            model(item)
            if form=='raw':raw_items.append(item)
            else:ingots.append(item)
            LANG['de_de'][f'item.{NS}.{item}']=('Rohes ' if form=='raw' else 'Barren aus ')+DE[name]
            LANG['en_us'][f'item.{NS}.{item}']=('Raw ' if form=='raw' else '')+name.replace('_',' ').title()+(' Ingot' if form=='ingot' else '')
        ingot=f'{name}_ingot'
        material=ingot
        if rank>=3:
            material=f'refined_{name}_ingot'
            save_icon(AS/'textures/item'/f'{material}.png',chunk_sprite(name,'refined'))
            model(material)
            LANG['de_de'][f'item.{NS}.{material}']='Veredelter '+DE[name]+'-Barren'
            LANG['en_us'][f'item.{NS}.{material}']='Refined '+name.replace('_',' ').title()+' Ingot'
            catalyst='minecraft:amethyst_shard' if rank==3 else (
                'minecraft:netherite_scrap' if rank==4 else 'minecraft:echo_shard')
            shapeless(material,[f'{NS}:{ingot}',catalyst,'minecraft:redstone'],f'{NS}:{material}')
        for form in blocks+[name+'_raw']:
            for blast in (False,True):
                cooking(('blast_' if blast else 'smelt_')+form+'_to_'+ingot,form,ingot,blast,rank)
        # Workshop recipe templates use the correct crafting grid and explicit item references.
        patterns={
           'sword':[" I "," I "," S "],
           'pickaxe':["III"," S "," S "],
           'axe':["II ","IS "," S "],
           'shovel':[" I "," S "," S "],
           'hoe':["II "," S "," S "],
           'helmet':["III","I I"],
           'chestplate':["I I","III","III"],
           'leggings':["III","I I","I I"],
           'boots':["I I","I I"],
           'hammer':["III","ISI"," S "]
        }
        for kind,kde,ken in zip(KINDS,NAMES_DE,NAMES_EN):
            item=f'{name}_{kind}'
            save_icon(AS/'textures/item'/f'{item}.png',tool_sprite(name,kind,idx))
            model(item)
            LANG['de_de'][f'item.{NS}.{item}']=DE[name]+'-'+kde
            LANG['en_us'][f'item.{NS}.{item}']=name.replace('_',' ').title()+' '+ken
            shaped(item,patterns[kind],{'I':material,'S':'minecraft:stick'})
            gear_ids.append(item)
        for layer in (1,2):
            png(AS/'textures/models/armor'/f'{name}_layer_{layer}.png',armor_layer(name,layer))
            COUNT['armor']+=1
        worldgen(name,host,rank,blocks)
        emit(DATA/'tags/blocks/ores'/f'{name}.json',{'replace':False,
            'values':[f'{NS}:{b}' for b in blocks]})
        for kind,ids in [('raw_materials',name+'_raw'),('ingots',name+'_ingot')]:
            emit(DATA/'tags/items'/kind/f'{name}.json',{'replace':False,'values':[f'{NS}:{ids}']})
    assert len(gear_ids)==420
    assert len(ore_blocks)==65,(len(ore_blocks),ore_blocks)
    # Every registered block is available through mining and ore tags.
    emit(RES/'data/minecraft/tags/blocks/mineable/pickaxe.json',
         {'replace':False,'values':[f'{NS}:{x}' for x in ore_blocks]})
    for material_level,condition in [('stone',lambda r:r==0),
                                     ('iron',lambda r:r==1),
                                     ('diamond',lambda r:r>=2)]:
        selected=[f'{NS}:{n}' for n in ore_blocks for s in SPEC
                  if (n==s.split(':')[0] or n==s.split(':')[0]+'_deepslate')
                  and condition(int(s.split(':')[2]))]
        emit(RES/'data/minecraft/tags/blocks'/f'needs_{material_level}_tool.json',
             {'replace':False,'values':selected})
    emit(RES/'data/forge/tags/blocks/ores.json',
         {'replace':False,'values':[f'{NS}:{x}' for x in ore_blocks]})
    emit(RES/'data/forge/tags/items/raw_materials.json',
         {'replace':False,'values':[f'{NS}:{x}' for x in raw_items]})
    emit(RES/'data/forge/tags/items/ingots.json',
         {'replace':False,'values':[f'{NS}:{x}' for x in ingots]})
    emit(DATA/'tags/entity_types/case_bosses.json',
         {'replace':False,'values':['minecraft:ender_dragon','minecraft:wither']})
    emit(DATA/'tags/entity_types/case_minibosses.json',
         {'replace':False,'values':['minecraft:elder_guardian','minecraft:warden']})
    emit(DATA/'tags/entity_types/case_elites.json',
         {'replace':False,'values':['minecraft:evoker','minecraft:ravager','minecraft:piglin_brute']})
    for case,de in zip(CASE_NAMES,CASE_DE):
        index=CASE_NAMES.index(case)
        save_icon(AS/'textures/item'/f'{case}.png',case_sprite(case,index))
        model(case)
        LANG['de_de'][f'item.{NS}.{case}']=de
        LANG['en_us'][f'item.{NS}.{case}']=case.replace('_',' ').title()
    for name in SOUND_DE:
        LANG['de_de'][f'subtitles.{NS}.{name}']=SOUND_DE[name]
        LANG['en_us'][f'subtitles.{NS}.{name}']=SOUND_EN[name]
    for language,dictionary in LANG.items():
        emit(AS/'lang'/f'{language}.json',dictionary)
    emit(RES/'pack.mcmeta',{'pack':{'pack_format':15,'description':'ECLIPSE Ores & Cases (Forge 1.20.1)'}})
    emit(DATA/'loot_tables/chests/dungeon_common.json',
         {'type':'minecraft:chest','pools':[{'rolls':2,'entries':[
             {'type':'minecraft:item','name':f'{NS}:dusk_ore_ingot','weight':5},
             {'type':'minecraft:item','name':f'{NS}:mist_quartz_raw','weight':1}]}]})
    # Global Loot Modifier codec is registered by CaseDungeonLoot.java.
    chest_tables=[
      ('simple_dungeon','minecraft:chests/simple_dungeon','weathered',.05),
      ('abandoned_mineshaft','minecraft:chests/abandoned_mineshaft','weathered',.05),
      ('desert_pyramid','minecraft:chests/desert_pyramid','arcane',.12),
      ('jungle_temple','minecraft:chests/jungle_temple','arcane',.12),
      ('stronghold_corridor','minecraft:chests/stronghold_corridor','arcane',.14),
      ('woodland_mansion','minecraft:chests/woodland_mansion','abyss',.2),
      ('pillager_outpost','minecraft:chests/pillager_outpost','weathered',.05),
      ('bastion_treasure','minecraft:chests/bastion_treasure','abyss',.2),
      ('ancient_city','minecraft:chests/ancient_city','abyss',.25),
      ('end_city_treasure','minecraft:chests/end_city_treasure','royal',.22),
      ('dungeon_common','eclipse_ores:chests/dungeon_common','weathered',.05),
      ('dungeon_hidden','eclipse_ores:chests/dungeon_hidden','arcane',.20),
      ('dungeon_vault','eclipse_ores:chests/dungeon_vault','abyss',.60),
      ('boss_reward','eclipse_ores:chests/boss_reward','royal',1.0),
      ('endgame_vault','eclipse_ores:chests/endgame_vault','eclipse',1.0)
    ]
    entries=[]
    for alias,table,case,chance in chest_tables:
        emit(DATA/'loot_modifiers'/f'{alias}.json',{
           'type':f'{NS}:chest_case',
           'conditions':[{'condition':'forge:loot_table_id','loot_table_id':table}],
           'case':case,'chance':chance})
        entries.append(f'{NS}:{alias}')
    emit(RES/'data/forge/loot_modifiers/global_loot_modifiers.json',
         {'replace':False,'entries':entries})
    # Data-only test manifest, not a registry replacement.
    emit(ROOT/'generated_registry_manifest.json',{
        'mod_id':NS,'minecraft':'1.20.1','forge':'47.4.10','families':42,
        'gear_per_family':10,'gear':gear_ids,'ore_blocks':ore_blocks,
        'raw_materials':raw_items,'ingots':ingots,
        'refined':[f'refined_{name}_ingot' for name,h,r in (x.split(':') for x in SPEC)
                   if int(r)>=3],
        'cases':CASE_NAMES,'counts':COUNT})
    print('ECLIPSE complete resources:',COUNT)
if __name__=='__main__':
    main()
