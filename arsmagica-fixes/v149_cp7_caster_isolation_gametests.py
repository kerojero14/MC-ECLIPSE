#!/usr/bin/env python3
"""CP7 v1.49 – three Forge GameTests defined for Spell-Sealed caster
isolation. Test code is NOT executed here; no GitHub Actions usage.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v149_cp7_caster_isolation_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP7CasterIsolationGameTests.java"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():
    raise RuntimeError("v1.49 cannot overwrite existing caster GameTests")
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.Spell;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7CasterIsolationGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    private static final UUID CASTER_A=UUID.fromString("11111111-1111-4111-8111-111111111111");
    private static final UUID CASTER_B=UUID.fromString("22222222-2222-4222-8222-222222222222");
    private static EclipseSpellSealedDoorBlockEntity place(GameTestHelper h){
        var block=AMBlocks.SPELL_SEALED_DOOR.get();
        h.setBlock(POS,block.defaultBlockState().setValue(DoorBlock.HALF,DoubleBlockHalf.LOWER));
        h.setBlock(POS.above(),block.defaultBlockState().setValue(DoorBlock.HALF,DoubleBlockHalf.UPPER));
        var be=(EclipseSpellSealedDoorBlockEntity)h.getBlockEntity(POS);
        ItemStack stack=new ItemStack(AMItems.SPELL.get());
        var spell=Spell.of(SpellStack.of(AMSpellParts.HEAL.get(),AMSpellParts.DIG.get()),
                           ShapeGroup.of(AMSpellParts.TOUCH.get()));
        ArsMagicaAPI.get().getSpellHelper().setSpell(stack,spell);
        be.inventory().insertItem(3,stack,false);
        be.rebuildSpellKey();
        return be;
    }
    @GameTest(template="empty",batch="eclipse_cp7_caster_isolation")
    public static void twoPlayersCannotCombineParts(GameTestHelper h){
        var be=place(h);long now=h.getLevel().getGameTime();
        boolean a=be.acceptComponent(AMSpellParts.HEAL.get().getId(),now,CASTER_A);
        boolean b=be.acceptComponent(AMSpellParts.DIG.get().getId(),now+1,CASTER_B);
        if(a || b || h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Components from different casters opened a spell-sealed door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_caster_isolation")
    public static void onePlayerCanCompleteOrderedParts(GameTestHelper h){
        var be=place(h);long now=h.getLevel().getGameTime();
        boolean first=be.acceptComponent(AMSpellParts.HEAL.get().getId(),now,CASTER_A);
        boolean second=be.acceptComponent(AMSpellParts.DIG.get().getId(),now+1,CASTER_A);
        if(first || !second || !h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Correct sequence from the same caster did not open the door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_caster_isolation")
    public static void casterSwitchInvalidatesPartialSpell(GameTestHelper h){
        var be=place(h);long now=h.getLevel().getGameTime();
        be.acceptComponent(AMSpellParts.HEAL.get().getId(),now,CASTER_A);
        be.acceptComponent(AMSpellParts.HEAL.get().getId(),now+1,CASTER_B);
        boolean result=be.acceptComponent(AMSpellParts.DIG.get().getId(),now+2,CASTER_A);
        if(result || h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Caster A completed sequence begun earlier by caster B");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")

p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.148")!=1:
    raise RuntimeError("CP7 v1.49 must follow v1.48")
p.write_text(s.replace("mod_version=1.5.0-restored.148",
                       "mod_version=1.5.0-restored.149"),encoding="utf-8")
print("CP7 v1.49 three caster-isolation Forge GameTests DEFINED, never executed.")
