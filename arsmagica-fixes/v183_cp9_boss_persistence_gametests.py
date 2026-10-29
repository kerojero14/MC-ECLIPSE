#!/usr/bin/env python3
"""CP9 v1.83: two Forge save/reload persistence GameTests, defined
ONLY; there has been no 1.20.1 Forge run nor successful build here.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v183_cp9_boss_persistence_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP9BossPersistenceGameTests.java"
if p.exists():raise RuntimeError("CP9 persistence tests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP9BossPersistenceGameTests {
    private static final BlockPos POS=new BlockPos(3,3,3);
    @GameTest(template="empty",batch="eclipse_cp9_persistence")
    public static void lifeGuardianPersistsActiveMinionUuid(GameTestHelper h){
        var boss=h.spawn(AMEntities.LIFE_GUARDIAN.get(),POS);
        var minion=h.spawn(EntityType.ZOMBIE,POS.east(2));
        boss.minions.add(minion);
        CompoundTag save=new CompoundTag();
        boss.saveWithoutId(save);
        var list=save.getList("cp9LifeGuardianMinions",Tag.TAG_COMPOUND);
        if(list.size()!=1 || !list.getCompound(0).hasUUID("UUID")
           || !list.getCompound(0).getUUID("UUID").equals(minion.getUUID())){
            h.fail("Life Guardian lost guardian/minion ownership on NBT save");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_persistence")
    public static void waterGuardianSavesPendingUberSpin(GameTestHelper h){
        var boss=h.spawn(AMEntities.WATER_GUARDIAN.get(),POS);
        boss.primeUberSpin();
        CompoundTag save=new CompoundTag();
        boss.saveWithoutId(save);
        if(!save.getBoolean("CP9UberSpinReady")){
            h.fail("Water Guardian special spin phase not saved with boss");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.182")!=1:raise RuntimeError("CP9 v1.83 follows v1.82")
props.write_text(s.replace("mod_version=1.5.0-restored.182",
                           "mod_version=1.5.0-restored.183"),encoding="utf-8")
print("CP9 v1.83 two further Forge GameTests defined, 0 run")
