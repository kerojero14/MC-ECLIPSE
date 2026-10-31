#!/usr/bin/env python3
"""CP14 v2.69: three Forge server GameTests ensure Astral client aura
and GUI status packets contain transient authoritative active state,
while ON-DISK saved data never persists that power state.
Client particle visibility still needs a graphical runClient test.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v269_cp14_astral_aura_sync_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP14AstralAuraGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP14 Astral aura GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP14AstralAuraGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseAstralBarrierBlockEntity place(GameTestHelper h){
        h.setBlock(P,AMBlocks.ASTRAL_BARRIER.get());
        return (EclipseAstralBarrierBlockEntity)h.getBlockEntity(P);
    }
    @GameTest(template="empty",batch="eclipse_cp14_astral_aura")
    public static void serverSendsActualActiveFlagToClient(GameTestHelper h){
        var be=place(h);
        var packet=be.getUpdateTag();
        if(!packet.contains("cp14AstralActive")
           ||packet.getBoolean("cp14AstralActive")){
            h.fail("Astral active visual flag not synchronized as default false");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_astral_aura")
    public static void activeFlagNeverSavedToDiskToMintFreePower(GameTestHelper h){
        var be=place(h);
        if(be.saveWithoutMetadata().contains("cp14AstralActive")){
            h.fail("Astral visual-only active status persisted to disk");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_astral_aura")
    public static void auraToggleIsSynchronizedForRealGui(GameTestHelper h){
        var be=place(h);
        if(be.auraVisible()){
            h.fail("Astral aura default changed");
            return;
        }
        be.toggleAura();
        var packet=be.getUpdateTag();
        if(!be.auraVisible()||!packet.getBoolean("cp12AstralAura")){
            h.fail("User-enabled aura setting not reflected in BE packet");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";text=props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.268")!=1:
 raise RuntimeError("CP14 v2.69 follows v2.68")
props.write_text(text.replace("mod_version=1.5.0-restored.268",
                              "mod_version=1.5.0-restored.269"),encoding="utf-8")
print("CP14 v2.69: three Forge tests for synced but non-persistent Astral active flag; CP14 total 8 defined, none executed")
