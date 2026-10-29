#!/usr/bin/env python3
"""CP10 v2.01 – five Forge GameTests for restored mage faction/NPC combat.
Defined, NOT run. All source CP10 tests 6+7+5 = 18.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v201_cp10_mage_faction_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP10MageGameTests.java"
if p.exists():raise RuntimeError("CP10 Mage GameTests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP10MageGameTests {
    private static final BlockPos B=new BlockPos(2,3,2);

    @GameTest(template="empty",batch="eclipse_cp10_mages")
    public static void originalMageSeparateFactionsAndStats(GameTestHelper h){
        var light=h.spawn(AMEntities.LIGHT_MAGE.get(),B);
        var dark=h.spawn(AMEntities.DARK_MAGE.get(),B.east(2));
        if(light.isDarkMage()||!dark.isDarkMage()
           ||light.getMaxHealth()!=22f||dark.getMaxHealth()!=20f
           ||light.getAttributeValue(Attributes.ARMOR)!=1d
           ||dark.getAttributeValue(Attributes.ARMOR)!=5d){
            h.fail("Original Light/Dark Mage factions/health/armor mismatched");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp10_mages")
    public static void darkMageDealsRealServerAttack(GameTestHelper h){
        var dark=h.spawn(AMEntities.DARK_MAGE.get(),B);
        var victim=h.spawn(EntityType.ZOMBIE,B.east(2));
        float hp=victim.getHealth();
        dark.performRangedAttack(victim,1f);
        if(victim.getHealth()>=hp){
            h.fail("Dark Mage only animates instead of dealing real server damage");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp10_mages")
    public static void lightMageActuallyFightsDarkMage(GameTestHelper h){
        var light=h.spawn(AMEntities.LIGHT_MAGE.get(),B);
        var enemy=h.spawn(AMEntities.DARK_MAGE.get(),B.east(2));
        float hp=enemy.getHealth();
        light.performRangedAttack(enemy,1f);
        if(enemy.getHealth()>=hp){
            h.fail("Light Mage fails to damage Dark Mage faction");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp10_mages")
    public static void mageVillagerHasRealArsMagicaTrades(GameTestHelper h){
        var mage=h.spawn(AMEntities.MAGE_VILLAGER.get(),B);
        boolean parchment=mage.getOffers().stream().anyMatch(offer->
            offer.getResult().is(AMItems.SPELL_PARCHMENT.get()));
        if(!parchment){
            h.fail("Mage Villager missing original-oriented Spell Parchment trade");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp10_mages")
    public static void mageSkinAndTierPersistToNBT(GameTestHelper h){
        var mage=h.spawn(AMEntities.LIGHT_MAGE.get(),B);
        CompoundTag tag=new CompoundTag();
        mage.saveWithoutId(tag);
        if(mage.skin()<1||mage.skin()>12
            ||tag.getInt("cp10MageSkin")!=mage.skin()
            ||tag.getInt("cp10MageBookTier")!=mage.bookTier()){
            h.fail("Mage original texture/tier lost on NBT write");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.200")!=1:raise RuntimeError("CP10 v2.01 needs v2.00")
props.write_text(s.replace("mod_version=1.5.0-restored.200","mod_version=1.5.0-restored.201"),encoding="utf-8")
print("CP10 v2.01 5 Mage Forge GameTests defined, 0 executed; total CP10 18")
