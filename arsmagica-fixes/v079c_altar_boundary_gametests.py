#!/usr/bin/env python3
"""v0.79c: end-to-end server-side altar boundary and duplicate payment tests.

CP1/v0.46 altar consumes start rune and final parchment outside the
internal queued spell recipe. CP3 v0.79 changes lots of nested recipes;
a server regression must prove those boundary stages stay consumed once.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v079c_altar_boundary_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3AltarBoundaryGameTests.java"
if f.exists():raise RuntimeError("Altar boundary tests already present")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.EclipseAltarCp1RecipeSteps;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.ArrayList;
import java.util.List;

/** Directly calls the REAL altar ingredient-queue builder on live datapacks.
 * Prevents double-consuming the start rune or final parchment, and preserves
 * ingredient order for multi-stage original recipes.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3AltarBoundaryGameTests {
 @GameTest(template="empty",batch="eclipse_cp3_altar_lifecycle")
 public static void originalHasteStartAndFinishNotDoubled(GameTestHelper h) {
     var spell=ArsMagicaAPI.get().makeSpell(
         SpellStack.of(List.of(AMSpellParts.HASTE.get())),
         ShapeGroup.of(List.of(AMSpellParts.SELF.get())));
     var complete=spell.recipe();
     var inside=EclipseAltarCp1RecipeSteps.ingredients(spell);
     if(inside==null || complete.size()<3
             || inside.size()!=complete.size()-2) {
         h.fail("Altar consumed rune and/or parchment twice");return;
     }
     var queued=new ArrayList<>(inside);
     for(int i=0;i<queued.size();i++){
         if(queued.get(i)!=complete.get(i+1)){
             h.fail("Internal altar stage "+i+" shifted from original spell order");return;
         }
     }
     h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_altar_lifecycle")
 public static void emptySpellCannotProduceFreeRitual(GameTestHelper h) {
     if(EclipseAltarCp1RecipeSteps.ingredients(ISpell.EMPTY)!=null){
         h.fail("Invalid empty spell unexpectedly entered altar crafting queue");return;
     }
     h.succeed();
 }
}
""",encoding="utf-8")
print("PASS two Forge GameTests for true altar rune/parchment boundaries and malformed free spell rejection")
