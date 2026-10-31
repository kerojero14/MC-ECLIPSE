#!/usr/bin/env python3
"""CP8 v1.57 – define four Forge GameTests for Focus target semantics and
Staff NBT integrity. NOT EXECUTED. Source-only until Forge build allowed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v157_cp8_focus_staff_regression_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP8FocusStaffGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("Duplicate CP8 GameTest class")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseSpellStaffItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.Spell;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP8FocusStaffGameTests {
    @GameTest(template="empty",batch="eclipse_cp8_focus_staff")
    public static void focusMatchesCorrectTargetClasses(GameTestHelper h){
        var player=h.makeMockPlayer();
        var cow=new Cow(EntityType.COW,h.getLevel());
        var zombie=new Zombie(EntityType.ZOMBIE,h.getLevel());
        var item=new ItemEntity(h.getLevel(),2.5,2.5,2.5,new ItemStack(Items.APPLE));
        boolean ok=
            EclipseAuxFocusItem.matches(new ItemStack(AMItems.PLAYER_FOCUS.get()),player)
            && !EclipseAuxFocusItem.matches(new ItemStack(AMItems.PLAYER_FOCUS.get()),cow)
            && EclipseAuxFocusItem.matches(new ItemStack(AMItems.CREATURE_FOCUS.get()),cow)
            && EclipseAuxFocusItem.matches(new ItemStack(AMItems.ITEM_FOCUS.get()),item)
            && !EclipseAuxFocusItem.matches(new ItemStack(AMItems.ITEM_FOCUS.get()),player)
            && EclipseAuxFocusItem.matches(new ItemStack(AMItems.MONSTER_FOCUS.get()),zombie)
            && !EclipseAuxFocusItem.matches(new ItemStack(AMItems.MONSTER_FOCUS.get()),cow);
        if(!ok){h.fail("Original Focus target class filters do not match entity classes");return;}
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_focus_staff")
    public static void machineFociDoNotAcceptEntities(GameTestHelper h){
        var player=h.makeMockPlayer();
        if(EclipseAuxFocusItem.matches(new ItemStack(AMItems.CHARGE_FOCUS.get()),player)
            || EclipseAuxFocusItem.matches(new ItemStack(AMItems.MANA_FOCUS.get()),player)){
            h.fail("Machine Focus behaved like an entity-target filter");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_focus_staff")
    public static void uninitializedStaffHasNoFreeCharge(GameTestHelper h){
        var staff=(EclipseSpellStaffItem)AMItems.SPELL_STAFF_LESSER.get();
        var fresh=new ItemStack(staff);
        if(staff.charge(fresh)!=0f){
            h.fail("Fresh staff created magical charge without real payment");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_focus_staff")
    public static void staffSpellRoundtripAndNoDuplicate(GameTestHelper h){
        var staff=(EclipseSpellStaffItem)AMItems.SPELL_STAFF_STANDARD.get();
        var staffStack=new ItemStack(staff);
        var original=new ItemStack(AMItems.SPELL.get());
        var spell=Spell.of(SpellStack.of(AMSpellParts.HEAL.get()),
                           ShapeGroup.of(AMSpellParts.TOUCH.get()));
        var helper=ArsMagicaAPI.get().getSpellHelper();
        helper.setSpell(original,spell);
        if(!staff.bind(staffStack,original) || original.getCount()!=1){
            h.fail("Staff did not bind a real spell without consuming it");return;
        }
        var embedded=staff.storedSpell(staffStack);
        if(embedded.isEmpty() || !helper.getSpell(embedded).isValid()){
            h.fail("Staff spell NBT did not survive item reconstruction");return;
        }
        embedded.shrink(1);
        if(staff.storedSpell(staffStack).isEmpty()){
            h.fail("Staff exposes a mutable/shared original Spell ItemStack");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.156")!=1:raise RuntimeError("CP8 v1.57 follows v1.56")
props.write_text(s.replace("mod_version=1.5.0-restored.156",
                           "mod_version=1.5.0-restored.157"),encoding="utf-8")
print("CP8 v1.57 defined 4 new Focus/Staff Forge GameTests. ZERO executed.")
