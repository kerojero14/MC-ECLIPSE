#!/usr/bin/env python3
"""ECLIPSE Dungeons v0.9. Run after v0.8 upgrade on temporary Forge sources.
Seven mandatory rooms instead of five, optional secret wings and 31x31 arenas.
Keeps all 284 earlier templates and the seven story-sigil IDs.
"""
import json,pathlib,sys,shutil,random
root=pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'tools'))
from nbt_codec import read,write
from generate_assets import Template,DUNGEONS
data=root/'src/main/resources/data/eclipse_dungeons'
nbt=data/'structures'
pools=data/'worldgen/template_pool'
worldgen=data/'worldgen/structure'
java=root/'src/main/java/com/eclipse'
gradle=root/'build.gradle'
g=gradle.read_text()
if "0.8.0-alpha" not in g:raise RuntimeError('Expected v0.8 base')
gradle.write_text(g.replace("0.8.0-alpha","0.9.0-alpha"))
toml=root/'src/main/resources/META-INF/mods.toml'
m=toml.read_text()
if '0.8.0-alpha' not in m:raise RuntimeError('Expected v0.8 mods.toml')
toml.write_text(m.replace('0.8.0-alpha','0.9.0-alpha'))

def update(src,old,new,title):
    if src.count(old)!=1:raise RuntimeError(f'{title}: {src.count(old)} anchors')
    return src.replace(old,new,1)
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def rewrite_parent(path,old_pool,new_pool,old_target,new_target):
    name,root=read(path)
    changed=0
    for b in root.value['blocks'].value[1]:
        tag=b.get('nbt')
        if tag and 'pool' in tag.value and tag.value['pool'].value==old_pool:
            if tag.value['target'].value!=old_target:raise ValueError(path)
            tag.value['pool'].value=new_pool
            tag.value['target'].value=new_target
            changed+=1
    if changed!=1:raise RuntimeError(f'Expected exactly one jigsaw in {path}: got {changed}')
    write(path,name,root)

source=pathlib.Path(__file__).parent/'com/eclipse/entity/EclipseSignatureMechanics.java'
shutil.copyfile(source,java/'entity/EclipseSignatureMechanics.java')
f=java/'entity/EclipseBoss.java';s=f.read_text()
s=update(s,'    private int arenaClock;','''    private int arenaClock;
    int signatureTicks;
    int signatureCooldown=135;
    int signatureCycle;
    Vec3 signatureAim=Vec3.ZERO;
    void beginSignature(int duration) {
        entityData.set(ATTACK_DATA,13);
        entityData.set(WINDUP_LEFT_DATA,duration);
        entityData.set(WINDUP_TOTAL_DATA,duration);
    }
    void updateSignature(int left) {
        entityData.set(WINDUP_LEFT_DATA,left);
        if(left<=0)entityData.set(ATTACK_DATA,0);
    }
''','signature state')
s=update(s,'        getLookControl().setLookAt(target, 45f, 45f);',
'''        getLookControl().setLookAt(target, 45f, 45f);
        if(EclipseSignatureMechanics.tick(this,server,target)) return;''','signature AI')
s=update(s,'        tag.putInt("EclipseArenaClock", arenaClock);',
'''        tag.putInt("EclipseArenaClock", arenaClock);
        tag.putInt("EclipseSignatureCooldown",signatureCooldown);
        tag.putInt("EclipseSignatureCycle",signatureCycle);''','save state')
s=update(s,'        arenaClock = Math.max(0, tag.getInt("EclipseArenaClock"));',
'''        arenaClock = Math.max(0, tag.getInt("EclipseArenaClock"));
        signatureCooldown=tag.contains("EclipseSignatureCooldown")
            ?Math.max(30,tag.getInt("EclipseSignatureCooldown")):135;
        signatureCycle=tag.getInt("EclipseSignatureCycle");
        signatureTicks=0;''','load state')
f.write_text(s)
f=java/'client/EclipseBossKeyframeRig.java';s=f.read_text()
s=update(s,'        Frame frame=sample(clip(kind), progress);',
'''        Frame frame=sample(clip(kind), progress);
        // Cue 13: signature wind-up; synchronized by the server's actual cast timer.
        if(cue==13){
            float coil=(float)Math.sin(progress*Math.PI);
            leftWing.zRot-=coil*.36f;rightWing.zRot+=coil*.36f;
            leftPetal.zRot-=coil*.48f;rightPetal.zRot+=coil*.48f;
            leftChain.xRot-=coil*.70f;rightChain.xRot+=coil*.70f;
            cloak.xRot+=coil*.58f;bladeTip.zRot+=coil*.45f;
            head.xRot-=coil*.30f;
            torso.yRot+=(float)Math.sin(progress*Math.PI*2)*.35f;
        }''','signature animation')
