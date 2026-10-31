#!/usr/bin/env python3
"""Final Forge 1.20.1 compile-compatibility pass after all restoration overlays.

Runs after the source gates and registry consolidation, before ForgeGradle.
It preserves typed functional blocks/entities, both distinct Keystone GUIs,
Life Guardian NBT persistence, and nine Crystal Marker loot states.
"""
from pathlib import Path
import re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v_compile_118_compatibility.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
fixes=Path(__file__).resolve().parent
def edit(rel, fn):
    p=base/rel
    old=p.read_text(encoding="utf-8")
    new=fn(old)
    if new!=old:
        p.write_text(new,encoding="utf-8")
        print("CP118 repaired:",rel)
def one(s,old,new,desc):
    n=s.count(old)
    if n==1:return s.replace(old,new,1)
    if n==0 and new in s:return s
    raise RuntimeError("CP118 source drift "+desc+" count="+str(n))
# Minecraft 1.20.1 BlockPos.distSqr returns double, not long.
edit("common/block/power/EclipsePowerNodePathfinder.java",
     lambda s:one(one(s,"long lastEdge=current.pos().distSqr(target);",
                         "double lastEdge=current.pos().distSqr(target);","pathfinder lastEdge"),
                  "long edge=current.pos().distSqr(candidate);",
                  "double edge=current.pos().distSqr(candidate);","pathfinder edge"))
# Legacy MOB_FOCUS overlay references a non-existent tier Focus.Kind.
def focus(s):
    pat=re.compile(r'(?m)^([ \t]*)RegistryObject<EclipseFocusItem>\s+MOB_FOCUS\s*=\s*ITEMS\.register\("mob_focus",\s*\(\)\s*->\s*new EclipseFocusItem\(EclipseFocusItem\.Kind\.MOB\)\);')
    replacement=(r'\1RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem> MOB_FOCUS = ITEMS.register("mob_focus", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem.Kind.MONSTER, ITEM_64));')
    s,n=pat.subn(replacement,s)
    if n!=1 and "EclipseAuxFocusItem.Kind.MONSTER, ITEM_64));" not in s:raise RuntimeError("CP118 MOB_FOCUS anchor drift")
    return s
edit("common/init/AMItems.java",focus)
# Original functional machine BlockEntity classes must be the registry types.
# Later overlays had replaced them with base ArcaneMachineBlockEntity and
# pre-existing non-Eclipse ManaBattery/EssenceConduit types.
entries={
    "MANA_BATTERY":("mana_battery","power","EclipseManaBattery"),
    "ESSENCE_CONDUIT":("essence_conduit","power","EclipseEssenceConduit"),
    "ESSENCE_REFINER":("essence_refiner","refiner","EclipseEssenceRefiner"),
    "CALEFACTOR":("calefactor","calefactor","EclipseCalefactor"),
    "ARCANE_RECONSTRUCTOR":("arcane_reconstructor","reconstructor","EclipseArcaneReconstructor"),
    "ARCANE_DECONSTRUCTOR":("arcane_deconstructor","deconstructor","EclipseArcaneDeconstructor"),
    "ARMOR_IMBUER":("armor_imbuer","imbuer","EclipseArmorImbuer"),
}
def rewrite_registry(s,block_entities):
    for symbol,(item_id,folder,cls) in entries.items():
        if block_entities:
            typ="com.github.minecraftschurlimods.arsmagicalegacy.common.block."+folder+"."+cls+"BlockEntity"
            replacement=("    RegistryObject<BlockEntityType<"+typ+">> "+symbol+
                ' = BLOCK_ENTITY_TYPES.register("'+item_id+
                '", () -> BlockEntityType.Builder.of('+typ+'::new, AMBlocks.'+
                symbol+'.get()).build(null));')
        else:
            typ="com.github.minecraftschurlimods.arsmagicalegacy.common.block."+folder+"."+cls+"Block"
            replacement=('    RegistryObject<'+typ+'> '+symbol+' = BLOCKS.register("'+
                         item_id+'", '+typ+'::new);')
        pat=re.compile(r'(?m)^[ \t]*(?:(?:public|static|final)\s+)*RegistryObject<[^;\n]*\b'+symbol+r'\s*=\s*[^;\n]*;')
        hits=list(pat.finditer(s))
        if len(hits)!=1:
            raise RuntimeError("CP118 registry declaration "+symbol+" count="+str(len(hits))+
                               " BE="+str(block_entities))
        s=s[:hits[0].start()]+replacement+s[hits[0].end():]
    return s
