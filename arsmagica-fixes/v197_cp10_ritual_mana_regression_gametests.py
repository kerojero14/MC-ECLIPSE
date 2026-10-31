#!/usr/bin/env python3
"""CP10 v1.97: seven additional Forge GameTests to exercise Watery Grave,
real ManaElemental mana persistence and Rift ritual safety.

All seven are DEFINED ONLY. Nothing in this script or its source gate
should be reported as actual Forge GameTest success until a real run.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v197_cp10_ritual_mana_regression_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP10CompletionGameTests.java"
if p.exists():raise RuntimeError("CP10 duplicate completion GameTests")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseOriginalElemental;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.rift.EclipsePortalBoundRiftContainer;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.RiftHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.EclipseRiftCorruptionRitual;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.UUID;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP10CompletionGameTests {
    private static final BlockPos B=new BlockPos(2,3,2);

    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void waterElementalActualWateryGraveNotFakeSlow(GameTestHelper h){
        var mob=h.spawn(AMEntities.WATER_ELEMENTAL.get(),B);
        var victim=h.spawn(EntityType.ZOMBIE,B.east(1));
        if(!mob.doHurtTarget(victim)){
            h.fail("Water Elemental could not hit victim");return;
        }
        if(!victim.hasEffect(AMMobEffects.WATERY_GRAVE.get())){
            h.fail("Historical Watery Grave not applied");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void manaElementalHasInitializedActualCapability(GameTestHelper h){
        var mob=h.spawn(AMEntities.MANA_ELEMENTAL.get(),B);
        mob.aiStep();
        var helper=ArsMagicaAPI.get().getManaHelper();
        if(helper.getMana(mob)!=300f || helper.getMaxMana(mob)!=300f){
            h.fail("Mana Elemental born with zero/unregistered ManaHelper");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void manaElementalSavesActualManaNotFreeRefill(GameTestHelper h){
        var mob=h.spawn(AMEntities.MANA_ELEMENTAL.get(),B);
        mob.aiStep();
        var helper=ArsMagicaAPI.get().getManaHelper();
        helper.setMana(mob,42f);
        CompoundTag tag=new CompoundTag();
        mob.saveWithoutId(tag);
        if(Math.abs(tag.getFloat("cp10ManaSnapshot")-42f)>0.01f){
            h.fail("Mana Elemental save failed or reset mana to full");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void manaElementalDiesAfterManaDepletion(GameTestHelper h){
        var mob=h.spawn(AMEntities.MANA_ELEMENTAL.get(),B);
        mob.aiStep();
        ArsMagicaAPI.get().getManaHelper().setMana(mob,0);
        mob.aiStep();
        if(mob.isAlive()){
            h.fail("Mana Elemental can live without its original mana");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void riftPortalContainerRejectsMissingEntity(GameTestHelper h){
        var handler=new RiftHelper.RiftHolder();
        var container=new EclipsePortalBoundRiftContainer(handler,
            UUID.fromString("feebcafe-0000-4000-8000-000000000000"));
        if(container.stillValid(h.makeMockPlayer())){
            h.fail("Rift container remained usable after portal removed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void riftSpawnerWithoutExactRitualIsSafe(GameTestHelper h){
        h.setBlock(B,Blocks.SPAWNER);
        BlockPos world=h.absolutePos(B);
        if(EclipseRiftCorruptionRitual.convert(h.getLevel(),world)
            ||!h.getLevel().getBlockState(world).is(Blocks.SPAWNER)){
            h.fail("Rift destroyed a vanilla spawner without ritual");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10_acceptance")
    public static void inertSpawnerIsRealPlaceableBlockItem(GameTestHelper h){
        ItemStack item=new ItemStack(AMItems.INERT_SPAWNER.get());
        if(item.isEmpty() ||item.getItem()!=AMBlocks.INERT_SPAWNER.get().asItem()
            ||EclipseRiftCorruptionRitual.chalkCount()!=16
            ||EclipseRiftCorruptionRitual.candleCount()!=4){
            h.fail("Inert Spawner is not a real block or corruption structure drifted");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.196")!=1:raise RuntimeError("CP10 v1.97 follows v1.96")
props.write_text(s.replace("mod_version=1.5.0-restored.196","mod_version=1.5.0-restored.197"),encoding="utf-8")
print("CP10 v1.97 seven new Forge GameTests DEFINED, none executed; 13 total CP10")
