#!/usr/bin/env python3
"""CP13 v2.46 - original NIGHT Moonstone meteor eligibility and
SaveData cooldown; reuses the existing registered modern MeteoriteFeature.

Verified directly in the user's original 1.10.2 JAR:
MeteorSpawnHelper: 14500 < daytime < 21500,
getMeteorMinSpawnLevel() default 10, player-focused Overworld,
12,000+nextInt(36,000) cooldown, 10 landing attempts, +/-32 coords.
Modern port is opt-in because the legacy impacts can destroy player
builds; it also rejects any loaded area with non-natural blocks or
block entities and never loads/generates chunks.
EntityThrownRock's flight animation is not yet ported: the feature
spawns a static impact (visual animation is CP14).
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v246_cp13_night_meteor_cycle.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP13 NightMeteor source anchor drift "+rel+" "+repr(old[:100]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
p=src/"common/level/meteorite/EclipseNightMeteorCycle.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 NightMeteor class collision")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite;

import com.github.minecraftschurlimods.arsmagicalegacy.Config;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.MagicHelper;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.ArrayList;

/** Original Moonstone meteor periodic system, with opt-in protection:
 * Default is OFF to protect existing bases/claims in multiplayer.
 * All checks are server-side and require already-loaded chunks.
 */
@Mod.EventBusSubscriber(modid="arsmagicalegacy",bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseNightMeteorCycle {
    public static final int ORIGINAL_MIN_LEVEL=10;
    public static final int ORIGINAL_MIN_COOLDOWN=12000;
    public static final int ORIGINAL_MAX_EXTRA_COOLDOWN=36000;
    private static final ResourceLocation FEATURE_ID=
        new ResourceLocation("arsmagicalegacy","moonstone_meteorite");
    private EclipseNightMeteorCycle(){}
    public static boolean originalNight(long gameDayTime){
        long t=Math.floorMod(gameDayTime,24000);
        return t>14500&&t<21500;
    }
    public static boolean eligible(ServerPlayer player,ServerLevel level){
        return player!=null&&player.level()==level&&player.isAlive()
            &&!player.isSpectator()
            &&MagicHelper.instance().getLevel(player)
                 >=Config.SERVER.CP13_METEOR_MIN_LEVEL.get();
    }
    public static final class CycleData extends SavedData {
        private long nextAttempt;
        public CycleData(){}
        public long nextAttempt(){return nextAttempt;}
        public static CycleData load(CompoundTag tag){
            CycleData data=new CycleData();
            data.nextAttempt=Math.max(0,tag.getLong("cp13NextMoonstoneMeteor"));
            return data;
        }
        @Override public CompoundTag save(CompoundTag tag){
            tag.putLong("cp13NextMoonstoneMeteor",nextAttempt);
            return tag;
        }
        public void schedule(long now,RandomSource random){
            nextAttempt=now+ORIGINAL_MIN_COOLDOWN+
                         random.nextInt(ORIGINAL_MAX_EXTRA_COOLDOWN);
            setDirty();
        }
    }
    @SubscribeEvent public static void tick(TickEvent.LevelTickEvent event){
        if(event.phase!=TickEvent.Phase.END
           ||!(event.level instanceof ServerLevel level)
           ||level.dimension()!=Level.OVERWORLD
           ||!Config.SERVER.CP13_NIGHT_METEORS.get()
           ||level.getGameTime()%20L!=0L)return;
        CycleData state=level.getDataStorage().computeIfAbsent(
            CycleData::load,CycleData::new,"arsmagicalegacy_cp13_meteor_cycle");
        long now=level.getGameTime();
        if(state.nextAttempt()<=0){state.schedule(now,level.random);return;}
        if(now<state.nextAttempt()||!originalNight(level.getDayTime()))return;
        // Schedule NEXT before placing so a failed impact or crash cannot
        // rerun continuously, and the timer persists over server restart.
        state.schedule(now,level.random);
        ArrayList<ServerPlayer> candidates=new ArrayList<>();
        for(ServerPlayer player:level.players())
            if(eligible(player,level))candidates.add(player);
        if(candidates.isEmpty())return;
        ServerPlayer target=candidates.get(level.random.nextInt(candidates.size()));
        for(int attempt=0;attempt<10;attempt++){
            int x=target.blockPosition().getX()+level.random.nextInt(64)-32;
            int z=target.blockPosition().getZ()+level.random.nextInt(64)-32;
            // NO ticket/chunk loads, not even by getHeight() or loot.
            if(!chunksLoaded(level,x,z,12))continue;
            int height=level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,x,z);
            BlockPos landing=new BlockPos(x,height,z);
            if(!safeNaturalImpact(level,landing))continue;
            ConfiguredFeature<?,?> feature=level.registryAccess()
                .registryOrThrow(Registries.CONFIGURED_FEATURE).get(FEATURE_ID);
            if(feature==null)return; // Datapack disabled, no force spawn.
            feature.place(level,level.getChunkSource().getGenerator(),
                level.getRandom(),landing.above(4));
            return;
        }
    }
    private static boolean chunksLoaded(ServerLevel level,int x,int z,int radius){
        for(int cx=(x-radius)>>4;cx<=(x+radius)>>4;cx++)
        for(int cz=(z-radius)>>4;cz<=(z+radius)>>4;cz++)
            if(!level.hasChunk(cx,cz))return false;
        return true;
    }
    /** Entire impacted volume must be natural stone/dirt/sand/air;
     * even ordinary vanilla block entities or player wood stop the
     * impact. This is conservative, not a full external claims API.
     */
    private static boolean safeNaturalImpact(ServerLevel level,BlockPos center){
        if(center.getY()<level.getMinBuildHeight()+12
           ||center.getY()>level.getMaxBuildHeight()-12)return false;
        if(!level.getBlockState(center.below()).is(Blocks.GRASS_BLOCK)
           &&!level.getBlockState(center.below()).is(Blocks.DIRT)
           &&!level.getBlockState(center.below()).is(Blocks.STONE)
           &&!level.getBlockState(center.below()).is(Blocks.SAND)
           &&!level.getBlockState(center.below()).is(Blocks.GRAVEL))
            return false;
        for(BlockPos p:BlockPos.betweenClosed(center.offset(-9,-8,-9),
                                              center.offset(9,9,9))){
            if(level.getBlockEntity(p)!=null)return false;
            var state=level.getBlockState(p);
            if(!state.isAir()&&!state.is(BlockTags.BASE_STONE_OVERWORLD)
               &&!state.is(BlockTags.DIRT)&&!state.is(Blocks.SAND)
               &&!state.is(Blocks.GRAVEL)&&!state.is(Blocks.CLAY))
                return false;
        }
        return true;
    }
}
""",encoding="utf-8")
# Standard server config is per-world and defaults OFF due to block changes.
patch("Config.java",
      "        public final ForgeConfigSpec.IntValue DRYAD_KILLS_TO_NATURE_GUARDIAN_SPAWN;",
      """        public final ForgeConfigSpec.IntValue DRYAD_KILLS_TO_NATURE_GUARDIAN_SPAWN;
        public final ForgeConfigSpec.BooleanValue CP13_NIGHT_METEORS;
        public final ForgeConfigSpec.IntValue CP13_METEOR_MIN_LEVEL;""")
patch("Config.java",
      '''        private Server(ForgeConfigSpec.Builder builder) {
            REQUIRE_COMPENDIUM_CRAFTING''',
      '''        private Server(ForgeConfigSpec.Builder builder) {
            builder.push("cp13_worldgen");
            CP13_NIGHT_METEORS = builder
                    .comment("Original Moonstone meteor impacts near level >=10 players at night. Disabled by default to protect existing bases; opt in only on suitable worlds.")
                    .define("night_meteor_impacts", false);
            CP13_METEOR_MIN_LEVEL = builder
                    .comment("Original AMConfig default level for Moonstone meteor impacts.")
                    .defineInRange("meteor_min_magic_level", 10, 0, 100);
            builder.pop();
            REQUIRE_COMPENDIUM_CRAFTING''')
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.245")!=1:
 raise RuntimeError("CP13 v2.46 follows v2.45")
props.write_text(s.replace("mod_version=1.5.0-restored.245",
                           "mod_version=1.5.0-restored.246"),encoding="utf-8")
print("CP13 v2.46 Original night meteor cooldown, lvl10 gate, 10 landing attempts, no chunk loads, opt-in server config; SOURCE ONLY")
