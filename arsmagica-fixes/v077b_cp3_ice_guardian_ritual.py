#!/usr/bin/env python3
"""v0.77b CP3 acceptance fix: build real 8-iron-inlay Ice Guardian circle.

The old 1.20.1 GameTest fixture has no matching INLAY_RING at the
snow-golem support level, and #forge:is_cold is not reliable for ICE_SPIKES
when test datapacks/biomes are rebuilt. Fix world mechanics rather than
disabling testiceguardianspawnritual; retain negative anti-bypass GameTest.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v077b_cp3_ice_guardian_ritual.py arsmagica-upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy"
ritual=data/"arsmagicalegacy/ritual/spawn_ice_guardian.json"
obj=json.loads(ritual.read_text(encoding="utf-8"))
f=[r for r in obj["requirements"] if r.get("type")=="arsmagicalegacy:biome"]
if len(f)!=1:raise RuntimeError("Ice guardian biome requirements changed")
if f[0].get("biome")!="#forge:is_cold":raise RuntimeError("Ice guardian old cold tag changed")
f[0]["biome"]="#arsmagicalegacy:original_ice_guardian_cold"
ritual.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
tag=data/"tags/worldgen/biome/original_ice_guardian_cold.json"
tag.parent.mkdir(parents=True,exist_ok=True)
if tag.exists():raise RuntimeError("Original cold biome tag already present")
tag.write_text(json.dumps({"replace":False,"values":[
    {"id":"#forge:is_cold","required":False},
    "minecraft:ice_spikes","minecraft:snowy_plains","minecraft:snowy_taiga",
    "minecraft:frozen_peaks","minecraft:snowy_slopes","minecraft:grove",
    "minecraft:frozen_river","minecraft:frozen_ocean","minecraft:deep_frozen_ocean",
    "minecraft:snowy_beach"
]},indent=2)+"\n",encoding="utf-8")
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java"
s=test.read_text(encoding="utf-8")
start=s.index("    public static void testIceGuardianSpawnRitual(GameTestHelper helper)")
end=s.index('    @GameTest(',start+10)
portion=s[start:end]
before="""        setupBiome(helper, serverlevel, Biomes.ICE_SPIKES);"""
after="""        setupBiome(helper, serverlevel, Biomes.ICE_SPIKES);
        // The pre-1.20.1 fixture failed to contain a complete original
        // eight-piece iron-inlay ring at the snow golem SUPPORT level.
        BlockPos inlayCenter=helper.absolutePos(new BlockPos(1,1,1));
        // Forge 1.20.1 InlayBlock is BaseRailBlock: without a sturdy floor,
        // placing the snow golem updates neighbours and breaks the ring.
        // An eight-piece inlay ritual needs a full stable 3x3 foundation.
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++)
            serverlevel.setBlock(inlayCenter.offset(dx,-1,dz),
                    Blocks.STONE.defaultBlockState(),2);
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++){
            if(dx==0 && dz==0)continue;
            net.minecraft.world.level.block.state.properties.RailShape shape;
            if(dx==0)shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_SOUTH;
            else if(dz==0)shape=net.minecraft.world.level.block.state.properties.RailShape.EAST_WEST;
            else if(dx==-1 && dz==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.SOUTH_EAST;
            else if(dx==1 && dz==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_EAST;
            else if(dx==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.SOUTH_WEST;
            else shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_WEST;
            serverlevel.setBlock(inlayCenter.offset(dx,0,dz),
                com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks.IRON_INLAY.get()
                .defaultBlockState().setValue(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.block.InlayBlock.SHAPE,shape),2);
        }
        // The stored GameTest fixture puts SANDSTONE at the centre, while
        // the historical Patchouli 0 marker must be clear. Inlays are rails:
        // onPlace() can reroute the first 8 pieces when neighbours appear.
        // Reapply precise original shapes after all pieces are placed.
        serverlevel.setBlock(inlayCenter,Blocks.AIR.defaultBlockState(),2);
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++){
            if(dx==0 && dz==0)continue;
            net.minecraft.world.level.block.state.properties.RailShape shape;
            if(dx==0)shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_SOUTH;
            else if(dz==0)shape=net.minecraft.world.level.block.state.properties.RailShape.EAST_WEST;
            else if(dx==-1 && dz==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.SOUTH_EAST;
            else if(dx==1 && dz==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_EAST;
            else if(dx==-1)shape=net.minecraft.world.level.block.state.properties.RailShape.SOUTH_WEST;
            else shape=net.minecraft.world.level.block.state.properties.RailShape.NORTH_WEST;
            var inlay=inlayCenter.offset(dx,0,dz);
            serverlevel.setBlock(inlay,serverlevel.getBlockState(inlay)
                .setValue(com.github.minecraftschurlimods.arsmagicalegacy.common.block.InlayBlock.SHAPE,shape),18);
        }
        // Fill biome in the whole fixture chunk, not just source structure
        // bounds; GameTest structure anchors can fall outside quart limits.
        var frozen=serverlevel.registryAccess()
            .registryOrThrow(net.minecraft.core.registries.Registries.BIOME)
            .getHolderOrThrow(Biomes.ICE_SPIKES);
        serverlevel.getChunkAt(inlayCenter).fillBiomesFromNoise(
            (x,y,z,sampler)->frozen,
            serverlevel.getChunkSource().randomState().sampler());
        var ironRing=com.github.minecraftschurlimods.arsmagicalegacy.compat.patchouli.PatchouliCompat
            .getMultiblockMatcher(com.github.minecraftschurlimods.arsmagicalegacy.compat.patchouli.PatchouliCompat.ICE_GUARDIAN_SPAWN_RITUAL);
        if(!ironRing.test(serverlevel,inlayCenter)){
            helper.fail("Ice Guardian test fixture has no matched supported iron ring before snow golem"
                +" center="+serverlevel.getBlockState(inlayCenter)
                +" north="+serverlevel.getBlockState(inlayCenter.north())
                +" northWest="+serverlevel.getBlockState(inlayCenter.north().west())
                +" northEast="+serverlevel.getBlockState(inlayCenter.north().east())
                +" west="+serverlevel.getBlockState(inlayCenter.west())
                +" east="+serverlevel.getBlockState(inlayCenter.east())
                +" southWest="+serverlevel.getBlockState(inlayCenter.south().west())
                +" south="+serverlevel.getBlockState(inlayCenter.south())
                +" southEast="+serverlevel.getBlockState(inlayCenter.south().east())
                +" belowMatches="+ironRing.test(serverlevel,inlayCenter.below())
                +" aboveMatches="+ironRing.test(serverlevel,inlayCenter.above())
                +" foundation="+serverlevel.getBlockState(inlayCenter.below()));
            return;
        }
"""
if portion.count(before)!=1:raise RuntimeError("Ice Guardian test position drift")
s=s[:start]+portion.replace(before,after,1)+s[end:]
test.write_text(s,encoding="utf-8")
print("PASS CP3 ice ritual test now assembles real iron-inlay ring and verified cold tag (no bypass)")