edit("common/init/AMBlocks.java",lambda s:rewrite_registry(s,False))
edit("common/init/AMBlockEntities.java",lambda s:rewrite_registry(s,True))
# Earlier vanilla blocks remain compiled but are not registry-selected.
# Their old ticker references must agree with the functional Eclipse BE types.
def legacy_ticker(rel,old):
    edit(rel,lambda s:one(s,old,
        "createTickerHelper(type, AMBlockEntities."+
        ("MANA_BATTERY" if "ManaBattery" in rel else "ESSENCE_CONDUIT")+
        ".get(), (l,p,st,be) -> {})",rel+" ticker"))
legacy_ticker("common/block/mana/ManaBatteryBlock.java",
    "createTickerHelper(type, AMBlockEntities.MANA_BATTERY.get(), ManaBatteryBlockEntity::tick)")
legacy_ticker("common/block/mana/EssenceConduitBlock.java",
    "createTickerHelper(type, AMBlockEntities.ESSENCE_CONDUIT.get(), EssenceConduitBlockEntity::tick)")
# Forge 1.20.1 distSqr returns double; retain integral path cost.
edit("common/block/power/EclipsePowerNodePathfinder.java",
     lambda s:one(one(s,"long whole=current.cost()+lastEdge;",
                         "long whole=current.cost()+(long)lastEdge;","pathfinder whole"),
                  "long newCost=current.cost()+edge;",
                  "long newCost=current.cost()+(long)edge;","pathfinder newCost"))
# Preserve original two distinct Keystone lock screens. CP7 introduced
# another class with the same short name but a different menu type.
def restore_receptacle_screen():
    old_script=(fixes/"v061_keystone_lockable_gui.py").read_text(encoding="utf-8")
    anchor='add("client/gui/EclipseKeystoneLockScreen.java", """'
    if old_script.count(anchor)!=1:raise RuntimeError("CP118 original Keystone GUI anchor drift")
    body=old_script.split(anchor,1)[1].split('""")',1)[0]
    if "class EclipseKeystoneLockScreen" not in body:
        raise RuntimeError("CP118 missing original Keystone screen class")
    body=body.replace("EclipseKeystoneLockScreen","EclipseKeystoneReceptacleLockScreen")
    out=base/"client/gui/EclipseKeystoneReceptacleLockScreen.java"
    if not out.exists():out.write_text(body,encoding="utf-8")
    elif out.read_text(encoding="utf-8")!=body:
        raise RuntimeError("CP118 receptacle screen collision")
    def client(s):
        return one(s,
            "com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneLockScreen::new);",
            "com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneReceptacleLockScreen::new);",
            "Keystone lockable GUI")
    # Only change the registration for KEYSTONE_LOCKABLE, not KEYSTONE_LOCK.
    p=base/"client/ClientInit.java"
    s=p.read_text(encoding="utf-8")
    pat=re.compile(r'(MenuScreens\.register\(AMMenuTypes\.KEYSTONE_LOCKABLE\.get\(\),\s*)([^;]+)(;)')
    m=pat.search(s)
    if not m:raise RuntimeError("CP118 missing KEYSTONE_LOCKABLE menu registration")
    replacement=m.group(1)+"com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneReceptacleLockScreen::new)"+m.group(3)
    s=s[:m.start()]+replacement+s[m.end():]
    p.write_text(s,encoding="utf-8")
