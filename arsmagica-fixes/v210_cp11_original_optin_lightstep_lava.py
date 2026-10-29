#!/usr/bin/env python3
"""CP11 v2.10 – original Lightstep/FireProtection optional terrain effects.

Both historical terrain-changing effects have a real Forge SERVER config
toggle, default FALSE for modpack/claims safety. Lightstep places its
own transient Mage Torch that self-removes after 200 scheduled ticks.
Fire Protection may convert surrounding Vanilla lava source/flow into
obsidian/cobblestone only when explicitly enabled. Both preserve the
already-working safe buff fallback and precise armor proc costs.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v210_cp11_original_optin_lightstep_lava.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def modify(rel,old,new,label):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:
    raise RuntimeError("CP11 v2.10 source drift "+label+" count="+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
def put(rel,body):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP11 v2.10 duplicate "+rel)
 p.write_text(body,encoding="utf-8")

modify("Config.java",
    "        public final ForgeConfigSpec.DoubleValue AFFINITY_TOME_SHIFT;",
    """        public final ForgeConfigSpec.DoubleValue AFFINITY_TOME_SHIFT;
        public final ForgeConfigSpec.BooleanValue CP11_LIGHTSTEP_PLACES_TORCH;
        public final ForgeConfigSpec.BooleanValue CP11_FIREPROT_CHANGES_LAVA;""",
    "new server fields")
modify("Config.java",
"""            ENABLE_INSCRIPTION_TABLE_IN_WORLD_UPGRADING = builder""",
"""            builder.push("cp11_historical_armor");
            CP11_LIGHTSTEP_PLACES_TORCH = builder
                    .comment("Original Lightstep places a temporary Mage Torch in darkness. Default false so claimed bases are not changed by walking.")
                    .define("lightstep_places_temporary_torch", false);
            CP11_FIREPROT_CHANGES_LAVA = builder
                    .comment("Original Fire Protection transforms nearby Vanilla lava into obsidian/cobblestone. Default false to protect multiplayer builds; enable deliberately on trusted servers.")
                    .define("fire_protection_converts_lava", false);
            builder.pop();
            ENABLE_INSCRIPTION_TABLE_IN_WORLD_UPGRADING = builder""",
    "server defaults safe")

put("common/block/EclipseTransientMageTorchBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.TorchBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/** Original Lightstep's world-light behavior with bounded lifetime.
 * Scheduled ticks survive chunk unload/reload in modern Minecraft.
 * No drops and no item/block entity. Never remove a different block.
 */
public final class EclipseTransientMageTorchBlock extends TorchBlock {
    public static final int LIFETIME=200;
    public EclipseTransientMageTorchBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.TORCH).noLootTable()
              .lightLevel(state->14),ParticleTypes.ENCHANT);
    }
    @Override public void onPlace(BlockState state,Level level,
                                   BlockPos pos,BlockState previous,
                                   boolean moving){
        super.onPlace(state,level,pos,previous,moving);
        if(!level.isClientSide() && !state.is(previous.getBlock()))
            level.scheduleTick(pos,this,LIFETIME);
    }
    @Override public void tick(BlockState state,ServerLevel level,
                                BlockPos pos,RandomSource random){
        if(level.getBlockState(pos).is(this))
            level.removeBlock(pos,false);
    }
}
""")
modify("common/init/AMBlocks.java",
"""    RegistryObject<TorchBlock>              VINTEUM_TORCH               = BLOCKS.register("vinteum_torch",               () -> new TorchBlock(BlockBehaviour.Properties.of().noCollission().instabreak().lightLevel((p_50886_) -> 14).sound(SoundType.WOOD), ParticleTypes.SMOKE));""",
"""    RegistryObject<TorchBlock>              VINTEUM_TORCH               = BLOCKS.register("vinteum_torch",               () -> new TorchBlock(BlockBehaviour.Properties.of().noCollission().instabreak().lightLevel((p_50886_) -> 14).sound(SoundType.WOOD), ParticleTypes.SMOKE));
    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.EclipseTransientMageTorchBlock>
            CP11_MAGE_TORCH = BLOCKS.register("cp11_mage_torch",com.github.minecraftschurlimods.arsmagicalegacy.common.block.EclipseTransientMageTorchBlock::new);""",
    "real temporary torch register")

effects="common/block/imbuer/EclipseArmorInfusionEffects.java"
modify(effects,
"""import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.Config;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;""",
    "armor terrain imports")
