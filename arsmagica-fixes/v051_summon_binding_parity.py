#!/usr/bin/env python3
"""v0.51 CP2/CP3: original Bound tool exclusions and Summon owner-wide cap.

Historical reference:
Mithion/ArsMagica2 am2/items/ItemBound{Pickaxe,Axe,Shovel,Sword}.java:
mining spell only on effective tool use without sneaking; sword magic
is suppressed when sneaking.
Mithion/ArsMagica2 am2/spell/components/Summon.java:
owner's summon limit; skeleton bow; horse belongs to summoner.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v051_summon_binding_parity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace_one(rel,old,new):
    p=base/rel
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"v0.51 unexpected source in {rel}: {old[:95]!r} hits={s.count(old)}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")
summon="common/spell/EclipseOriginalSummonManager.java"
replace_one(summon,
"""        long active = server.getEntitiesOfClass(Mob.class,
                caster.getBoundingBox().inflate(128),
                entity -> entity.isAlive() && entity.getPersistentData().hasUUID(OWNER_KEY)
                        && caster.getUUID().equals(entity.getPersistentData().getUUID(OWNER_KEY))).size();
        if (active >= MAX_SUMMONS) return false;""",
"""        // Original AM2 limits summons per caster. Radius-limited counting
        // incorrectly allows unlimited mobs after moving >128 blocks or
        // changing dimension. Count loaded summons across ALL server levels.
        int active = 0;
        for (ServerLevel dimension : server.getServer().getAllLevels()) {
            for (Entity existing : dimension.getAllEntities()) {
                if (existing instanceof Mob summon && summon.isAlive()
                        && summon.getPersistentData().hasUUID(OWNER_KEY)
                        && caster.getUUID().equals(
                                summon.getPersistentData().getUUID(OWNER_KEY))) {
                    if (++active >= MAX_SUMMONS) return false;
                }
            }
        }""")
replace_one(summon,
"""        mob.setPersistenceRequired();
        if (mob instanceof Monster) mob.setTarget(null);
        return server.addFreshEntity(mob);""",
"""        mob.setPersistenceRequired();
        // Historic Summon: skeletons start with a bow, summoned horses are
        // tamed to the summoning player (not arbitrarily tame wild horses).
        if (mob instanceof net.minecraft.world.entity.monster.Skeleton skeleton)
            skeleton.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND,
                    new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BOW));
        if (mob instanceof net.minecraft.world.entity.animal.horse.AbstractHorse horse
                && caster instanceof net.minecraft.world.entity.player.Player owner) {
            horse.setOwnerUUID(owner.getUUID());
            horse.setTamed(true);
        }
        if (mob instanceof Monster) mob.setTarget(null);
        return server.addFreshEntity(mob);""")
tools="common/item/BoundTools.java"
p=base/tools
s=p.read_text(encoding="utf-8")
old="if (!level.isClientSide()) BoundToolHandler.onBoundToolMined(stack, level, pos, miner);"
if s.count(old)!=3: raise RuntimeError("Expected exactly three bound mining hooks")
s=s.replace(old,"if (!level.isClientSide() && !miner.isShiftKeyDown()\n"
                "                    && getDestroySpeed(stack, state) > 1.0F)\n"
                "                BoundToolHandler.onBoundToolMined(stack, level, pos, miner);")
p.write_text(s,encoding="utf-8")
handler="common/handler/BoundToolHandler.java"
replace_one(handler,
"""if (event.getSource().getDirectEntity() == player && held.is(AMItems.BOUND_SWORD.get())) {""",
"""if (event.getSource().getDirectEntity() == player && !player.isShiftKeyDown()
                && held.is(AMItems.BOUND_SWORD.get())) {""")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.50")!=1:
    raise RuntimeError("v0.51 patch requires v0.50")
props.write_text(s.replace("mod_version=1.5.0-restored.50","mod_version=1.5.0-restored.51"),encoding="utf-8")
print("PASS v0.51 CP3 server-wide loaded summon limit, original horse/skeleton and CP2 bound tool exclusions")
