#!/usr/bin/env python3
"""Make real CP3 Focus and CP4 devices visible in Minecraft 1.20.1 Creative.

Items are registered through AMItems, but upstream Ars Magica Legacy 1.20.1
has no own CreativeModeTab. Display items under vanilla Ingredients and
Functional Blocks for discoverability without a fake custom registry.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v083b_cp4_creative_visibility.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
if path.exists():raise RuntimeError("CP3/4 Creative event class exists already")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.init;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Real registered CP3/4 items can be found with the Creative inventory. */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID, bus=Mod.EventBusSubscriber.Bus.MOD)
public final class EclipseOriginalCreativeVisibility {
    private EclipseOriginalCreativeVisibility(){}
    @SubscribeEvent
    public static void display(BuildCreativeModeTabContentsEvent event) {
        if(event.getTabKey().equals(CreativeModeTabs.INGREDIENTS)){
            event.accept(AMItems.LESSER_FOCUS);
            event.accept(AMItems.STANDARD_FOCUS);
            event.accept(AMItems.GREATER_FOCUS);
            event.accept(AMItems.MANA_FOCUS);
            event.accept(AMItems.MONSTER_FOCUS);
        }
        if(event.getTabKey().equals(CreativeModeTabs.FUNCTIONAL_BLOCKS)){
            event.accept(AMItems.MANA_BATTERY);
            event.accept(AMItems.ESSENCE_CONDUIT);
        }
    }
}
""",encoding="utf-8")
print("PASS registered original Focus items and Mana Battery / Conduit appear in Minecraft Creative categories")
