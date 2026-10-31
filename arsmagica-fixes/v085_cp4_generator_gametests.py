#!/usr/bin/env python3
"""CP4 in-world GameTests for generator accounting across real NBT serializers."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v085_cp4_generator_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4GeneratorPersistenceGameTests.java"
if f.exists():raise RuntimeError("CP4 generator tests already exist")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.blackaurem.BlackAuremBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.celestialprism.CelestialPrismBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4GeneratorPersistenceGameTests {
  private static final BlockPos CENTER=new BlockPos(1,2,1);
  @GameTest(template="empty",batch="eclipse_cp4_generator_save")
  public static void blackAuremConsumedBalanceSurvivesSaveReload(GameTestHelper h){
    h.setBlock(CENTER, AMBlocks.BLACK_AUREM.get());
    BlockPos pos=h.absolutePos(CENTER);
    var block=h.getLevel().getBlockEntity(pos);
    if(!(block instanceof BlackAuremBlockEntity node)){h.fail("No Black Aurem BE");return;}
    var energy=EtheriumHelper.instance().getEtheriumProvider(node).resolve().orElseThrow();
    if(!(energy instanceof SimpleEtheriumProvider source)){h.fail("No Black Aurem power storage");return;}
    source.set(140);
    int consumed=source.consume(h.getLevel(),pos,95);
    var stored=node.saveWithFullMetadata();
    var loaded=new BlackAuremBlockEntity(pos,h.getLevel().getBlockState(pos));
    loaded.load(stored);
    var after=EtheriumHelper.instance().getEtheriumProvider(loaded).resolve().orElseThrow();
    if(consumed!=95||stored.getInt("etheriumValue")!=45||after.getAmount()!=45){
      h.fail("Black Aurem generated free Etherium or lost spent balance across NBT");return;
    }
    h.succeed();
  }
  @GameTest(template="empty",batch="eclipse_cp4_generator_save")
  public static void celestialPrismConsumedBalanceSurvivesSaveReload(GameTestHelper h){
    h.setBlock(CENTER, AMBlocks.CELESTIAL_PRISM.get());
    BlockPos pos=h.absolutePos(CENTER);
    var block=h.getLevel().getBlockEntity(pos);
    if(!(block instanceof CelestialPrismBlockEntity node)){h.fail("No Celestial Prism BE");return;}
    var energy=EtheriumHelper.instance().getEtheriumProvider(node).resolve().orElseThrow();
    if(!(energy instanceof SimpleEtheriumProvider source)){h.fail("No Prism power storage");return;}
    source.set(90);
    int consumed=source.consume(h.getLevel(),pos,35);
    var stored=node.saveWithFullMetadata();
    var loaded=new CelestialPrismBlockEntity(pos,h.getLevel().getBlockState(pos));
    loaded.load(stored);
    var after=EtheriumHelper.instance().getEtheriumProvider(loaded).resolve().orElseThrow();
    if(consumed!=35||stored.getInt("etheriumValue")!=55||after.getAmount()!=55){
      h.fail("Celestial Prism generated free Etherium or lost spent balance across NBT");return;
    }
    h.succeed();
  }
  @GameTest(template="empty",batch="eclipse_cp4_generator_save")
  public static void blackAuremInvalidatesUnloadedCapability(GameTestHelper h){
    h.setBlock(CENTER,AMBlocks.BLACK_AUREM.get());
    var node=(BlackAuremBlockEntity)h.getLevel().getBlockEntity(h.absolutePos(CENTER));
    if(node==null){h.fail("Missing Black Aurem");return;}
    var energy=EtheriumHelper.instance().getEtheriumProvider(node);
    if(!energy.isPresent()){h.fail("Expected valid capability before unload");return;}
    node.invalidateCaps();
    if(energy.isPresent()){h.fail("Black Aurem exposed stale capability after unload");return;}
    h.succeed();
  }
  @GameTest(template="empty",batch="eclipse_cp4_generator_save")
  public static void celestialPrismInvalidatesUnloadedCapability(GameTestHelper h){
    h.setBlock(CENTER,AMBlocks.CELESTIAL_PRISM.get());
    var node=(CelestialPrismBlockEntity)h.getLevel().getBlockEntity(h.absolutePos(CENTER));
    if(node==null){h.fail("Missing Prism");return;}
    var energy=EtheriumHelper.instance().getEtheriumProvider(node);
    if(!energy.isPresent()){h.fail("Expected valid Prism capability before unload");return;}
    node.invalidateCaps();
    if(energy.isPresent()){h.fail("Prism exposed stale capability after unload");return;}
    h.succeed();
  }
}
""",encoding="utf-8")
print("PASS CP4 v0.85 added four Forge BE save/reload/capability expiry GameTests")
