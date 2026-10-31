#!/usr/bin/env python3
"""CP11 v2.11 – expanded explicit 32×14 Forge regression matrix.

Generate 32 individual live registry tests and 14 individual
survival/slot-valid NBT infusion tests (not a 32-item COUNT assertion),
plus 1 real ticking Mage Torch expiration integration test.
These tests are DEFINED, not compiled/executed in this session.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v211_cp11_ability_imbuement_matrix_gametests.py upstream")
root=Path(sys.argv[1])
package="com.github.minecraftschurlimods.arsmagicalegacy"
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP11FullMatrixGameTests.java"
if out.exists():raise RuntimeError("CP11 v2.11 tests duplicate")
out.parent.mkdir(parents=True,exist_ok=True)
abilities=(
"FIRE_RESISTANCE","FIRE_PUNCH","WATER_DAMAGE_FIRE","SWIM_SPEED",
"ENDERMAN_THORNS","NETHER_DAMAGE_WATER","RESISTANCE","HASTE",
"FALL_DAMAGE","JUMP_BOOST","FEATHER_FALLING","GRAVITY",
"FROST_PUNCH","FROST_WALKER","SLOWNESS","SPEED","STEP_ASSIST",
"WATER_DAMAGE_LIGHTNING","THORNS","SATURATION",
"NETHER_DAMAGE_NATURE","SMITE","REGENERATION","NAUSEA",
"MANA_REDUCTION","CLARITY","MAGIC_DAMAGE","POISON_RESISTANCE",
"NIGHT_VISION","ENDERMAN_PUMPKIN","LIGHT_HEALTH_REDUCTION",
"WATER_HEALTH_REDUCTION")
if len(abilities)!=32 or len(set(abilities))!=32:raise RuntimeError("CP11 ability matrix not 32 unique")
effects=(
("wtrbrth","FIRE_EARS"),("freedom","ENDER_BOOTS"),
("fireprot","WATER_ORBS"),("fallprot","ENDER_BOOTS"),
("recoil","EARTH_ARMOR"),("highjump","WATER_ORBS"),
("lightstep","ENDER_BOOTS"),("lifesave","EARTH_ARMOR"),
("healing","EARTH_ARMOR"),("hungerup","FIRE_EARS"),
("wtrwalk","ENDER_BOOTS"),("minespd","FIRE_EARS"),
("swimspd","WATER_ORBS"),("dispel","WATER_ORBS"))
if len(effects)!=14 or len(set(x[0] for x in effects))!=14:raise RuntimeError("CP11 14 effects missing")
s="""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.affinity.Ability;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAbilities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.EclipseTransientMageTorchBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP11FullMatrixGameTests {
    private static void checkAbility(GameTestHelper h,ResourceLocation id){
        // Exercises actual loaded datapack registry (not only Java
        // AMAbilities constant registration). Fail on missing/invalid.
        var registry=h.getLevel().registryAccess().registryOrThrow(Ability.REGISTRY_KEY);
        Ability ability=registry.get(id);
        if(ability==null ||ability.affinity()==null){
            h.fail("CP11 original affinity ability missing from live registry: "+id);
            return;
        }
        h.succeed();
    }
    private static void checkImbue(GameTestHelper h,String id,int index,ItemStack armor){
        if(!EclipseArmorImbuementCatalog.EFFECTS.get(index).id().equals(id)
            ||EclipseArmorImbuementCatalog.requiredArmorLevel(
                EclipseArmorImbuementCatalog.EFFECTS.get(index))!=66){
            h.fail("CP11 original imbuement ID/level mismatch: "+id);return;
        }
        if(!EclipseArmorImbuementCatalog.apply(armor,index,true)
           ||!EclipseArmorImbuementCatalog.owns(armor,id)
           ||EclipseArmorImbuementCatalog.apply(armor,index,true)){
            h.fail("CP11 original imbuement actual item NBT/duplicate restriction failed: "+id);
            return;
        }
        ItemStack saved=ItemStack.of(armor.save(new CompoundTag()));
        if(!EclipseArmorImbuementCatalog.owns(saved,id)){
            h.fail("CP11 armor imbuement lost across ItemStack NBT save/reload: "+id);
            return;
        }
        h.succeed();
    }
"""
for name in abilities:
    method="ability"+ "".join(part.title() for part in name.lower().split("_"))
    s+=f"""
    @GameTest(template="empty",batch="eclipse_cp11_all_abilities")
    public static void {method}(GameTestHelper h){{
        checkAbility(h,AMAbilities.{name});
    }}
"""
for index,(id,item) in enumerate(effects):
    method="imbuement"+"".join(word.title() for word in id.split("_"))
    s+=f"""
    @GameTest(template="empty",batch="eclipse_cp11_all_imbuements")
    public static void {method}(GameTestHelper h){{
        checkImbue(h,"{id}",{index},new ItemStack(AMItems.{item}.get()));
    }}
"""
s+="""
    @GameTest(template="empty",batch="eclipse_cp11_original_terrain",timeoutTicks=240)
    public static void temporaryMageTorchExpiresAndNeverPermanentlyGriefs(GameTestHelper h){
        BlockPos floor=new BlockPos(2,2,2);
        BlockPos lamp=floor.above();
        h.setBlock(floor,Blocks.STONE);
        h.setBlock(lamp,AMBlocks.CP11_MAGE_TORCH.get());
        if(!h.getBlockState(lamp).is(AMBlocks.CP11_MAGE_TORCH.get())){
            h.fail("Original Mage Torch failed to exist after placement");return;
        }
        h.runAfterDelay(EclipseTransientMageTorchBlock.LIFETIME+5,()->{
            if(!h.getBlockState(lamp).isAir()){
                h.fail("Mage Torch failed scheduled cleanup after 200 ticks");return;
            }
            h.succeed();
        });
    }
}
"""
out.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.210")!=1:raise RuntimeError("CP11 v2.11 requires v2.10")
props.write_text(t.replace("mod_version=1.5.0-restored.210","mod_version=1.5.0-restored.211"),encoding="utf-8")
print("CP11 v2.11: 32 live registry abilities + 14 equipment/NBT validations + 1 timed torch GameTests DEFINED; no build")
