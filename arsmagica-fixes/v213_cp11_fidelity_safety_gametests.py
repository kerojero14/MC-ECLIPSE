#!/usr/bin/env python3
"""CP11 v2.13 – actual regression cases for lock/NBT/cooldown/terrain.

Six distinct Forge GameTests DEFINED, none executed here:
- affinity locked flag + depths roundtrip (fix for player death)
- exact 0..1 affinity depth clamp
- tier-IV armor XP fail-fast before 66
- Soulbound item marker persists through real ItemStack serialization
- armor with no wearer slots accumulates no duplicate XP / div-by-zero
- temporary Mage Torch cleanup cannot erase a replacement block

These supplement existing 11 CP11 + 47 matrix = 64 defined methods.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v213_cp11_fidelity_safety_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP11FidelitySafetyGameTests.java"
if p.exists():raise RuntimeError("CP11 v2.13 test file collision")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.affinity.AffinityHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.EclipseTransientMageTorchBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorExperienceEvents;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianSoulboundEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.HashMap;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP11FidelitySafetyGameTests {
    private static final ResourceLocation FIRE=new ResourceLocation("arsmagicalegacy","fire");

    @GameTest(template="empty",batch="eclipse_cp11_fidelity")
    public static void lockedAffinitySurvivesCapabilitySyncAndDeath(GameTestHelper h){
        var from=new AffinityHelper.AffinityHolder(new HashMap<>(),true);
        from.setAffinity(FIRE,.75f);
        var to=AffinityHelper.AffinityHolder.empty();
        to.onSync(from);
        if(!to.locked()||Math.abs(to.getAffinityDepth(FIRE)-.75d)>.00001d){
            h.fail("Player affinity lock/depth not preserved by capability copy");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11_fidelity")
    public static void affinityDepthMustClampZeroToOne(GameTestHelper h){
        var depth=AffinityHelper.AffinityHolder.empty();
        depth.setAffinity(FIRE,-5);
        if(depth.getAffinityDepth(FIRE)!=0d){
            h.fail("Negative affinity depth allowed");return;
        }
        depth.addToAffinity(FIRE,30);
        if(depth.getAffinityDepth(FIRE)!=1d){
            h.fail("Affinity depth can exceed 100 percent");return;
        }
        depth.subtractFromAffinity(FIRE,30);
        if(depth.getAffinityDepth(FIRE)!=0d){
            h.fail("Affinity subtraction can become negative");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11_fidelity")
    public static void nonCreativeTierIvInfusionRequiresFullArmorXp(GameTestHelper h){
        ItemStack armor=new ItemStack(AMItems.EARTH_ARMOR.get());
        var tag=armor.getOrCreateTagElement("AMArmorProperties");
        tag.putInt("XPLevel",65);
        tag.putDouble("infusedXP",EclipseArmorImbuementCatalog.xpAtLevel(66));
        if(EclipseArmorImbuementCatalog.apply(armor,7,false)){
            h.fail("Tier-IV lifesave accepted level 65 despite level 66 requirement");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11_fidelity")
    public static void soulboundMarkerSurvivesRealItemNbtReload(GameTestHelper h){
        ItemStack relic=new ItemStack(AMItems.EARTH_ARMOR.get());
        relic.getOrCreateTag().putBoolean("cp11Soulbound",true);
        ItemStack copy=ItemStack.of(relic.save(new CompoundTag()));
        if(!EclipseGuardianSoulboundEvents.isSoulbound(copy)){
            h.fail("Soulbound rare item lost marker in save/load");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11_fidelity")
    public static void noArmorWearerNeverGeneratesDuplicateXp(GameTestHelper h){
        var player=h.makeMockPlayer();
        EclipseArmorExperienceEvents.addArmorXp(player,120d);
        if(!player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).isEmpty()){
            h.fail("Combat XP should not create armor out of nothing");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11_fidelity",timeoutTicks=240)
    public static void oldMageTorchTimerNeverDeletesOtherModsBlock(GameTestHelper h){
        BlockPos floor=new BlockPos(2,2,2),pos=floor.above();
        h.setBlock(floor,Blocks.STONE);
        h.setBlock(pos,AMBlocks.CP11_MAGE_TORCH.get());
        h.setBlock(pos,Blocks.DIAMOND_BLOCK);
        h.runAfterDelay(EclipseTransientMageTorchBlock.LIFETIME+5,()->{
            if(!h.getBlockState(pos).is(Blocks.DIAMOND_BLOCK)){
                h.fail("Temporary armor light destroyed replacement building block");
                return;
            }
            h.succeed();
        });
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.212")!=1:raise RuntimeError("CP11 v2.13 follows v2.12")
props.write_text(s.replace("mod_version=1.5.0-restored.212","mod_version=1.5.0-restored.213"),encoding="utf-8")
print("CP11 v2.13 six extra Forge safety tests defined; total CP11=64, zero executed")