modify(effects,
"""    @SubscribeEvent public static void onTick(TickEvent.PlayerTickEvent e){""",
r"""    /** Original torch is opt-in, creates no item and cleans itself up.
     * Never replace non-air blocks or chunks outside current access.
     */
    private static boolean placeLightstepTorch(Player player){
        if(!Config.SERVER.CP11_LIGHTSTEP_PLACES_TORCH.get()
           ||!(player.level() instanceof ServerLevel server))return false;
        BlockPos pos=player.blockPosition();
        if(!server.hasChunkAt(pos)
            ||!server.getWorldBorder().isWithinBounds(pos)
            ||!server.mayInteract(player,pos)
            ||!server.getBlockState(pos).isAir())return false;
        var state=AMBlocks.CP11_MAGE_TORCH.get().defaultBlockState();
        if(!state.canSurvive(server,pos))return false;
        return server.setBlock(pos,state,3);
    }
    /** Historical 3x5x3 surroundings. Only vanilla lava may change
     * and only on servers that intentionally opted into this effect.
     * Disallow claims/spawn-protected chunks via level.mayInteract.
     */
    private static boolean convertLava(Player player){
        if(!Config.SERVER.CP11_FIREPROT_CHANGES_LAVA.get()
           ||!(player.level() instanceof ServerLevel server))return false;
        BlockPos center=player.blockPosition();
        int changed=0;
        for(int x=-1;x<=1;x++)
          for(int y=-2;y<=2;y++)
            for(int z=-1;z<=1;z++){
                BlockPos pos=center.offset(x,y,z);
                if(!server.hasChunkAt(pos)
                   ||!server.getWorldBorder().isWithinBounds(pos)
                   ||!server.mayInteract(player,pos)
                   ||!server.getBlockState(pos).is(Blocks.LAVA))continue;
                boolean shaft=(x==0 && z==0 && y!=-2);
                var state=shaft?Blocks.AIR.defaultBlockState():
                   server.getFluidState(pos).isSource()
                       ?Blocks.OBSIDIAN.defaultBlockState()
                       :Blocks.COBBLESTONE.defaultBlockState();
                if(server.setBlock(pos,state,3))changed++;
            }
        return changed>0;
    }

    @SubscribeEvent public static void onTick(TickEvent.PlayerTickEvent e){""",
    "world FX opt-in helpers")
modify(effects,
"""                potion(p,EquipmentSlot.LEGS,"fireprot",MobEffects.FIRE_RESISTANCE,200,0);
                pay(p,EquipmentSlot.LEGS,"fireprot",900,40);""",
"""                potion(p,EquipmentSlot.LEGS,"fireprot",MobEffects.FIRE_RESISTANCE,200,0);
                convertLava(p);
                pay(p,EquipmentSlot.LEGS,"fireprot",900,40);""",
    "lava conversion in event")
modify(effects,
"""                potion(p,EquipmentSlot.FEET,"lightstep",MobEffects.NIGHT_VISION,240,0);
                if(p.tickCount%40==0)pay(p,EquipmentSlot.FEET,"lightstep",0,1);""",
"""                if(p.tickCount%40==0){
                    if(placeLightstepTorch(p))pay(p,EquipmentSlot.FEET,"lightstep",0,1);
                    else if(!Config.SERVER.CP11_LIGHTSTEP_PLACES_TORCH.get()){
                        potion(p,EquipmentSlot.FEET,"lightstep",MobEffects.NIGHT_VISION,240,0);
                        pay(p,EquipmentSlot.FEET,"lightstep",0,1);
                    }
                }""",
    "real Lightstep or safe fallback")
# Renderer assets: template torch uses vanilla torch appearance as a
# temporary visual stand-in; historical Mage Torch icon is CP14 art.
assets=root/"src/main/resources/assets/arsmagicalegacy"
blockstates=assets/"blockstates/cp11_mage_torch.json"
blockmodel=assets/"models/block/cp11_mage_torch.json"
for p in (blockstates,blockmodel):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP11 Mage Torch resource collision "+str(p))
blockstates.write_text(json.dumps({"variants":{"":{"model":"arsmagicalegacy:block/cp11_mage_torch"}}},indent=2)+"\n",encoding="utf-8")
blockmodel.write_text(json.dumps({"parent":"minecraft:block/template_torch","textures":{"torch":"minecraft:block/torch"}},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.209")!=1:raise RuntimeError("CP11 v2.10 requires v2.09")
props.write_text(s.replace("mod_version=1.5.0-restored.209","mod_version=1.5.0-restored.210"),encoding="utf-8")
print("CP11 v2.10 historically shaped Lightstep torch + Lava conversion as separate server-optin; transient scheduled cleanup; no build")
