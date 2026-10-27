#!/usr/bin/env python3
"""CP6 v1.13: in-world checks for the real, one-slot Habitat operator inventory."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v113b_cp6_habitat_inventory_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatSlotGameTests.java"
if out.exists():raise RuntimeError("duplicate CP6 habitat slot tests")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.common.capabilities.ForgeCapabilities;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6HabitatSlotGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static FlickerHabitatBlockEntity place(GameTestHelper h) {
        h.setBlock(POS,AMBlocks.FLICKER_HABITAT.get());
        var be=h.getBlockEntity(POS);
        if(!(be instanceof FlickerHabitatBlockEntity habitat))
            throw new IllegalStateException("Expected real Flicker Habitat block entity");
        return habitat;
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_inventory")
    public static void habitatHasExactlyOneRealItemSlot(GameTestHelper h) {
        var habitat=place(h);
        var handler=habitat.getCapability(ForgeCapabilities.ITEM_HANDLER).orElse(null);
        if(handler==null || handler.getSlots()!=1 || handler.getSlotLimit(0)!=1) {
            h.fail("Historical Habitat must expose exactly one stack-size-one slot");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_inventory")
    public static void habitatRejectsNonFlickerFocus(GameTestHelper h) {
        var handler=place(h).getOriginalOperatorSlot();
        var rejected=handler.insertItem(0,new ItemStack(Items.DIAMOND),false);
        if(rejected.getCount()!=1 || !handler.getStackInSlot(0).isEmpty()) {
            h.fail("Habitat accepted a random non-Flicker item");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_inventory")
    public static void singleSlotCanExtractInstalledFocus(GameTestHelper h) {
        var handler=place(h).getOriginalOperatorSlot();
        ItemStack focus=new ItemStack(ForgeRegistries.ITEMS.getValue(new ResourceLocation("arsmagicalegacy","flicker_focus")));
        ItemStack overflow=handler.insertItem(0,focus,false);
        ItemStack extracted=handler.extractItem(0,1,false);
        if(!overflow.isEmpty() || extracted.isEmpty()
          ||!handler.getStackInSlot(0).isEmpty()) {
            h.fail("Installed Flicker Focus must be removable without duplication");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_inventory")
    public static void focusPersistsThroughBlockEntityNbt(GameTestHelper h) {
        var first=place(h);
        var item=new ItemStack(ForgeRegistries.ITEMS.getValue(new ResourceLocation("arsmagicalegacy","flicker_focus")));
        item.getOrCreateTag().putInt("eclipse_flicker_operator",5);
        if(!first.getOriginalOperatorSlot().insertItem(0,item,false).isEmpty()){
            h.fail("Could not insert valid focus");return;
        }
        CompoundTag saved=first.saveWithFullMetadata();
        var restored=new FlickerHabitatBlockEntity(h.absolutePos(POS),first.getBlockState());
        restored.load(saved);
        ItemStack actual=restored.getOriginalOperatorSlot().getStackInSlot(0);
        if(actual.isEmpty() || actual.getOrCreateTag().getInt("eclipse_flicker_operator")!=5){
            h.fail("Habitat lost focus or operator NBT across save/load");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("4 CP6 Habitat single-slot Forge GameTests staged, not executed")
