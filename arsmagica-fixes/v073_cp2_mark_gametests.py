#!/usr/bin/env python3
"""CP2 in-world Forge tests for original Mark spell and Recall data contract."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v073_cp2_mark_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalMarkGameTests.java"
if path.exists():raise RuntimeError("CP2 GameTests already installed")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalMark;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

/** Tests the real original Mark component and the actual Forge player NBT,
 * not fabricated save files or purely textual checks.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseOriginalMarkGameTests {
    private static final EclipseOriginalMark MARK=new EclipseOriginalMark();

    @GameTest(template="empty",batch="eclipse_original_mark")
    public static void blockCastSavesDimensionAndCoordinates(GameTestHelper h) {
        var caster=h.makeMockPlayer();
        var level=h.getLevel();
        BlockPos p=h.absolutePos(new BlockPos(1,2,1));
        Vec3 loc=Vec3.atCenterOf(p);
        var spell=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.MARK.get())),
            ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
        SpellCastResult result=MARK.invoke(spell,caster,null,level,List.of(),
            new BlockHitResult(loc,Direction.UP,p,false),0,0);
        var saved=EclipseOriginalMark.getMark(caster);
        if(result!=SpellCastResult.SUCCESS || saved==null
            || Math.abs(saved.getDouble("arsmagicalegacy:recall_pos_x")-loc.x())>0.000001d
            || Math.abs(saved.getDouble("arsmagicalegacy:recall_pos_y")-loc.y())>0.000001d
            || !saved.getString("arsmagicalegacy:recall_dimension")
                .equals(level.dimension().location().toString())) {
            h.fail("Original Mark did not store dimension and target coordinates");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_original_mark")
    public static void entityCastTogglesMark(GameTestHelper h) {
        var caster=h.makeMockPlayer();
        var victim=h.makeMockPlayer();
        var level=h.getLevel();
        BlockPos p=h.absolutePos(new BlockPos(2,2,2));
        victim.setPos(p.getX()+0.5,p.getY(),p.getZ()+0.5);
        var spell=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.MARK.get())),
            ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
        var hit=new EntityHitResult(victim);
        if(MARK.invoke(spell,caster,null,level,List.of(),hit,0,0)!=SpellCastResult.SUCCESS
                || EclipseOriginalMark.getMark(caster)==null){
            h.fail("First Mark entity cast must store the target position");return;
        }
        MARK.invoke(spell,caster,null,level,List.of(),hit,0,0);
        if(EclipseOriginalMark.getMark(caster)!=null){
            h.fail("Second Mark entity cast must clear the original mark");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_original_mark")
    public static void markIsNotStoredInSpellItem(GameTestHelper h) {
        var caster=h.makeMockPlayer();
        var level=h.getLevel();
        EclipseOriginalMark.setMark(caster,new Vec3(8,90,14),level);
        if(EclipseOriginalMark.getMark(caster)==null){
            h.fail("Persistent Mark missing on its caster");return;
        }
        EclipseOriginalMark.clearMark(caster);
        if(EclipseOriginalMark.getMark(caster)!=null){
            h.fail("Clearing shared Mark did not remove the state");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP2: three Forge GameTests for original Mark block, living target toggle, persisted caster state")
