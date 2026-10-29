#!/usr/bin/env python3
"""CP9 v1.81 – six additional Forge GameTests for actual boss AI and
original functional Guardian reward mechanics. DEFINED, never run.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v181_cp9_guardian_combat_loot_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP9BossCompletionGameTests.java"
if p.exists():raise RuntimeError("CP9 boss completion GameTests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.WaterGuardian;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLifeWardItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLightningCharmItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP9BossCompletionGameTests {
    private static final BlockPos B=new BlockPos(3,3,3);

    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void lifeGuardianVulnerableWithoutMinions(GameTestHelper h){
        var boss=h.spawn(AMEntities.LIFE_GUARDIAN.get(),B);
        float hp=boss.getHealth();
        boss.hurt(h.getLevel().damageSources().generic(),3);
        if(boss.getHealth()>=hp){
            h.fail("Life Guardian cannot be damaged after minions disappear");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void lifeGuardianProtectedWhileMinionAlive(GameTestHelper h){
        var boss=h.spawn(AMEntities.LIFE_GUARDIAN.get(),B);
        var minion=h.spawn(EntityType.ZOMBIE,B.east(2));
        boss.minions.add(minion);
        float hp=boss.getHealth();
        boss.hurt(h.getLevel().damageSources().generic(),3);
        if(boss.getHealth()<hp){
            h.fail("Living minion failed to protect Life Guardian");return;
        }
        boss.minions.clear();
        boss.hurt(h.getLevel().damageSources().generic(),3);
        if(boss.getHealth()>=hp){
            h.fail("Life Guardian did not become vulnerable once minions removed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void waterCloneHitTriggersUberSpin(GameTestHelper h){
        WaterGuardian boss=h.spawn(AMEntities.WATER_GUARDIAN.get(),B);
        WaterGuardian clone=h.spawn(AMEntities.WATER_GUARDIAN.get(),B.east(2));
        clone.setMaster(boss);
        boss.setClones(clone,null);
        clone.hurt(h.getLevel().damageSources().generic(),1);
        if(!boss.hasUberSpinReady() || boss.hasClones()
            || !boss.takeUberSpinReady() || boss.takeUberSpinReady()){
            h.fail("Water illusion broke without priming one real uber attack");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void arcaneFrontRuneCounterstrikes(GameTestHelper h){
        var boss=h.spawn(AMEntities.ARCANE_GUARDIAN.get(),B);
        var attacker=h.spawn(EntityType.ZOMBIE,B.south(2));
        boss.setYRot(0);
        boss.setXRot(0);
        float hp=attacker.getHealth();
        boss.hurt(h.getLevel().damageSources().mobAttack(attacker),4f);
        if(attacker.getHealth()>=hp || !attacker.hurtMarked){
            h.fail("Arcane frontal rune failed to strike/knock back a real attacker");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void lifeWardGivesOneAbsorptionPer80Ticks(GameTestHelper h){
        var player=h.makeMockPlayer();
        var item=(EclipseLifeWardItem)AMItems.LIFE_WARD.get();
        ItemStack ward=new ItemStack(item);
        player.setAbsorptionAmount(0);
        player.tickCount=80;
        item.inventoryTick(ward,h.getLevel(),player,0,false);
        if(player.getAbsorptionAmount()!=1f){
            h.fail("Original Life Ward hotbar absorption did not increase once");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_completion")
    public static void lightningCharmTogglesHistorically(GameTestHelper h){
        var player=h.makeMockPlayer();
        var charm=(EclipseLightningCharmItem)AMItems.LIGHTNING_CHARM.get();
        ItemStack stack=new ItemStack(charm);
        player.setItemInHand(InteractionHand.MAIN_HAND,stack);
        player.setShiftKeyDown(true);
        charm.use(h.getLevel(),player,InteractionHand.MAIN_HAND);
        if(!EclipseLightningCharmItem.active(stack)){
            h.fail("Sneak-right-click should enable the Lightning Charm magnet");return;
        }
        charm.use(h.getLevel(),player,InteractionHand.MAIN_HAND);
        if(EclipseLightningCharmItem.active(stack)){
            h.fail("Sneak-right-click should disable the Lightning Charm magnet");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.180")!=1:raise RuntimeError("CP9 v1.81 follows v1.80")
props.write_text(s.replace("mod_version=1.5.0-restored.180","mod_version=1.5.0-restored.181"),encoding="utf-8")
print("CP9 v1.81 six additional Guardian Forge GameTests defined, 0 executed")
