#!/usr/bin/env python3
"""v0.60 Forge GameTests: original Keystone programming, named presets, no free runes."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v060_keystone_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneEditorGameTests.java"
if p.exists():raise RuntimeError("Duplicate v0.60 GameTest")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseKeystoneEditorGameTests {
    @GameTest(template="empty",batch="eclipse_restoration")
    public static void requiresActuallyOwnedRuneStacks(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        var key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        int[] colors={DyeColor.WHITE.getId(),DyeColor.WHITE.getId(),DyeColor.RED.getId()};
        if(EclipseKeystoneItem.program(key,player,colors)){
            helper.fail("Keystone created free runes from empty inventory");return;
        }
        player.getInventory().setItem(0,
                new ItemStack(ColoredRuneItem.byColor(DyeColor.WHITE),1));
        player.getInventory().setItem(1,
                new ItemStack(ColoredRuneItem.byColor(DyeColor.RED),1));
        if(EclipseKeystoneItem.program(key,player,colors)){
            helper.fail("Double WHITE requirement bypassed by one rune");return;
        }
        player.getInventory().setItem(0,
                new ItemStack(ColoredRuneItem.byColor(DyeColor.WHITE),2));
        if(!EclipseKeystoneItem.program(key,player,colors)
                || EclipseKeystoneItem.getKey(key)==0L){
            helper.fail("Real three runes did not program Keystone");return;
        }
        helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_restoration")
    public static void namedPresetsSurviveStackSaveReload(GameTestHelper helper) {
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        int[] home={1,2,3}, mine={4,5,6};
        if(!EclipseKeystoneItem.saveCombination(key,"Home",home)
                || !EclipseKeystoneItem.saveCombination(key,"Mine",mine)
                || !EclipseKeystoneItem.saveCombination(key,"Home",mine)
                || EclipseKeystoneItem.numCombinations(key)!=2){
            helper.fail("Named combination add/update did not match original semantics");return;
        }
        ItemStack restored=ItemStack.of(key.save(new CompoundTag()));
        var updated=EclipseKeystoneItem.getCombination(restored,0);
        if(updated==null || !"Home".equals(updated.name())
                || !java.util.Arrays.equals(updated.colors(),mine)
                || !EclipseKeystoneItem.deleteCombination(restored,0)
                || EclipseKeystoneItem.numCombinations(restored)!=1){
            helper.fail("Preset lost after NBT reload or deletion failed");return;
        }
        if(EclipseKeystoneItem.getCombination(restored,0)==null
                || !"Mine".equals(EclipseKeystoneItem.getCombination(restored,0).name())){
            helper.fail("Deleted preset shifted the wrong name");return;
        }
        helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_restoration")
    public static void unsafePresetNamesAndColorsRejected(GameTestHelper helper) {
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        if(EclipseKeystoneItem.saveCombination(key," ",new int[]{1,2,3})
                || EclipseKeystoneItem.saveCombination(key,
                        "TooLongCombinationNameOver24",new int[]{1,2,3})
                || EclipseKeystoneItem.saveCombination(key,"Invalid",new int[]{1,2,16})
                || EclipseKeystoneItem.saveCombination(key,"Missing",new int[]{1,2})
                || EclipseKeystoneItem.numCombinations(key)!=0){
            helper.fail("Corrupt preset accepted");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.60 three in-world Forge GameTests declared")
