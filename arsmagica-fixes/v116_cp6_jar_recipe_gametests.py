#!/usr/bin/env python3
"""CP6 v1.16: historical survival Flicker Jar recipe + in-world GameTests.

Original AMRecipes javap 1.10.2:
  "NWN" / "G G" / " G"; W magic wall, N gold nugget,
  G colorless glass pane. Padding right preserves historical third row.
The old recipe uses 1 jar, EMPTY (affinity none).
"""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v116_cp6_jar_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/flicker_jar.json"
if recipe.exists():raise RuntimeError("v1.16 jar recipe already exists")
recipe.parent.mkdir(parents=True,exist_ok=True)
recipe.write_text(json.dumps({
    "type":"minecraft:crafting_shaped",
    "pattern":["NWN","G G"," G "],
    "key":{
        "N":{"item":"minecraft:gold_nugget"},
        "W":{"item":"arsmagicalegacy:magic_wall"},
        "G":{"item":"minecraft:glass_pane"}
    },
    "result":{"item":"arsmagicalegacy:flicker_jar","count":1}
},indent=2)+"\n",encoding="utf-8")
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6JarHabitatGameTests.java"
if test.exists():raise RuntimeError("v1.16 CP6 test already exists")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6JarHabitatGameTests {
    private static final BlockPos POSITION=new BlockPos(1,2,1);

    private static FlickerHabitatBlockEntity habitat(GameTestHelper h){
        h.setBlock(POSITION,AMBlocks.FLICKER_HABITAT.get());
        return (FlickerHabitatBlockEntity)h.getBlockEntity(POSITION);
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void emptyJarCannotForgeCapturedAffinity(GameTestHelper h){
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        if(EclipseFlickerJarItem.isFilled(jar)
           ||!EclipseFlickerJarItem.affinity(jar).equals("none")
           ||EclipseFlickerJarItem.fill(jar,"none")
           ||EclipseFlickerJarItem.fill(jar,"invalid")){
            h.fail("Empty jar accepted a bogus or none affinity");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void filledJarRemainsOneRealCapturedAffinity(GameTestHelper h){
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        if(!EclipseFlickerJarItem.fill(jar,"arcane")
          ||!EclipseFlickerJarItem.isFilled(jar)
          ||!EclipseFlickerJarItem.affinity(jar).equals("arcane")
          ||EclipseFlickerJarItem.fill(jar,"fire")){
            h.fail("Jar duplicated or overwrote real captured affinity");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void originalOneSlotRejectsSecondControl(GameTestHelper h){
        FlickerHabitatBlockEntity tile=habitat(h);
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        if(!tile.insertControl(focus)
            ||tile.insertControl(new ItemStack(AMItems.FLICKER_JAR.get()))
            ||!tile.hasInstalledFocus() ||tile.getControlItem().getCount()!=1){
            h.fail("Habitat allowed two simultaneous controls or lost focus");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void focusSelectionDrivesRealHabitatMode(GameTestHelper h){
        FlickerHabitatBlockEntity tile=habitat(h);
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        focus.getOrCreateTag().putInt(FlickerFocusItem.MODE,8);
        if(!tile.insertControl(focus) ||tile.getOperatorMode()!=8){
            h.fail("Inserted original Focus did not activate its operation");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void jarHasAffinityButDoesNotPretendToBeOperator(GameTestHelper h){
        FlickerHabitatBlockEntity tile=habitat(h);
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        EclipseFlickerJarItem.fill(jar,"water");
        if(!tile.insertControl(jar) ||tile.hasInstalledFocus()
            ||!tile.getInstalledJarAffinity().equals("water")){
            h.fail("Jar must carry affinity without becoming a Focus");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void focusSurvivesWorldNbtSaveLoad(GameTestHelper h){
        FlickerHabitatBlockEntity tile=habitat(h);
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        focus.getOrCreateTag().putInt(FlickerFocusItem.MODE,7);
        if(!tile.insertControl(focus)){h.fail("Cannot insert real focus");return;}
        CompoundTag saved=tile.saveWithFullMetadata();
        FlickerHabitatBlockEntity restored=new FlickerHabitatBlockEntity(
            h.absolutePos(POSITION),AMBlocks.FLICKER_HABITAT.get().defaultBlockState());
        restored.load(saved);
        if(!restored.hasInstalledFocus()
            ||FlickerFocusItem.getMode(restored.getControlItem())!=7){
            h.fail("Focus slot/mode lost across NBT roundtrip");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_jars")
    public static void weightedAffinityAlwaysProducesHistoricalType(GameTestHelper h){
        RandomSource random=RandomSource.create(4921L);
        for(int i=0;i<500;i++){
            String name=FlickerLureBlockEntity.weightedAffinity(random);
            if(name.equals("none") || !EclipseFlickerJarItem.validAffinity(name)){
                h.fail("Historical weighted affinity returned invalid jar type");return;
            }
        }
        h.succeed();
    }
}
""",encoding="utf-8")
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
words=json.loads(lang.read_text(encoding="utf-8"))
words.update({"item.arsmagicalegacy.flicker_jar":"Flicker Jar",
"entity.arsmagicalegacy.flicker":"Flicker",
"container.arsmagicalegacy.flicker_habitat":"Flicker Habitat",
"tooltip.arsmagicalegacy.flicker_jar.empty":"Empty Flicker Jar"})
lang.write_text(json.dumps(words,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.115")!=1:raise RuntimeError("v1.16 requires v1.15")
props.write_text(v.replace("mod_version=1.5.0-restored.115","mod_version=1.5.0-restored.116"),encoding="utf-8")
print("CP6 v1.16: original survival jar recipe NWN/G G/ G, seven Forge in-world test methods (unrun)")
