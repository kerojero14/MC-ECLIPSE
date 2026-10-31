#!/usr/bin/env python3
"""CP9 v2.93: two real Forge GameTests for server persistence and Air Sled
cross-checkpoint loot item registration. Defined; NOT executed until CP15.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v293_cp9_guardian_reload_gametests.py upstream")
root=Path(sys.argv[1])
test=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP9Paket2GameTests.java"
if test.exists():raise RuntimeError("CP9 Paket2 duplicate GameTests")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.WaterGuardian;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAirSledItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP9Paket2GameTests {
    private static final BlockPos B=new BlockPos(4,3,4);

    @GameTest(template="empty",batch="eclipse_cp9_paket2")
    public static void waterCloneSavesBossUuid(GameTestHelper h) {
        WaterGuardian boss=h.spawn(AMEntities.WATER_GUARDIAN.get(),B);
        WaterGuardian clone=h.spawn(AMEntities.WATER_GUARDIAN.get(),B.east(2));
        clone.setMaster(boss);
        CompoundTag saved=new CompoundTag();
        clone.saveWithoutId(saved);
        if(!saved.getBoolean("IsClone") || !saved.hasUUID("CP9CloneMaster")
                || !saved.getUUID("CP9CloneMaster").equals(boss.getUUID())){
            h.fail("Water illusion lost its original boss identity in saved NBT");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp9_paket2")
    public static void savedCloneReattachesAndPrimesBossUberAttack(GameTestHelper h){
        WaterGuardian boss=h.spawn(AMEntities.WATER_GUARDIAN.get(),B);
        WaterGuardian original=h.spawn(AMEntities.WATER_GUARDIAN.get(),B.east(2));
        original.setMaster(boss);
        CompoundTag saved=new CompoundTag();
        original.saveWithoutId(saved);
        original.discard();
        WaterGuardian restored=h.spawn(AMEntities.WATER_GUARDIAN.get(),B.east(2));
        restored.readAdditionalSaveData(saved);
        h.runAfterDelay(4,()->{
            if(!restored.isAlive() || !boss.hasClones()){
                h.fail("Reloaded Water Guardian clone never reattached to its boss");
                return;
            }
            restored.hurt(h.getLevel().damageSources().generic(),1);
            if(!boss.hasUberSpinReady()){
                h.fail("Attacking a restored clone lost the historical Uber Spin phase");
                return;
            }
            h.succeed();
        });
    }

    @GameTest(template="empty",batch="eclipse_cp9_paket2")
    public static void airGuardianRewardIsFunctionalSledNotDummyItem(GameTestHelper h){
        if(!(AMItems.AIR_SLED.get() instanceof EclipseAirSledItem)
           || AMEntities.AIR_SLED.get()==null){
            h.fail("Air Guardian rare equipment drop lacks the real CP12 Air Sled item/entity");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.292")!=1:raise RuntimeError("CP9 v2.93 needs v2.92")
props.write_text(v.replace("mod_version=1.5.0-restored.292",
                            "mod_version=1.5.0-restored.293",1),encoding="utf-8")
print("CP9 Paket 2 v2.93: three Forge GameTests DEFINED; 0 executed")
