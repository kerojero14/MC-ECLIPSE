#!/usr/bin/env python3
"""CP13 v2.51 OPTIONAL TerraBlender 1.20.1 climate injection for
the real Witchwood Forest data-registry biome from CP13 v2.50.
Compared with official TerraBlender branch 1.20.1 Example/Forge
TestRegion1, TestMod and Region API.
Absent TerraBlender: the v243 Witchwood GROVE fallback remains.
Present TerraBlender: separate Witchwood Forest is naturally placed
in newly generated vanilla Overworld chunks.
Dependency version is Forge 1.20.1-3.0.1.10; never jarJar/bundle it.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v251_cp13_terrablender_overworld_region.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,content):
 p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP13 region class exists: "+str(p))
 p.write_text(content,encoding="utf-8")
def replace(rel,old,newtext):
 p=root/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:
  raise RuntimeError("CP13 v251 source drift "+str(p)+" "+repr(old[:80]))
 p.write_text(s.replace(old,newtext,1),encoding="utf-8")
new("src/main/java/"+pkg+"/common/level/EclipseWitchwoodForestRegion.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level;

import com.mojang.datafixers.util.Pair;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Climate;
import terrablender.api.Region;
import terrablender.api.RegionType;
import terrablender.api.VanillaParameterOverlayBuilder;
import java.util.function.Consumer;
import static terrablender.api.ParameterUtils.*;

/** Genuine optional climate region, not just a configured biome JSON.
 * TerraBlender 1.20.1 official Example/Forge API. REGION_WEIGHT=2
 * keeps vanilla forests available.
 */
public final class EclipseWitchwoodForestRegion extends Region {
    public static final ResourceKey<Biome> WITCHWOOD_FOREST=ResourceKey.create(
      Registries.BIOME,new ResourceLocation("arsmagicalegacy","witchwood_forest"));
    public static final int REGION_WEIGHT=2;
    public EclipseWitchwoodForestRegion(){
        super(new ResourceLocation("arsmagicalegacy","witchwood_overworld"),
              RegionType.OVERWORLD,REGION_WEIGHT);
    }
    @Override public void addBiomes(Registry<Biome> registry,
             Consumer<Pair<Climate.ParameterPoint,ResourceKey<Biome>>> mapper){
        if(!registry.containsKey(WITCHWOOD_FOREST.location()))return;
        var overlay=new VanillaParameterOverlayBuilder();
        new ParameterPointListBuilder()
          .temperature(Temperature.NEUTRAL)
          .humidity(Humidity.HUMID)
          .continentalness(Continentalness.INLAND)
          .erosion(Erosion.EROSION_3,Erosion.EROSION_4)
          .depth(Depth.SURFACE,Depth.FLOOR)
          .weirdness(Weirdness.FULL_RANGE)
          .build().forEach(point->overlay.add(point,WITCHWOOD_FOREST));
        overlay.build().forEach(mapper::accept);
    }
}
""")
new("src/main/java/"+pkg+"/common/level/EclipseWitchwoodForestIntegration.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import terrablender.api.Regions;
/** Loaded ONLY when TerraBlender is installed. */
public final class EclipseWitchwoodForestIntegration {
    private EclipseWitchwoodForestIntegration(){}
    public static void setup(FMLCommonSetupEvent event){
        event.enqueueWork(()->Regions.register(new EclipseWitchwoodForestRegion()));
    }
}
""")
replace("src/main/java/"+pkg+"/ArsMagicaLegacy.java",
  "        Config.init();",
  '''        // CP13 optional TerraBlender; without it Witchwood groves from v243
        // still grow. This conditional prevents a hard runtime dependency.
        if(net.minecraftforge.fml.ModList.get().isLoaded("terrablender"))
            bus.addListener(com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseWitchwoodForestIntegration::setup);
        Config.init();''')
replace("build.gradle.kts",
 '    // jei for integration',
 '''    // CP13 optional TerraBlender 1.20.1-3.0.1.10 for worldgen injection.
    // Compile API + dev runtime. NOT embedded in final mod JAR.
    // Official Modrinth version ID zGconCHG.
    modAPI(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))
    runtimeMod(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))

    // jei for integration''')
# mods.toml placeholder rendering takes place in Python, not in JS.
token=chr(36)+"{ mod_id }"
before="[[dependencies."+token+''']]
    modId = "jei"'''
after="""# CP13 optional TerraBlender 1.20.1; no mod requirement for v243 groves.
[[dependencies."""+token+"""]]
    modId = "terrablender"
    mandatory = false
    versionRange = "[3.0.1.7,)"
    ordering = "AFTER"
    side = "BOTH"

[[dependencies."""+token+"""]]
    modId = "jei" """
after=after.rstrip()
replace("src/main/resources/META-INF/mods.toml",before,after)
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.250")!=1:
 raise RuntimeError("CP13 v2.51 requires v2.50")
p.write_text(s.replace("mod_version=1.5.0-restored.250",
 "mod_version=1.5.0-restored.251"),encoding="utf-8")
print("CP13 v2.51 optional TerraBlender injected Overworld climate region, no mandatory mod dependency")
