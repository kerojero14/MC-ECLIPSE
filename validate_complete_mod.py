#!/usr/bin/env python3
"""Fail CI on missing game-facing registries, recipes, textures and resource links."""
import collections
import hashlib
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

BASE=Path(__file__).resolve().parent
RES=BASE/'src/main/resources'
NS='eclipse_ores'
AS=RES/'assets'/NS
DATA=RES/'data'/NS
REQUIRED_KINDS=['sword','pickaxe','axe','shovel','hoe','helmet',
                'chestplate','leggings','boots','hammer']
SOUNDS=['case_open','reel_tick','reel_slow','reward','legendary_reward','mythic_reward']
manifest=json.loads((BASE/'generated_registry_manifest.json').read_text())
errors=[]
def check(ok,message):
    if not ok:errors.append(message)
def jread(path):
    try:return json.loads(path.read_text(encoding='utf-8'))
    except Exception as ex:
        errors.append(f'Invalid/missing JSON: {path}: {ex}')
        return {}

expected_blocks=set(manifest['ore_blocks'])
expected_gear=set(manifest['gear'])
expected_items=set(expected_blocks)|expected_gear|set(manifest['ingots'])|set(manifest['raw_materials'])|set(manifest['refined'])|set(manifest['cases'])
check(manifest['mod_id']==NS,'Wrong mod ID')
check(manifest['families']==42,'Not 42 family records')
check(len(expected_blocks)==65,'Not 65 ore blocks')
check(len(expected_gear)==420,'Not 420 distinct gear items')
check(len(manifest['raw_materials'])==len(manifest['ingots'])==42,'Raw/ingot missing')
check(len(manifest['cases'])==5,'Case registry not defined')
check(not any('eclipse:' in p.read_text(encoding='utf-8')
    for p in [BASE/'src/main/resources/META-INF/mods.toml']), 'Legacy mod id in TOML')
for path in RES.rglob('*.json'):jread(path)
for name in expected_blocks:
    state=jread(AS/'blockstates'/f'{name}.json')
    model=jread(AS/'models/block'/f'{name}.json')
    loot=jread(DATA/'loot_tables/blocks'/f'{name}.json')
    check(bool(state.get('variants')),f'Missing blockstate {name}')
    check(model.get('parent')=='minecraft:block/cube_all',f'Block model {name}')
    check(loot.get('type')=='minecraft:block',f'Missing block loot {name}')
    check((AS/'textures/block'/f'{name}.png').is_file(),f'Missing ore texture {name}')
    check((AS/'models/item'/f'{name}.json').is_file(),f'Missing ore inventory model {name}')
for name in expected_items-expected_blocks:
    model=jread(AS/'models/item'/f'{name}.json')
    check(model.get('parent')=='minecraft:item/generated',f'Item model {name}')
    check(model.get('textures',{}).get('layer0')==f'{NS}:item/{name}',f'Wrong item texture name {name}')
    check((AS/'textures/item'/f'{name}.png').is_file(),f'Missing item texture {name}')
for language in ('en_us','de_de'):
    strings=jread(AS/'lang'/f'{language}.json')
    check(strings.get(f'itemGroup.{NS}')=='ECLIPSE Ores & Cases','No creative tab translation')
    for name in expected_items:
        kind='block' if name in expected_blocks else 'item'
        check(f'{kind}.{NS}.{name}' in strings,f'No {language} translation for {name}')
    for cue in SOUNDS:
        check(f'subtitles.{NS}.{cue}' in strings,f'No {language} subtitles for {cue}')
family_groups=collections.defaultdict(list)
for name in expected_gear:
    family,kind=next(((name[:-(len(k)+1)],k) for k in REQUIRED_KINDS
                if name.endswith('_'+k)),(None,None))
    check(kind is not None,f'Unknown gear kind {name}')
    if kind:family_groups[family].append(kind)
check(len(family_groups)==42,'Not 42 equipment family groups')
for family,kinds in family_groups.items():
    check(set(kinds)==set(REQUIRED_KINDS),f'Incomplete equipment set {family}: {kinds}')
    for layer in (1,2):
        armor=AS/'textures/models/armor'/f'{family}_layer_{layer}.png'
        check(armor.is_file(),f'Armor skin missing {family} {layer}')
for name in expected_gear:
    recipe=jread(DATA/'recipes/gear'/f'{name}.json')
    check(recipe.get('type')=='minecraft:crafting_shaped',f'Gear crafting recipe {name}')
    pattern=set(''.join(recipe.get('pattern',[])))-{' '}
    keys=set(recipe.get('key',{}))
    check(pattern==keys,f'Unused or undefined crafting symbol in {name}: pattern={pattern}, keys={keys}')
    check(recipe.get('result',{}).get('item')==f'{NS}:{name}',f'Craft output mismatch {name}')
    for item in recipe.get('key',{}).values():
        item_id=item.get('item','')
        check(item_id.startswith(NS+':') or item_id=='minecraft:stick',f'Invalid ingredient {name}: {item_id}')
