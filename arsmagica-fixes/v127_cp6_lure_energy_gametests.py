#!/usr/bin/env python3
"""CP6 v1.27: Lure original persistent power-store Forge GameTests."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v127_cp6_lure_energy_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6LurePowerGameTests.java"
if p.exists():raise RuntimeError("duplicate CP6 lure power test")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6LurePowerGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    private static FlickerLureBlockEntity place(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_LURE.get());
        return (FlickerLureBlockEntity)h.getBlockEntity(POS);
    }
    @GameTest(template="empty",batch="eclipse_cp6_lure_power")
    public static void originalLureStartsWithNoFreePower(GameTestHelper h){
        var lure=place(h);
        if(lure.getStoredEtherium()!=0){
            h.fail("Original Lure must not start with free Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp6_lure_power")
    public static void storedEtheriumCannotOverflowHistorical200Capacity(GameTestHelper h){
        var lure=place(h);
        CompoundTag nbt=lure.saveWithFullMetadata();
        nbt.putInt("cp6_lure_etherium",99999);
        lure.load(nbt);
        if(lure.getStoredEtherium()!=200){
            h.fail("Lure rejected historical 200 storage capacity");return;
        }
        nbt.putInt("cp6_lure_etherium",-100);
        lure.load(nbt);
        if(lure.getStoredEtherium()!=0){
            h.fail("Lure accepted negative Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp6_lure_power")
    public static void lurePowerSurvivesWorldNbtRoundTrip(GameTestHelper h){
        var lure=place(h);
        CompoundTag nbt=lure.saveWithFullMetadata();
        nbt.putInt("cp6_lure_etherium",165);
        lure.load(nbt);
        CompoundTag written=lure.saveWithFullMetadata();
        var other=new FlickerLureBlockEntity(h.absolutePos(POS),lure.getBlockState());
        other.load(written);
        if(other.getStoredEtherium()!=165){
            h.fail("Lure lost legitimate Etherium across NBT save and load");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
v=root/"gradle.properties";s=v.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.126")!=1:raise RuntimeError("v1.27 follows v1.26")
v.write_text(s.replace("mod_version=1.5.0-restored.126",
                       "mod_version=1.5.0-restored.127"),encoding="utf-8")
print("CP6 v1.27: 3 Forge Lure power GameTests defined (not executed)")
