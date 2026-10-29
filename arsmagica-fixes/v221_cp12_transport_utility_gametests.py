#!/usr/bin/env python3
"""CP12 v2.21 – eight Forge GameTests for actual Air Sled/Broom/Slipstream.

These are Java @GameTest definitions only; no test has been executed
against Forge 47.4.10. Tests use real registered entities, existing
Broom 10-slot inventory and player-chest item transactions. No fake
test-only entity registration or dummy machines.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v221_cp12_transport_utility_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12TransportGameTests.java"
if p.exists():raise RuntimeError("CP12 transport game tests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP12TransportGameTests {
    private static final BlockPos P=new BlockPos(2,3,2);

    @GameTest(template="empty",batch="eclipse_cp12_air_sled")
    public static void airSledIsRealRideableEntityWithOriginalHealth(GameTestHelper h){
        var sled=h.spawn(AMEntities.AIR_SLED.get(),P);
        if(sled.getMaxHealth()!=10f
           ||!sled.getType().equals(AMEntities.AIR_SLED.get())
           ||new ItemStack(AMItems.AIR_SLED.get()).isEmpty()){
            h.fail("Air Sled missing entity attributes/item");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_air_sled")
    public static void airSledCanBeDrivenByOnePlayer(GameTestHelper h){
        var sled=h.spawn(AMEntities.AIR_SLED.get(),P);
        var pilot=h.makeMockPlayer();
        pilot.moveTo(sled.getX(),sled.getY(),sled.getZ());
        if(!pilot.startRiding(sled)||sled.getControllingPassenger()!=pilot){
            h.fail("Air Sled failed to mount/control a player");return;
        }
        pilot.zza=1f;
        sled.travel(Vec3.ZERO);
        if(sled.getDeltaMovement().horizontalDistanceSqr()<=0d
            ||sled.getDeltaMovement().horizontalDistanceSqr()>1d){
            h.fail("Air Sled not moving forward under rider input / velocity uncapped");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_air_sled")
    public static void originalAirSledNeverBreaksFromNormalDamage(GameTestHelper h){
        var sled=h.spawn(AMEntities.AIR_SLED.get(),P);
        if(sled.hurt(sled.damageSources().generic(),100f)||!sled.isAlive()){
            h.fail("Original Air Sled became destructible and may lose ride item");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_air_sled")
    public static void airSledSoulboundNBTPersistsAcrossWorldSave(GameTestHelper h){
        var sled=h.spawn(AMEntities.AIR_SLED.get(),P);
        ItemStack original=new ItemStack(AMItems.AIR_SLED.get());
        original.getOrCreateTag().putBoolean("cp11Soulbound",true);
        sled.fromItemStack(original);
        CompoundTag persisted=new CompoundTag();
        sled.saveWithoutId(persisted);
        if(!persisted.getBoolean("cp12Soulbound")){
            h.fail("Soulbound Air Guardian hoverball lost NBT before retrieval");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_broom")
    public static void magicBroomHasTenRealPersistentInventorySlots(GameTestHelper h){
        var broom=h.spawn(AMEntities.MAGIC_BROOM.get(),P);
        broom.configureChest(h.absolutePos(P.east(1)),h.makeMockPlayer().getUUID());
        broom.broomInventory().setItem(5,new ItemStack(Items.DIAMOND,13));
        CompoundTag data=new CompoundTag();
        broom.saveWithoutId(data);
        if(data.getList("cp12BroomInventory",10).size()!=1
           ||broom.broomInventory().getContainerSize()!=10
           ||!data.contains("cp12ChestPos")
           ||!data.hasUUID("cp12Owner")){
            h.fail("Original 10-slot broom inventory, binding or owner failed to save");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_broom")
    public static void magicBroomPicksUpDroppedItemsWithoutDuplicating(GameTestHelper h){
        var broom=h.spawn(AMEntities.MAGIC_BROOM.get(),P);
        var drop=new ItemEntity(h.getLevel(),broom.getX()+1d,
            broom.getY(),broom.getZ(),new ItemStack(Items.EMERALD,14));
        h.getLevel().addFreshEntity(drop);
        if(!broom.collect(drop)||!drop.isRemoved()
           ||broom.broomInventory().getItem(0).getCount()!=14){
            h.fail("Real broom pickup lost/duplicated original item count");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_broom")
    public static void broomDepositsActualItemsIntoChest(GameTestHelper h){
        h.setBlock(P.east(2),Blocks.CHEST);
        var broom=h.spawn(AMEntities.MAGIC_BROOM.get(),P);
        broom.configureChest(h.absolutePos(P.east(2)),h.makeMockPlayer().getUUID());
        broom.broomInventory().setItem(0,new ItemStack(Items.DIAMOND,12));
        int moved=broom.depositOnce();
        var chest=(ChestBlockEntity)h.getBlockEntity(P.east(2));
        int total=0;
        for(int slot=0;slot<chest.getContainerSize();slot++)
            if(chest.getItem(slot).is(Items.DIAMOND))
                total+=chest.getItem(slot).getCount();
        if(moved!=12||total!=12||!broom.broomInventory().getItem(0).isEmpty()){
            h.fail("Broom did not deposit exactly one real stack in chest");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_slipstream")
    public static void slipstreamIsRegisteredLiveBlockEntity(GameTestHelper h){
        h.setBlock(P,AMBlocks.SLIPSTREAM_GENERATOR.get());
        if(!(h.getBlockEntity(P) instanceof EclipseSlipstreamGeneratorBlockEntity lift)
            ||lift.fractionalFuel()!=0d
            ||EclipseSlipstreamGeneratorBlockEntity.EFFECT_HEIGHT!=50
            ||EclipseSlipstreamGeneratorBlockEntity.ETHERIUM_COST_PER_PLAYER_TICK!=.25d){
            h.fail("Missing real Etherium-powered original 50-block Slipstream Generator");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.220")!=1:raise RuntimeError("CP12 v2.21 follows v2.20")
props.write_text(s.replace("mod_version=1.5.0-restored.220","mod_version=1.5.0-restored.221"),encoding="utf-8")
print("CP12 v2.21 eight Forge GameTests DEFINED for Air Sled, Broom original 10-slot storage/deposit and Etherium Slipstream – 0 executed")