for family in family_groups:
    base=f'{family}_raw'
    recipe=jread(DATA/'recipes/cooking'/f'smelt_{base}_to_{family}_ingot.json')
    check(recipe.get('result')==f'{NS}:{family}_ingot',f'No smelting output for {family}')
    if f'refined_{family}_ingot' in manifest['refined']:
        rec=jread(DATA/'recipes/refining'/f'refined_{family}_ingot.json')
        check(rec.get('result',{}).get('item')==f'{NS}:refined_{family}_ingot',f'Missing refining {family}')
    feature=jread(DATA/'worldgen/configured_feature'/f'{family}.json')
    placed=jread(DATA/'worldgen/placed_feature'/f'{family}.json')
    modifier=jread(DATA/'forge/biome_modifier'/f'add_{family}.json')
    check(feature.get('type')=='minecraft:ore',f'Configured ore feature {family}')
    check(placed.get('feature')==f'{NS}:{family}',f'Placed feature missing {family}')
    check(modifier.get('type')=='forge:add_features',f'Forge biome modifier {family}')
for kind,files,w,h in [
    ('block',sorted((AS/'textures/block').glob('*.png')),16,16),
    ('item',sorted((AS/'textures/item').glob('*.png')),16,16),
    ('armor',sorted((AS/'textures/models/armor').glob('*.png')),64,32)
]:
    known=set()
    for f in files:
        data=f.read_bytes()
        check(data[:8]==b'\x89PNG\r\n\x1a\n',f'Corrupt PNG {f}')
        iw,ih=struct.unpack('>II',data[16:24])
        check((iw,ih)==(w,h),f'Bad {kind} image dimensions {f}: {(iw,ih)}')
        digest=hashlib.sha256(data).hexdigest()
        check(digest not in known,f'Duplicate {kind} texture: {f}')
        known.add(digest)
    expected={'block':65,'item':len(expected_items-expected_blocks),'armor':84}[kind]
    check(len(files)==expected,f'Wrong {kind} texture count {len(files)} vs {expected}')
for cue in SOUNDS:
    f=AS/'sounds'/f'{cue}.ogg'
    check(f.is_file() and f.read_bytes().startswith(b'OggS'),f'Missing OGG {cue}')
sounds=jread(AS/'sounds.json')
check(set(sounds)==set(SOUNDS),'Wrong audio event names')
for cue in SOUNDS:
    check(sounds.get(cue,{}).get('sounds',[{}])[0].get('name')==f'{NS}:{cue}',f'Wrong audio namespace {cue}')
    check(sounds.get(cue,{}).get('subtitle')==f'subtitles.{NS}.{cue}',f'Wrong subtitle language key {cue}')
loots=jread(RES/'data/forge/loot_modifiers/global_loot_modifiers.json')
check(len(loots.get('entries',[]))==15,'Dungeon case drops not linked')
check(all(item.startswith(NS+':') for item in loots.get('entries',[])),'Legacy case loot namespace')
for key in loots.get('entries',[]):
    path=DATA/'loot_modifiers'/f'{key.split(":")[-1]}.json'
    jread(path)
for old in ('eclipse','eclipse_core','eclipse_dungeons'):
    check(not (RES/'data'/old).exists(),f'Legacy or colliding resources: {old}')
    check(not (RES/'assets'/old).exists(),f'Legacy or colliding assets: {old}')
mods=(RES/'META-INF/mods.toml').read_text()
check('modId="eclipse_ores"' in mods,'Incorrect actual mod metadata')
if len(sys.argv)>1:
    jar=Path(sys.argv[1])
    check(jar.is_file(),f'Forge JAR missing: {jar}')
    if jar.is_file():
        with zipfile.ZipFile(jar) as z:
            entries=set(z.namelist())
            for group,names,prefix,suffix in (
                ('ore',expected_blocks,f'assets/{NS}/textures/block/','.png'),
                ('gear',expected_gear,f'assets/{NS}/textures/item/','.png')):
                for name in names:check(prefix+name+suffix in entries,f'Not packaged in JAR: {name} ({group})')
            for fam in family_groups:
                for layer in (1,2):
                    check(f'assets/{NS}/textures/models/armor/{fam}_layer_{layer}.png' in entries,
                          f'No armor render texture in JAR: {fam}_layer_{layer}')
            for cue in SOUNDS:
                check(f'assets/{NS}/sounds/{cue}.ogg' in entries,f'Not packaged sound {cue}')
            for java_class in ('EclipseMod','OreTypes','OreAbilities','CaseSounds','BossCases','CaseScreen'):
                check(f'com/mceclipse/eclipse/{java_class}.class' in entries,
                      f'Not packaged compiled class {java_class}')
if errors:
    print('\n'.join('ERROR: '+e for e in errors[:100]))
    print(f'TOTAL ERRORS: {len(errors)}')
    raise SystemExit(1)
print('PASS: 42 families, 65 ores, 420 recipes/items, armor textures, loot and Forge resource wiring')
if len(sys.argv)>1:print('PASS: inspected compiled JAR',sys.argv[1])
