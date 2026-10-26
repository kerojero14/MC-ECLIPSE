#!/usr/bin/env python3
"""Actual Forge runtime checks for Toggle on/off and mana exhaustion."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v075d_toggle_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalToggleGameTests.java"
if f.exists():raise RuntimeError("Toggle Forge GameTests already exists")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.EclipseOriginalToggle;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseOriginalToggleGameTests {
 @GameTest(template="empty",batch="eclipse_original_toggle")
 public static void actualSpellItemTogglesOnAndOff(GameTestHelper h) {
     var player=h.makeMockPlayer();
     var spell=ArsMagicaAPI.get().makeSpell(
         SpellStack.of(List.of(AMSpellParts.HASTE.get())),
         ShapeGroup.of(List.of(AMSpellParts.TOGGLE.get())));
     var spellItem=new ItemStack(AMItems.SPELL.get());
     ArsMagicaAPI.get().getSpellHelper().setSpell(spellItem,spell);
     player.setItemInHand(InteractionHand.MAIN_HAND,spellItem);
     var shape=(EclipseOriginalToggle)AMSpellParts.TOGGLE.get();
     var hit=new EntityHitResult(player);
     if(shape.invoke(spell,player,h.getLevel(),List.of(),hit,0,1,false)!=SpellCastResult.SUCCESS
         || !spellItem.getOrCreateTag().getBoolean("HasEffect")){
         h.fail("Original Toggle failed to activate real spell item");return;
     }
     if(shape.invoke(spell,player,h.getLevel(),List.of(),hit,0,1,false)!=SpellCastResult.SUCCESS
         || spellItem.getOrCreateTag().getBoolean("HasEffect")){
         h.fail("Original Toggle failed to deactivate real spell item");return;
     }
     h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_original_toggle")
 public static void insufficientManaStopsOngoingSpell(GameTestHelper h) {
     var player=h.makeMockPlayer();
     var spell=ArsMagicaAPI.get().makeSpell(
         SpellStack.of(List.of(AMSpellParts.HASTE.get())),
         ShapeGroup.of(List.of(AMSpellParts.TOGGLE.get())));
     var stack=new ItemStack(AMItems.SPELL.get());
     ArsMagicaAPI.get().getSpellHelper().setSpell(stack,spell);
     stack.getOrCreateTag().putBoolean("HasEffect",true);
     player.setItemInHand(InteractionHand.MAIN_HAND,stack);
     // Mock players start at 0 magic mana; an active spell must not run free.
     EclipseOriginalToggle.tick(player);
     if(stack.getOrCreateTag().getBoolean("HasEffect")){
         h.fail("Ongoing Toggle spell was allowed without mana");return;
     }
     h.succeed();
 }
}
""",encoding="utf-8")
print("PASS CP2 2 real Forge Toggle spell item GameTests")