f.write_text(s)

def connectors(t,dungeon,stage):
    # Jigsaw name/target are real NBT strings, not merely JSON pool references.
    end='crossing' if stage=='archive' else 'trial'
    for z,orientation,label,target,pool in [
        (0,'north_up',stage+'_in','none','minecraft:empty'),
        (16,'south_up',stage+'_to_'+end,end+'_in',f'eclipse_dungeons:{dungeon}/{end}')]:
        for x in (7,8,9):
            for y in (1,2,3,4):t.block(x,y,z,'air')
        t.block(8,2,z,'jigsaw',{'orientation':orientation},{
            'id':'minecraft:jigsaw','name':'eclipse_dungeons:'+label,
            'target':'eclipse_dungeons:'+target,'pool':pool,
            'final_state':'minecraft:air','joint':'aligned'})
def chamber(dungeon,idx,kind,variant,mats):
    wall,worn,accent,glow=mats
    t=Template(17,13,17)
    t.cuboid(0,0,0,16,0,16,wall)
    t.cuboid(1,1,1,15,11,15,'air')
    t.cuboid(0,12,0,16,12,16,worn)
    for y in range(1,12):
        for k in range(17):
            for x,z in [(k,0),(k,16),(0,k),(16,k)]:
                t.block(x,y,z,worn if (x+z+y+variant)%11==0 else wall)
    for x in (3,13):
        for z in (3,13):
            t.cuboid(x,1,z,x,9,z,accent)
            t.block(x,10,z,glow)
    for z in (4,12):
        for x in (4,12):t.block(x,0,z,accent)
    if kind=='archive':
        # Abandoned stacks and rune cipher: side secrets, never blocking the exit.
        for x in (2,3,14):
            for z in (4,6,10,12):
                if (x+z+variant)%4!=0:t.cuboid(x,1,z,x,4,z,'bookshelf')
        if variant>0:t.block(3,1,8,'eclipse_dungeons:rune_lock',be={
            'id':'eclipse_dungeons:rune_lock','Code':idx+variant+5,
            'Dial':0,'Step':0,'Solved':False})
        t.block(2,1,8,'soul_lantern',{'hanging':'false','waterlogged':'false'})
    else:
        # Tomb walls, extinguished incense and trapped cracks.
        for x in (2,14):
            for z in (4,7,10,13):
                t.cuboid(x,1,z,x,3,z,accent)
        for x,z in ((4,6),(12,10)):t.block(x,1,z,'cobweb')
        for x,z in ((5,6),(11,10)):
            t.block(x,0,z,'eclipse_dungeons:pulse_trap',{'active':'false'},{
                'id':'eclipse_dungeons:pulse_trap','Hazard':'arcane','Offset':idx*17+variant+x})
    t.block(12,1,12,'chest',{'facing':'north','type':'single','waterlogged':'false'},
        {'id':'minecraft:chest','LootTable':f'eclipse_dungeons:chests/{dungeon}_mystery'})
    # Clear the middle axial path so every variant remains traversable.
    for z in range(1,16):
        for x in (7,8,9):
            for y in (1,2,3,4):t.block(x,y,z,'air')
    connectors(t,dungeon,kind)
    return t
