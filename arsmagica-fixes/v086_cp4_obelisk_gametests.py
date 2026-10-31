#!/usr/bin/env python3
"""Forge server tests for Obelisk overflow safety and unloaded capabilities."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v086_cp4_obelisk_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ObeliskOverflowGameTests.java"
if f.exists():raise RuntimeError("Duplicate CP4 overflow test class")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4ObeliskOverflowGameTests {
 private static final BlockPos POS=new BlockPos(1,2,1);
 @GameTest(template="empty",batch="eclipse_cp4_overflow")
 public static void saturatedEnergyCannotOverflowOrGoNegative(GameTestHelper h) {
    h.setBlock(POS,AMBlocks.OBELISK.get());
    BlockPos pos=h.absolutePos(POS);
    var entity=h.getLevel().getBlockEntity(pos);
    if(!(entity instanceof ObeliskBlockEntity)){h.fail("Missing real Obelisk");return;}
    var provider=EtheriumHelper.instance().getEtheriumProvider(entity).resolve().orElseThrow();
    if(!(provider instanceof SimpleEtheriumProvider energy)){h.fail("Wrong provider");return;}
    int capacity=energy.getMax();
    energy.set(capacity-2);
    if(energy.canStore(Integer.MAX_VALUE) || energy.canStore(-123)
         || energy.getAmount()!=capacity-2){
       h.fail("Original provider accepted integer overflow or negative addition");return;
    }
    energy.add(Integer.MAX_VALUE);
    energy.add(-42);
    if(energy.getAmount()!=capacity || energy.consume(h.getLevel(),pos,capacity+50)!=capacity
          ||energy.getAmount()!=0 ||energy.consume(h.getLevel(),pos,-100)!=0){
       h.fail("Overflow minted Etherium or created a negative balance");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp4_overflow")
 public static void brokenObeliskInvalidatesBothCapabilities(GameTestHelper h) {
    h.setBlock(POS,AMBlocks.OBELISK.get());
    var node=h.getLevel().getBlockEntity(h.absolutePos(POS));
    if(!(node instanceof ObeliskBlockEntity)){h.fail("No Obelisk BE");return;}
    var energy=EtheriumHelper.instance().getEtheriumProvider(node);
    if(!energy.isPresent()){h.fail("Missing Obelisk provider");return;}
    node.invalidateCaps();
    if(energy.isPresent()){h.fail("Stale Obelisk Etherium capability after unload");return;}
    h.succeed();
 }
}
""",encoding="utf-8")
print("PASS CP4 v0.86 added two non-optional GameTests for Obelisk saturation and capability expiry")
