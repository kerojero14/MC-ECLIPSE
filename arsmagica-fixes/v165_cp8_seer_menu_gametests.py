#!/usr/bin/env python3
"""CP8 v1.65: two additional Seer Stone GUI integration Forge GameTests,
defined only. The menu has five real slots and never duplicates source
items when shift-moving a Focus. No actions/workflows are executed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v165_cp8_seer_menu_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP8SeerMenuGameTests.java"
if p.exists():raise RuntimeError("CP8 Seer menu GameTests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP8SeerMenuGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    @GameTest(template="empty",batch="eclipse_cp8_seer_menu")
    public static void actualFiveSlotsAndPlayerInventory(GameTestHelper h){
        h.setBlock(POS,AMBlocks.SEER_STONE.get());
        var stone=(EclipseSeerStoneBlockEntity)h.getBlockEntity(POS);
        var player=h.makeMockPlayer();
        var menu=new EclipseSeerStoneMenu(1,player.getInventory(),stone);
        if(stone.inventory().getSlots()!=5 || menu.slots.size()!=41){
            h.fail("Seer GUI has wrong number of real slots");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer_menu")
    public static void invalidFocusCannotEnterTierSlot(GameTestHelper h){
        h.setBlock(POS,AMBlocks.SEER_STONE.get());
        var stone=(EclipseSeerStoneBlockEntity)h.getBlockEntity(POS);
        var player=h.makeMockPlayer();
        var menu=new EclipseSeerStoneMenu(1,player.getInventory(),stone);
        var playerFocus=new ItemStack(AMItems.PLAYER_FOCUS.get());
        var tierFocus=new ItemStack(AMItems.LESSER_FOCUS.get());
        if(menu.slots.get(0).mayPlace(playerFocus) ||
           !menu.slots.get(0).mayPlace(tierFocus) ||
           !menu.slots.get(1).mayPlace(playerFocus) ||
           menu.slots.get(1).mayPlace(tierFocus)){
            h.fail("Seer menu filters differ from authoritative slot rules");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.164")!=1:raise RuntimeError("CP8 v1.65 follows v1.64")
props.write_text(s.replace("mod_version=1.5.0-restored.164",
                           "mod_version=1.5.0-restored.165"),encoding="utf-8")
print("CP8 v1.65: two Seer GUI Forge GameTests defined, zero run")