def grand_arena(dungeon,boss,variant,mats):
    wall,worn,accent,glow=mats
    t=Template(31,15,31)
    t.cuboid(0,0,0,30,0,30,wall)
    t.cuboid(1,1,1,29,14,29,'air')
    for y in range(1,14):
        for k in range(31):
            for x,z in [(k,0),(k,30),(0,k),(30,k)]:
                t.block(x,y,z,worn if (x+z+y+variant)%11==0 else wall)
    for x in (4,26):
        for z in (4,26):
            t.cuboid(x,1,z,x,11,z,accent);t.block(x,12,z,glow)
    for x in (7,23):
        for z in (7,23):
            t.cuboid(x,1,z,x,6,z,worn);t.block(x,7,z,glow)
    for x in range(2,29):
        for z in range(2,29):
            d=(x-15)**2+(z-15)**2
            if abs(d-121)<12 and (x+z+variant)%3==0:t.block(x,0,z,accent)
            if abs(d-25)<6 and (x+z)%3==0:t.block(x,0,z,worn)
    t.block(15,1,15,'eclipse_dungeons:boss_altar',be={
        'id':'eclipse_dungeons:boss_altar','Boss':boss,'Cleared':False})
    t.block(26,1,15,'chest',{'facing':'north','type':'single','waterlogged':'false'},
        {'id':'minecraft:chest','LootTable':f'eclipse_dungeons:chests/{dungeon}_mystery'})
    for x in (14,15,16):
        for y in (1,2,3,4):t.block(x,y,0,'air')
    t.block(15,2,0,'jigsaw',{'orientation':'north_up'},{
        'id':'minecraft:jigsaw','name':'eclipse_dungeons:arena_in',
        'target':'eclipse_dungeons:none','pool':'minecraft:empty',
        'final_state':'minecraft:air','joint':'aligned'})
    return t
def pool(dungeon,stage,entries):
    return {'name':f'eclipse_dungeons:{dungeon}/{stage}',
        'fallback':'minecraft:empty','elements':[
            {'weight':1,'element':{'element_type':'minecraft:single_pool_element',
              'location':f'eclipse_dungeons:modular/{dungeon}/{stem}_{i}',
              'processors':'minecraft:empty','projection':'rigid'}}
            for stem,count in entries for i in range(count)]}
added=0
for idx,(dungeon,boss,label,mats,*_) in enumerate(DUNGEONS):
    for v in range(3):
        rewrite_parent(nbt/f'modular/{dungeon}/gallery_{v}.nbt',
            f'eclipse_dungeons:{dungeon}/crossing',f'eclipse_dungeons:{dungeon}/archive',
            'eclipse_dungeons:crossing_in','eclipse_dungeons:archive_in')
    for v in range(2):
        rewrite_parent(nbt/f'modular/{dungeon}/crossing_{v}.nbt',
            f'eclipse_dungeons:{dungeon}/trial',f'eclipse_dungeons:{dungeon}/crypt',
            'eclipse_dungeons:trial_in','eclipse_dungeons:crypt_in')
    for kind in ('archive','crypt'):
        for v in range(3):
            chamber(dungeon,idx,kind,v,mats).nbt(nbt/f'modular/{dungeon}/{kind}_{v}.nbt')
            added+=1
        save(pools/f'{dungeon}/{kind}.json',pool(dungeon,kind,[(kind,3)]))
    for v in range(2):
        grand_arena(dungeon,boss,v,mats).nbt(nbt/f'modular/{dungeon}/grand_arena_{v}.nbt')
        added+=1
    save(pools/f'{dungeon}/arena.json',pool(dungeon,'arena',[('grand_arena',2)]))
    spec_file=worldgen/f'{dungeon}.json'
    spec=json.loads(spec_file.read_text())
    spec['size']=7
    spec['max_distance_from_center']=128
    # MC 1.20.1 adds a 12-block budget penalty for beard adaptation.
    # Use the full 128-block range for our long seven-stage route.
    spec['terrain_adaptation']='none'
    spec.setdefault('spawn_overrides',{})
    save(spec_file,spec)
    # Dungeon-specific side vault loot (actual chest tables).
    save(data/f'loot_tables/chests/{dungeon}_mystery.json',{
        'type':'minecraft:chest','pools':[
            {'rolls':1,'entries':[{'type':'minecraft:item','name':'eclipse_dungeons:astral_fragment'}]},
            {'rolls':1,'entries':[{'type':'minecraft:item','name':'minecraft:book','weight':3},
                                    {'type':'minecraft:item','name':'minecraft:enchanted_book','weight':1}]}]})
assert added==112,added
assert len(list(nbt.rglob('*.nbt')))==396
for dungeon,*_ in DUNGEONS:
    for stage in ('archive','crypt','arena'):
        for e in json.loads((pools/f'{dungeon}/{stage}.json').read_text())['elements']:
            loc=e['element']['location'].split(':')[1]
            assert (nbt/(loc+'.nbt')).is_file(),loc
for f in worldgen.glob('*.json'):
    assert 'spawn_overrides' in json.loads(f.read_text()),f
print('ECLIPSE v0.9: 14 unique signatures, 112 new NBT rooms, 396 total, 7-room route, 31x31 boss arenas')
