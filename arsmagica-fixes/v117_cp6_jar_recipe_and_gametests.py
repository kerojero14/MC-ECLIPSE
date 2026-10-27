#!/usr/bin/env python3
"""CP6 v1.17 – original historical Jar recipe and in-world entity/Jar/Lure tests.
All GameTests are source-only until Forge Java17 executes them.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v117_cp6_jar_recipe_and_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/flicker_jar.json"
recipe.parent.mkdir(parents=True,exist_ok=True)
if recipe.exists():raise RuntimeError("original flicker_jar recipe already present")
# AMRecipes, bytecode 7266..7344: NWN / G G /  G, W=magicWall,
# N=nuggetGold, G=paneGlassColorless. No invented recipe ingredients.
recipe.write_text(json.dumps({
    "type":"minecraft:crafting_shaped",
    "pattern":["NWN","G G"," G "],
    "key":{
        "N":{"item":"minecraft:gold_nugget"},
        "W":{"item":"arsmagicalegacy:magic_wall"},
        "G":{"item":"minecraft:glass_pane"}
    },
    "result":{"item":"arsmagicalegacy:flicker_jar","count":1}
},indent=2)+"\n",encoding="utf-8")
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6RealFlickersGameTests.java"
test.parent.mkdir(parents=True,exist_ok=True)
if test.exists():raise RuntimeError("CP6 Flicker GameTests duplicated")
test.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6RealFlickersGameTests {
    private static final BlockPos ORIGIN=new BlockPos(2,2,2);
    private static EclipseFlickerEntity flicker(GameTestHelper h,String affinity){
        var entity=AMEntities.ECLIPSE_FLICKER.get().create(h.getLevel());
        if(entity==null)throw new IllegalStateException("Registered Flicker failed create");
        entity.setFlickerAffinity(affinity);
        var pos=h.absolutePos(ORIGIN);
        entity.moveTo(pos.getX()+.5,pos.getY()+1.5,pos.getZ()+.5,0,0);
        return entity;
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void originalAffinityWeightsAndTotal(GameTestHelper h){
        int sum=0;
        for(int weight:EclipseFlickerAffinity.WEIGHTS)sum+=weight;
        if(sum!=310 || EclipseFlickerAffinity.WEIGHTS.length!=10
             ||!EclipseFlickerAffinity.valid("ender")
             ||EclipseFlickerAffinity.valid("fictional")){
            h.fail("Original ten Flicker affinity weights invalid");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void emptyAndFilledJarHaveDifferentState(GameTestHelper h){
        ItemStack empty=new ItemStack(AMItems.ECLIPSE_FLICKER_JAR.get());
        ItemStack filled=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"fire");
        if(!EclipseFlickerJarItem.isEmptyJar(empty)
           ||EclipseFlickerJarItem.isEmptyJar(filled)
           ||!"fire".equals(EclipseFlickerJarItem.affinity(filled))){
            h.fail("Jar affinity NBT mismatch");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void invalidAffinityCannotCreateFilledJar(GameTestHelper h){
        if(!EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"invalid").isEmpty()){
            h.fail("Illegal Jar affinity accepted");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void flickerAffinitySurvivesEntityNbt(GameTestHelper h){
        var first=flicker(h,"water");
        CompoundTag tag=new CompoundTag();
        first.saveWithoutId(tag);
        var loaded=flicker(h,"air");
        loaded.load(tag);
        if(!"water".equals(loaded.getFlickerAffinity())){
            h.fail("Actual Flicker affinity lost on entity NBT roundtrip");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void lureRefusesToCreateFilledJarWithoutEmptyJar(GameTestHelper h){
        h.setBlock(ORIGIN.north(),Blocks.CHEST);
        var entity=flicker(h,"air");
        h.getLevel().addFreshEntity(entity);
        if(FlickerLureBlockEntity.captureNearby(h.getLevel(),h.absolutePos(ORIGIN))
           ||!entity.isAlive()){
            h.fail("Lure captured Flicker without empty Jar");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void lureConvertsOneRealEmptyJarInAdjacentChest(GameTestHelper h){
        h.setBlock(ORIGIN.north(),Blocks.CHEST);
        var inv=h.getBlockEntity(ORIGIN.north()).getCapability(
                    ForgeCapabilities.ITEM_HANDLER,Direction.SOUTH).orElse(null);
        if(inv==null){h.fail("Chest lacks Forge IItemHandler");return;}
        ItemStack original=new ItemStack(AMItems.ECLIPSE_FLICKER_JAR.get());
        if(!inv.insertItem(0,original,false).isEmpty()){
            h.fail("Failed to prepare empty jar in chest");return;
        }
        var entity=flicker(h,"nature");
        h.getLevel().addFreshEntity(entity);
        if(!FlickerLureBlockEntity.captureNearby(h.getLevel(),h.absolutePos(ORIGIN))
           ||entity.isAlive()
           ||!"nature".equals(EclipseFlickerJarItem.affinity(inv.getStackInSlot(0)))){
            h.fail("Lure failed real 1:1 empty-to-filled Jar conversion");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_real_flickers")
    public static void lureDoesNotCaptureWithOnlyUnrelatedItems(GameTestHelper h){
        h.setBlock(ORIGIN.north(),Blocks.CHEST);
        var inv=h.getBlockEntity(ORIGIN.north()).getCapability(
                    ForgeCapabilities.ITEM_HANDLER,Direction.SOUTH).orElse(null);
        if(inv==null || !inv.insertItem(0,new ItemStack(Items.DIAMOND),false).isEmpty()){
            h.fail("Could not prepare test inventory");return;
        }
        var entity=flicker(h,"ender");
        h.getLevel().addFreshEntity(entity);
        if(FlickerLureBlockEntity.captureNearby(h.getLevel(),h.absolutePos(ORIGIN))
           ||!entity.isAlive() ||inv.getStackInSlot(0).getItem()!=Items.DIAMOND){
            h.fail("Unrelated inventories must not capture or mutate Flickers");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
v=root/"gradle.properties"
s=v.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.116")!=1:raise RuntimeError("v1.17 follows v1.16")
v.write_text(s.replace("mod_version=1.5.0-restored.116","mod_version=1.5.0-restored.117"),encoding="utf-8")
print("PASS CP6 v1.17: exact historic Jar recipe, seven Forge GameTests in Java source (NOT executed)")