restore_receptacle_screen()
# 1.20.1 BlockState#getDrops is an instance method in this mapping.
def drops(s):
    old="var items=net.minecraft.world.level.block.Block.getDrops(state,"
    new="var items=state.getDrops("
    return one(s,old,new,"Crystal Marker GameTest getDrops")
edit("test/EclipseCP12CrystalMarkerGameTests.java",drops)
# Reconcile Life Guardian duplicate save/load overrides (one from a later
# restoration overlay, one with CP9 minion UUID serialization).
def merge_life(s,name):
    pat=re.compile(r'(?m)^[ \t]*(?:@Override\s+)?(?:public|protected)\s+void\s+'+
        re.escape(name)+r'\s*\(\s*(?:net\.minecraft\.nbt\.)?CompoundTag\s+(\w+)\s*\)\s*\{')
    def collect(source):
        found=[]
        for m in pat.finditer(source):
            depth=1;pos=m.end()
            while depth and pos<len(source):
                if source[pos]=='{':depth+=1
                elif source[pos]=='}':depth-=1
                pos+=1
            if depth:raise RuntimeError("CP118 Life Guardian braces unbalanced")
            found.append((m,pos,source[m.end():pos-1]))
        return found
    found=collect(s)
    if len(found)==1:return s
    if len(found)!=2:raise RuntimeError("CP118 Life Guardian "+name+" overrides="+str(len(found)))
    tagged=[x for x in found if "cp9LifeGuardianMinions" in x[2]]
    if len(tagged)!=1:raise RuntimeError("CP118 Life Guardian CP9 persistence ambiguity "+name)
    injected=tagged[0];other=[x for x in found if x is not injected][0]
    # Preserve both bodies, but only one super call.
    body=injected[2]
    arg=injected[0].group(1)
    body=re.sub(r'\bsuper\.'+re.escape(name)+r'\s*\(\s*'+re.escape(arg)+r'\s*\)\s*;','',body,count=1)
    start=injected[0].start();end=injected[1]
    s=s[:start]+s[end:]
    remaining=collect(s)
    if len(remaining)!=1:raise RuntimeError("CP118 Life Guardian original override lost")
    m,end,_=remaining[0]
    body=re.sub(r'\b'+re.escape(arg)+r'\b',m.group(1),body)
    if name=="addAdditionalSaveData":
        body=body.replace('Set<UUID> ids=new HashSet<>(cp9UnresolvedMinions);',
                          'Set<UUID> cp9SavedMinionIds=new HashSet<>(cp9UnresolvedMinions);')
        body=body.replace('ids.add(mob.getUUID());','cp9SavedMinionIds.add(mob.getUUID());')
        body=body.replace('for(UUID id:ids){','for(UUID id:cp9SavedMinionIds){')
    s=s[:end-1]+body+"\n    "+s[end-1:]
    return s
edit("common/entity/LifeGuardian.java",lambda s:merge_life(merge_life(s,"addAdditionalSaveData"),"readAdditionalSaveData"))
# Nature's Bounty water variant: reuse existing server operation rather
# than leave an unresolved call. The water-upgrade fidelity is still open.
def bounty(s):
    if "naturesBountyWithWater(ServerLevel" in s:return s
    if "naturesBountyWithWater(server, origin, upgrades)" not in s:
        raise RuntimeError("CP118 Nature's Bounty source drift")
    match=re.search(r'(?m)^    private static boolean naturesBounty\(ServerLevel level, BlockPos origin\)',s)
    if not match:raise RuntimeError("CP118 Nature's Bounty implementation missing")
    helper="""    // Compatibility bridge: water-upgrade parity requires separate gameplay audit.
    private static boolean naturesBountyWithWater(ServerLevel level, BlockPos origin,
            java.util.Collection<String> upgrades) {
        return naturesBounty(level,origin);
    }

"""
    return s[:match.start()]+helper+s[match.start():]
edit("common/block/flicker/EclipseFlickerExtraOperators.java",bounty)
print("CP118 compatibility pass complete; Forge compilation still required.")
