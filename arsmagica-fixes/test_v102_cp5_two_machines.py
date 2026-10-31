#!/usr/bin/env python3
"""CP5 v1.02 source acceptance for real Armor Imbuer + Arcane Reconstructor.

Fails if a Forge registration, machine action, inventory layout, XP gate,
original PNG, creative entry or test is missing. This is a SOURCE-ONLY
gate: does not claim that the JVM compiled or GameTestServer ran.
"""
import hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v102_cp5_two_machines.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
implementations={
 "armor_imbuer":("common/block/imbuer/EclipseArmorImbuer",4),
 "arcane_reconstructor":("common/block/reconstructor/EclipseArcaneReconstructor",19),
}
for machine,(prefix,slots) in implementations.items():
    for suffix in ("Block","BlockEntity","Menu"):
        f=src/(prefix+suffix+".java")
        assert f.exists(),f
    block=(src/(prefix+"Block.java")).read_text()
    be=(src/(prefix+"BlockEntity.java")).read_text()
    menu=(src/(prefix+"Menu.java")).read_text()
    assert ("TOTAL_SLOTS="+str(slots)) in be,machine
    assert ("checkContainerSize(machine,"+str(slots)+")") in menu,machine
    assert "BlockEntityTicker" in block,machine
    assert "getBoundProviders()" in be,machine
    assert "getBoundPositions()" in be,machine
    assert "void saveAdditional(CompoundTag tag)" in be,machine
    assert "void reviveCaps()" in be,machine
    assert "ItemStack" in be,machine
    f=src/("client/gui/"+("EclipseArmorImbuerScreen" if machine=="armor_imbuer"
        else "EclipseArcaneReconstructorScreen")+".java")
    assert f.exists(),f
    for folder in ("models/item","blockstates"):
        assert (assets/folder/(machine+".json")).exists(),(machine,folder)
    assert (data/"loot_tables/blocks"/(machine+".json")).exists(),machine
    assert (data/"recipes"/(machine+".json")).exists(),machine
    for reg,marker in (
        ("common/init/AMBlocks.java",f'BLOCKS.register("{machine}"'),
        ("common/init/AMItems.java",f'registerBlockItem64(AMBlocks.{machine.upper()})'),
        ("common/init/AMBlockEntities.java",f'BLOCK_ENTITY_TYPES.register("{machine}"'),
        ("common/init/AMMenuTypes.java",f'MENU_TYPES.register("{machine}"'),
        ("client/ClientInit.java",f'MenuScreens.register(AMMenuTypes.{machine.upper()}'),
    ):
        assert marker in (src/reg).read_text(),(machine,marker)
    c=(src/"common/init/EclipseOriginalCreativeVisibility.java").read_text()
    assert ("event.accept(AMItems."+machine.upper()+");") in c
armor=(src/"common/block/imbuer/EclipseArmorImbuerBlockEntity.java").read_text()
catalog=(src/"common/block/imbuer/EclipseArmorImbuementCatalog.java").read_text()
effects=(src/"common/block/imbuer/EclipseArmorInfusionEffects.java").read_text()
menu=(src/"common/block/imbuer/EclipseArmorImbuerMenu.java").read_text()
assert "applyImbuement(Player player,int imbuementId)" in armor
assert "clickMenuButton(Player player,int buttonId)" in menu
assert "getXPFromLevel" not in armor  # armor XP calculated in original-inspired Catalog
assert "armorEffects" in catalog
assert "AMArmorProperties" in catalog
assert "infusedXP" in catalog
assert "30+12*effect.tierOrdinal()" in catalog
assert catalog.count("new Imbuement(")==14
for id in ("wtrbrth","freedom","fireprot","fallprot","recoil","highjump",
           "lightstep","lifesave","healing","hungerup","wtrwalk",
           "minespd","swimspd","dispel"):
    assert '"'+id+'"' in catalog,id
assert "@SubscribeEvent" in effects
assert "onTick(TickEvent.PlayerTickEvent" in effects
assert "onHurt(LivingHurtEvent" in effects
assert "mining(PlayerEvent.BreakSpeed" in effects

reconstructor=(src/"common/block/reconstructor/EclipseArcaneReconstructorBlockEntity.java").read_text()
for needle in (
    "INPUTS=6, OUTPUT=10, TOTAL_SLOTS=19, CRAFT_TICKS=20",
    "return Math.max(5,20-5*countFoci(AMItems.CHARGE_FOCUS.get()))",
    "int cost=BASE_REPAIR_ETHERIUM",
    "int discount=100",
    "items.get(3)",
    "for(int i=4;i<=9;i++)",
    "for(int i=10;i<=15;i++)",
    "if(!machine.consumePower(level,cost))",
    "active.setDamageValue(Math.max(0,active.getDamageValue()-1))",
    "EclipsePowerNodePathfinder.connected(level,source,worldPosition)",
):
    assert needle in reconstructor,needle
rec=data/"recipes/arcane_reconstructor.json"
recipe=json.loads(rec.read_text())
assert recipe["pattern"]==["SWS","VDV","SOS"]
assert recipe["key"]["W"]["item"]=="arsmagicalegacy:magic_wall"
armorRecipe=json.loads((data/"recipes/armor_imbuer.json").read_text())
assert armorRecipe["pattern"]==["ACA","OPO","OOO"]
assert armorRecipe["key"]["C"]["tag"]=="minecraft:wool_carpets"
assert armorRecipe["key"]["P"]["item"]=="minecraft:enchanting_table"
for filename,sha in (
 ("armor_imbuer_top.png","4b074fd264f0048ee70386154149767899264de983bc0a5230beaa0d7374c422"),
 ("armor_imbuer_bottom.png","f3c07c61c8500802a58891d9f104d89dd4ee2a98356bef5eace162e29b55d362"),
 ("arcane_reconstructor_original.png","0a9e183540b001f1f5d32ad0427f1d0541d220a30920b31887258c2c1f30244e"),
):
    f=assets/"textures/block"/filename
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha,filename
for clazz in ("EclipseCP5ReconstructorGameTests","EclipseCP5ImbuerGameTests"):
    f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"/(clazz+".java")
    suite=f.read_text()
    assert suite.count('@GameTest(template="empty"')==5,clazz
assert "mod_version=1.5.0-restored.102" in (root/"gradle.properties").read_text()
print("PASS CP5 v1.02 4/6 machine source layers: actual Armor Imbuer and Arcane Reconstructor classes, recipes, screens, 10 real Forge GameTests; NO JVM/Survival test claim")
